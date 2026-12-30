#!/usr/bin/env python3
"""Preservation progress and failure reports, from "Offshore Presevation Database.xlsx" (file name as written).

Usage: python3 -I tools/preservation_sheet.py <file.xlsx> tools/preservation_sheet.json

Reads cached values, as written:
- sheets "Summary Month 1", "Summary Month 2", ... (every month present): the block "Monthly Preservation Record Sheet Summary by
  Discipline" (platform headers in row 5, column headers in row 6, one row per discipline down to "Total") and
  the block "... by Record Sheet Type" below it (Discipline / Description / Form No., then Total and Completed
  per platform). The cut-off and month cells (A2, AA2) are kept as written, with a flag when the cell is a
  TODAY() formula (then it shows the day the file was last calculated, not the month of the sheet).
- sheet "Failure Report": one record per row with a failure (a report number merged over several rows is
  carried down to each of its rows). Only the columns the dashboard uses are kept: report number, facility,
  discipline, status, date, closed date and the "Month" column. The "Raised by", "Checked by" and "Verified by"
  columns hold names and are not read.
Header labels are checked first, so a moved block stops the script instead of giving wrong figures.
"""
import datetime as dt
import json
import re
import sys

import openpyxl

PLATFORMS = ['AQWA TOPSIDE', 'CVWA TOPSIDE', 'KLWA TOPSIDE', 'KLWB TOPSIDE']
DISC_COLS = [2, 9, 17, 25]          # B, I, Q, Y: Total equipments of each platform
TYPE_COLS = [5, 8, 11, 14]          # E, H, K, N: Total of each platform (record sheet type block)
FR_HEAD = ['Failure Report No', 'Facility', 'SystemNo', 'SystemDescription', 'SubSystemNo', 'SubSystemDescription',
           'TagNo', 'TagDescription', 'Discipline', 'Type of failure', 'Category', 'Time of shutdown', 'Date',
           'Cause of failure', 'Status', 'Plan Closed PL', 'Closed Date', 'Punch list Number']


def txt(v):
    return ' '.join(str(v).split()) if v is not None else ''


def val(v):
    if isinstance(v, dt.datetime):
        return v.strftime('%Y-%m-%d')
    if isinstance(v, str):
        return ' '.join(v.split())
    return v


def month_sheet(ws, wf, m):
    assert [txt(ws.cell(5, c).value) for c in DISC_COLS] == PLATFORMS, (m, 'platform row 5')
    assert txt(ws['A6'].value) == 'Discipline', (m, 'A6')
    for c in DISC_COLS:
        assert [txt(ws.cell(6, c + k).value) for k in range(5)] == [
            'Total equipments', 'Completed equipments', '% Completed', 'Remained equipments', '% Remained'], (m, c)
    disc, total, r = [], None, 7
    while True:
        name = txt(ws.cell(r, 1).value)
        assert name, (m, 'empty row before Total', r)
        rec = {'name': name, 'row': r, 'p': [[val(ws.cell(r, c + k).value) for k in range(5)] for c in DISC_COLS],
               'remark': [val(ws.cell(r, c + 5).value) for c in DISC_COLS]}
        if name == 'Total':
            total = rec
            break
        disc.append(rec)
        r += 1
    # The Total row is the sum of the discipline rows in the file; check it so a changed layout is noticed.
    for i in range(4):
        for k in (0, 1):
            assert total['p'][i][k] == sum(d['p'][i][k] for d in disc), (m, 'Total', PLATFORMS[i], k)
    # Record sheet type block.
    # Months 1-4 title this block "Monthly Preservation Record Sheet Summary"; later months add "by Record Sheet Type".
    r0 = next(x for x in range(r + 1, r + 6) if txt(ws.cell(x, 1).value).startswith('Monthly Preservation Record Sheet Summary'))
    assert [txt(ws.cell(r0 + 1, c).value) for c in TYPE_COLS] == PLATFORMS, (m, 'type platforms')
    h = r0 + 2
    assert [txt(ws.cell(h, c).value) for c in (1, 2, 4)] == ['Discipline', 'Description', 'Form No.'], (m, 'type head')
    for c in TYPE_COLS:
        assert [txt(ws.cell(h, c + k).value) for k in range(3)] == ['Total', 'Completed', '% Completed'], (m, 'type cols', c)
    types, r = [], h + 1
    while txt(ws.cell(r, 1).value):
        types.append({'disc': txt(ws.cell(r, 1).value), 'desc': txt(ws.cell(r, 2).value), 'form': txt(ws.cell(r, 4).value),
                      'p': [[val(ws.cell(r, c + k).value) for k in range(3)] for c in TYPE_COLS]})
        r += 1
    head = {}
    for cell in ('A2', 'AA2'):
        f = wf[cell].value
        head[cell] = {'text': txt(ws[cell].value), 'today': isinstance(f, str) and 'TODAY()' in f.upper()}
    return {'sheet': ws.title, 'no': m, 'title': txt(ws['A4'].value), 'type_title': txt(ws.cell(r0, 1).value), 'cutoff': head['A2'], 'month': head['AA2'], 'disc': disc, 'total': total, 'types': types}


def failures(ws):
    assert [txt(ws.cell(1, c).value) for c in range(1, len(FR_HEAD) + 1)] == FR_HEAD, 'Failure Report headers'
    # The Month column moves when the file gains columns (W on 21/12/2026, Y on 30/12/2026): find it by its header.
    mc = [c for c in range(len(FR_HEAD) + 1, ws.max_column + 1) if txt(ws.cell(1, c).value) == 'Month']
    assert len(mc) == 1, ('Month column', mc)
    out, fr = [], None
    for r in range(2, ws.max_row + 1):
        row = [ws.cell(r, c).value for c in range(1, mc[0] + 1)]
        if not any(v is not None for v in row):
            continue
        if row[0] is not None:
            fr = txt(row[0])
        out.append({'row': r, 'fr': fr, 'fac': txt(row[1]), 'disc': txt(row[8]) or None, 'status': txt(row[14]) or None,
                    'date': val(row[12]), 'closed': val(row[16]), 'month': txt(row[mc[0] - 1]) or None})
    return out


def main(src, out):
    wb = openpyxl.load_workbook(src, data_only=True)
    wf = openpyxl.load_workbook(src, data_only=False)
    # Every "Summary Month N" sheet, in order; a gap or a new naming stops the script.
    nos = sorted(int(m.group(1)) for m in (re.fullmatch(r'Summary Month (\d+)', n.strip()) for n in wb.sheetnames) if m)
    assert len(nos) >= 12 and nos == list(range(1, len(nos) + 1)), ('Summary Month sheets', nos)
    assert len(nos) == sum(n.strip().lower().startswith('summary') for n in wb.sheetnames), ('other Summary sheets', wb.sheetnames)
    data = {
        'source': {'file': 'Offshore Presevation Database.xlsx',
                   'saved': wb.properties.modified.strftime('%Y-%m-%d %H:%M') if wb.properties.modified else None},
        'platforms': PLATFORMS,
        'months': [month_sheet(wb['Summary Month %d' % m], wf['Summary Month %d' % m], m) for m in nos],
        'failures': failures(wb['Failure Report']),
    }
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
