"""CBTA data for the Training tab, taken as written from three files the user sent (20 Dec 2026):

  python3 tools/cbta_sheet.py <CPP_CBTA_Modules.xlsx> <WHP_CBTA_Modules.xlsx> <CPP_WHP_CBTA_Progress_Report.xlsx> tools/cbta_sheet.json

- CPP module file: sheets "CPP-P&P CBTA", "CPP- E&I CBTA", "CPP M&R CBTA", "Deck Crew CBTA" (one row per module).
- WHP module file: sheets "WHP P&P CBTA", "WHP E&I CBTA", "WHP M&R CBTA".
- Progress report: the latest "CBTA Report 2026 Week NN" sheet (highest week number; "-Rev" sheets only when
  they are the latest). Development block (rows 9-17), Theorycel Assessment (19-29), OJT Assessment (32-42),
  Overall Assessment (44) and the weekly time line (49+), every figure as in the cells.
Header labels are checked before anything is read, so a moved block stops the script instead of giving wrong figures.
"""
import datetime, json, re, sys, warnings
import openpyxl

warnings.filterwarnings('ignore')


def iso(v):
    return v.date().isoformat() if isinstance(v, datetime.datetime) else v


def txt(v):
    if v is None:
        return None
    s = str(v).replace('\xa0', ' ').strip()
    return s or None


def modules(path, plat, sheets):
    wb = openpyxl.load_workbook(path, data_only=True)
    out = []
    for team, name in sheets:
        ws = wb[name]
        # header row: the row whose column B reads "No."
        hr = next(r for r in range(1, 10) if txt(ws.cell(r, 2).value) == 'No.')
        head = {txt(ws.cell(hr, c).value): c for c in range(1, ws.max_column + 1) if txt(ws.cell(hr, c).value)}
        for k in ('Description', 'Document No.', 'Defined Module', 'Status'):
            assert k in head, (name, k, head)
        area = {}
        for m in ws.merged_cells.ranges:
            if m.min_col == 1:
                for r in range(m.min_row, m.max_row + 1):
                    area[r] = txt(ws.cell(m.min_row, 1).value)
        for r in range(hr + 1, ws.max_row + 1):
            no = ws.cell(r, 2).value
            if not isinstance(no, (int, float)) or not txt(ws.cell(r, head['Description']).value):
                continue
            row = {'platform': plat, 'team': team, 'sheet': name, 'row': r, 'no': int(no),
                   'area': area.get(r, txt(ws.cell(r, 1).value)),
                   'module': txt(ws.cell(r, head['Description']).value),
                   'doc_no': txt(ws.cell(r, head['Document No.']).value),
                   'defined': txt(ws.cell(r, head['Defined Module']).value),
                   'status': txt(ws.cell(r, head['Status']).value)}
            for k, f in (('Date', 'date'), ('Develope Module', 'develop'), ('Develop Module', 'develop'),
                         ('Theoretical T & A', 'theory_period'), ('On Job Training', 'ojt_period'), ('Develop By', 'developer')):
                if k in head:
                    v = iso(ws.cell(r, head[k]).value)
                    row[f] = txt(v) if not isinstance(v, (int, float)) else v
            out.append(row)
    return out


