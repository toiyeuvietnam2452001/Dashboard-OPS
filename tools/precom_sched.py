#!/usr/bin/env python3
"""Read "CPP_LQ pre-com and commissioning schedule (Execution) N02.xlsx" (21/12/2026 layout) for the Pre-com tab
(user request 21/12/2026: Schedule & Progress is a new tab, not an update of the Training tab, which keeps
tools/precom_sheet.json from the 16/12/2026 file).

Usage: python3 -I tools/precom_sched.py <file.xlsx> tools/precom_sched.json

Sheets read, values as written (cached values):
  STATUS       one row per system / package of CPP (rows under merged A "CPP…") and LQ (merged A "LQ…"):
               B system, C actual progress, D actual status, E planned start, F planned finish, BS remark;
               the month headers of the Gantt (row 2, years in row 1) give the time span.
  Master Plan  one row per activity (layout of the 21/12/2026 file): A unit, B system (merged over its activities,
               carried down), C activity type, D activity ID, E activity name, F/G plan start/finish, H/I actual
               start/finish, J status, K "P&P Team", L "Progress" (=S, ITR-B % Comp, or =T, % FTP), M "Remark",
               N "M&RTeam", O subsystem. Columns P-T (ITR-B totals looked up from "CTP Summary") and the sheets
               CTP Summary, FTP progress, Data, Cronym and the hidden month sheets are not read.
Names of individuals in the remarks are replaced (NAMES below): the repository is public. The file name is written
without the personal prefix some copies carry.

Actual-progress history (S-curve, user decision 21/12/2026): every run adds or replaces one snapshot in "hist" of
the output file, keyed by the file's last-saved date: the activities whose Status reads "Completed" in that file.
"""
import datetime, json, re, sys
import openpyxl

NAMES = {'McD-Siow': 'McD (named individual)'}


def iso(v):
    # a Finish cell holding 0 reads as a time 00:00 (the LQ milestones): no date
    return v.date().isoformat() if isinstance(v, datetime.datetime) else None


def val(v):
    """A cell as written: dates as {'d': ISO}, numbers as numbers, text stripped."""
    if v is None:
        return None
    if isinstance(v, datetime.datetime):
        return {'d': iso(v)}
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


def text(v):
    if v is None:
        return None
    s = str(v).strip()
    for a, b in NAMES.items():
        s = s.replace(a, b)
    return s or None


def main(src, out):
    wb = openpyxl.load_workbook(src, data_only=True)
    st = wb['STATUS']
    hd = {c: (st.cell(2, c).value or '').strip() for c in range(1, st.max_column + 1)}
    assert hd[2] == 'System / Package' and hd[3] == 'ACTUAL PROGRESS' and hd[4] == 'ACTUAL STATUS', hd
    assert hd[5] == 'PLANNED START' and hd[6].startswith('PLANNED F') and hd[71] == 'REMARK', hd
    assert (st['A1'].value or 'COM-PRECOM PROGRESS').strip() == 'COM-PRECOM PROGRESS'  # A1 is empty in the 21/12/2026 file
    # Gantt months: row 2 month names, row 1 years (merged over the months of that year)
    mon = {m: i + 1 for i, m in enumerate(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'])}
    # row 1 holds the year from column H (2026) and AM (2027); column G (SEP) precedes it and belongs to the first year
    years, y = {}, next(int(st.cell(1, c).value) for c in range(7, 71) if st.cell(1, c).value is not None)
    for c in range(7, 71):
        if st.cell(1, c).value is not None:
            y = int(st.cell(1, c).value)
        years[c] = y
    months = []
    for c in range(7, 71):
        m = (st.cell(2, c).value or '').strip()
        if m:
            months.append('%d-%02d' % (years[c], mon[m]))
    # units from the merged cells of column A
    units = []
    for rg in st.merged_cells.ranges:
        if rg.min_col == 1 and rg.max_col == 1 and rg.max_row > rg.min_row:
            units.append((rg.min_row, rg.max_row, st.cell(rg.min_row, 1).value.split()[0]))
    units.sort()
    assert [u[2] for u in units] == ['CPP', 'LQ'], units
    systems = []
    for r0, r1, unit in units:
        for r in range(r0, r1 + 1):
            name = st.cell(r, 2).value
            if name is None:
                continue
            systems.append({'unit': unit, 'row': r, 'sys': name.strip(), 'prog': val(st.cell(r, 3).value),
                            'status': val(st.cell(r, 4).value), 'ps': iso(st.cell(r, 5).value), 'pf': iso(st.cell(r, 6).value),
                            'remark': text(st.cell(r, 71).value)})
    mp = wb['Master Plan']
    h4 = [mp.cell(4, c).value for c in range(1, 16)]
    h5 = [mp.cell(5, c).value for c in range(1, 16)]
    assert h4[0] == 'Classification' and h4[5] == 'Plan' and h4[7] == 'Actual' and h4[9] == 'Remark', h4
    assert h5[:7] == ['Unit', 'System', 'Activity Type', 'Activity ID', 'Activity Name', 'Start', 'Finish'], h5
    assert h5[7:15] == ['Start', 'Finish', 'Status', 'P&P Team', 'Progress', 'Remark', 'M&RTeam', 'SubSystem'], h5
    acts, cur, sysn = [], None, None
    for r in range(6, mp.max_row + 1):
        a = mp.cell(r, 1).value
        rest = [mp.cell(r, c).value for c in range(2, 16)]
        if a is None and all(v is None for v in rest):
            continue
        if a != cur:
            cur, sysn = a, None
        if all(v is None for v in rest[:4]):
            continue  # unit header row (only the unit, and in the 21/12/2026 file a date or 0 in column L)
        if mp.cell(r, 2).value:
            sysn = mp.cell(r, 2).value.strip()
        acts.append({'row': r, 'unit': a, 'sys': sysn, 'type': val(mp.cell(r, 3).value), 'id': val(mp.cell(r, 4).value),
                     'name': text(mp.cell(r, 5).value), 'ps': iso(mp.cell(r, 6).value), 'pf': iso(mp.cell(r, 7).value),
                     'as': iso(mp.cell(r, 8).value), 'af': iso(mp.cell(r, 9).value), 'status': val(mp.cell(r, 10).value),
                     'pp': text(mp.cell(r, 11).value), 'prog': val(mp.cell(r, 12).value), 'rm': text(mp.cell(r, 13).value),
                     'mr': text(mp.cell(r, 14).value), 'sub': val(mp.cell(r, 15).value)})
    for s in systems + acts:
        for k in ('remark', 'name', 'rm', 'mr', 'pp'):
            if s.get(k):
                assert 'Siow' not in s[k]
    saved = wb.properties.modified
    day = (saved + datetime.timedelta(hours=7)).date().isoformat()  # Vietnam time
    try:
        hist = json.load(open(out, encoding='utf-8')).get('hist') or []
    except (OSError, ValueError):
        hist = []
    done = [a['id'] or 'row%d' % a['row'] for a in acts if isinstance(a['status'], str) and a['status'].lower() == 'completed']
    hist = [h for h in hist if h['date'] != day] + [{'date': day, 'done': done, 'total': len(acts)}]
    hist.sort(key=lambda h: h['date'])
    json.dump({'source': {'file': 'CPP_LQ pre-com and commissioning schedule (Execution) N02.xlsx',
                          'saved': saved.strftime('%Y-%m-%d %H:%M') if saved else None},
               'months': months, 'systems': systems, 'activities': acts, 'hist': hist},
              open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(systems), 'systems', len(acts), 'activities', months)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