def report(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    weeks = []
    for n in wb.sheetnames:
        m = re.match(r'CBTA Report\s+(\d{4}) Week (\d+)(.*)$', n)
        if m:
            weeks.append((int(m.group(1)), int(m.group(2)), bool(m.group(3).strip()), n))
    weeks.sort(key=lambda w: (w[0], w[1], w[2]))
    name = weeks[-1][3]
    ws = wb[name]
    v = lambda a: ws[a].value
    assert txt(v('C8')) == 'Development' and txt(v('C11')) == 'Modules' and txt(v('C15')) == 'Progress', name
    assert txt(v('A19')) == 'Theorycel  Assessment'.replace('  ', ' ') or 'Theorycel' in str(v('A19')), v('A19')
    assert 'OJT' in str(v('A32')) and txt(v('C44')) == 'Overall Assessment', (v('A32'), v('C44'))
    cpp = [('P&P', 'D'), ('E&I', 'E'), ('M&R', 'F'), ('Deck crew', 'G')]
    whp = [('P&P', 'I'), ('E&I', 'J'), ('M&R', 'K')]
    # the team header cells (row 10) must read as expected
    for t, c in cpp + whp:
        assert txt(v(c + '10')).replace(' ', '').lower() == t.replace(' ', '').lower(), (c, v(c + '10'))

    def dev(t, c):
        return {'team': t, 'modules': v(c + '11'), 'developing': v(c + '12'), 'review': v(c + '13'), 'completed': v(c + '14'), 'progress': v(c + '15')}

    def ass(t, c, r0):
        # r0: Modules row; Progress r0+1, Manpower r0+3, Assessed r0+4, Assess Point r0+5, Ratio r0+6, weighted r0+7
        return {'team': t, 'modules': v(f'{c}{r0}'), 'progress': v(f'{c}{r0 + 1}'), 'manpower': txt(v(f'{c}{r0 + 3}')),
                'assessed': v(f'{c}{r0 + 4}'), 'points': v(f'{c}{r0 + 5}'), 'ratio': v(f'{c}{r0 + 6}'), 'weighted': v(f'{c}{r0 + 7}')}
    assert txt(v('C21')) == 'Modules' and txt(v('C25')) == 'Assessed' and txt(v('C26')) == 'Assess Point', 'theory block'
    assert txt(v('C34')) == 'Modules' and txt(v('C38')) == 'Assessed' and txt(v('C39')) == 'Assess Point', 'OJT block'
    plat = lambda c, r0: {'progress': v(f'{c}{r0 + 1}'), 'assessed': v(f'{c}{r0 + 4}'), 'points': v(f'{c}{r0 + 5}'), 'ratio': v(f'{c}{r0 + 6}'), 'weighted': v(f'{c}{r0 + 7}')}
    out = {
        'sheet': name, 'year': v('D1'), 'week': v('D2'), 'from': iso(v('D3')), 'to': iso(v('D4')),
        'dev': {'CPP': [dev(t, c) for t, c in cpp], 'WHP': [dev(t, c) for t, c in whp],
                'totals': {'CPP': {'modules': v('H11'), 'completed': v('H14'), 'progress': v('H15')},
                           'WHP': {'modules': v('L11'), 'completed': v('L14'), 'progress': v('L15')}, 'all_modules': v('M11')},
                'overall': v('G17')},
        'theory': {'CPP': [ass(t, c, 21) for t, c in cpp], 'WHP': [ass(t, c, 21) for t, c in whp],
                   'totals': {'CPP': plat('H', 21), 'WHP': plat('L', 21), 'all_points': v('M26')}, 'overall': v('D29')},
        'ojt': {'CPP': [ass(t, c, 34) for t, c in cpp], 'WHP': [ass(t, c, 34) for t, c in whp],
                'totals': {'CPP': plat('H', 34), 'WHP': plat('L', 34), 'all_points': v('M39')}, 'overall': v('D42')},
        'overall_assessment': v('E44'),
    }
    # weekly time line (C: week, D: development, E: theory, F: OJT, G: overall assessment), up to the report week
    assert txt(v('C49')) == 'Time line (weeks)', v('C49')
    tl = []
    for r in range(51, ws.max_row + 1):
        wk = v(f'C{r}')
        if not isinstance(wk, (int, float)) or wk > out['week']:
            continue
        num = lambda x: float(str(x).replace(',', '.')) if x not in (None, '') else None
        tl.append({'week': int(wk), 'dev': num(v(f'D{r}')), 'theory': num(v(f'E{r}')), 'ojt': num(v(f'F{r}')), 'overall': num(v(f'G{r}'))})
    out['timeline'] = tl
    return out


cpp_f, whp_f, rep_f, dst = sys.argv[1:5]
mods = modules(cpp_f, 'CPP', [('P&P', 'CPP-P&P CBTA'), ('E&I', 'CPP- E&I CBTA'), ('M&R', 'CPP M&R CBTA'), ('Deck crew', 'Deck Crew CBTA')]) \
    + modules(whp_f, 'WHP', [('P&P', 'WHP P&P CBTA'), ('E&I', 'WHP E&I CBTA'), ('M&R', 'WHP M&R CBTA')])
rep = report(rep_f)
data = {'source': {'cpp': 'CPP_CBTA_Modules.xlsx', 'whp': 'WHP_CBTA Modules develop tracking - Final.xlsx',
                   'report': 'CPP & WHP CBTA Progress Report weekly.xlsx', 'report_sheet': rep['sheet']},
        'modules': mods, 'report': rep}
json.dump(data, open(dst, 'w'), ensure_ascii=False, indent=1)
from collections import Counter
print(len(mods), Counter((m['platform'], m['team'], m['status']) for m in mods))
print(rep['sheet'], rep['week'], rep['from'], rep['to'], len(rep['timeline']))
