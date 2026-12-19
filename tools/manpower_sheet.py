"""Manpower figures from the sheet "Staffing Actual_Plan" of the mobilisation file (user decision 18 Dec 2026:
the whole Manpower section takes only this sheet). Reads the sheet's own summary rows, values as written:
  python3 tools/manpower_sheet.py <file.xlsx> tools/manpower_sheet.json
Rows (Excel row numbers, Plan/Actual): Onshore 78/79, CPP 189/190, WHP 191/192, Offshore Staff (II) 193/194,
OOSS Contractors 318/319, Services Contract 320/321, Outsource Offshore (III) 322/323, Grand Total 327/330.
Month columns: H (Jan 2024) to CE (Dec 2029). The labels of these rows are checked before anything is written."""
import json, sys, openpyxl

ROWS = {  # group: (plan row, actual row, label expected in column D)
    'Onshore': (78, 79, ('Plan Onshore Operation Staff', 'Actual Onshore Operation Staff')),
    'CPP': (189, 190, ('CPP', 'CPP')), 'WHP': (191, 192, ('WHP', 'WHP')),
    'Offshore Staff': (193, 194, ('Offshore Staff', 'Offshore Staff')),
    'OOSS Contractors': (318, 319, ('OOSS Contractors', 'OOSS Contractors')),
    'Services Contract': (320, 321, ('Services Contract', 'Services Contract')),
    'Outsource Offshore': (322, 323, ('Outsource Offshore', 'Outsource Offshore')),
    'Grand Total': (327, 330, ('Grand Total Plan', 'Grand Total Actual')),
}
wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
ws = wb['Staffing Actual_Plan']
R = list(ws.iter_rows(min_row=1, max_row=336, values_only=True))
assert R[3][7] == 2024 and R[3][67] == 2029 and R[4][7] == 'J' and R[4][78] == 'D', 'month header moved'
months = [f'{2024 + k // 12}-{k % 12 + 1:02d}' for k in range(72)]
num = lambda v: None if v is None else (int(v) if float(v).is_integer() else v)
out = {'source': 'Mob_Plan_and_Actual_OPS_11Nov2026.xlsx · Staffing Actual_Plan', 'months': months, 'groups': {}}
for g, (pr, ar, (pl, al)) in ROWS.items():
    assert str(R[pr - 1][3]).strip() == pl and str(R[ar - 1][3]).strip() == al, (g, R[pr - 1][3], R[ar - 1][3])
    out['groups'][g] = {'plan': [num(R[pr - 1][7 + k]) for k in range(72)], 'actual': [num(R[ar - 1][7 + k]) for k in range(72)]}
# Position rows (user request 19 Dec 2026: show where the gap is): each Plan row with the Actual row under it, values
# as written (numbers, blanks, text such as "Vacant"). Section = the summary row the position belongs to:
# Onshore rows 8-77; offshore staff rows 85-188 (column C "WHP" -> WHP, else CPP); outsource rows 196-317 (column C
# "Services Contract" -> Services Contract, else OOSS Contractors).
def sec(i):
    c = str(R[i - 1][2] or '').strip()
    if 8 <= i <= 77: return 'Onshore'
    if 85 <= i <= 188: return 'WHP' if c == 'WHP' else 'CPP'
    if 196 <= i <= 317: return 'Services Contract' if c == 'Services Contract' else 'OOSS Contractors'
out['positions'] = []
for i in range(8, 318):
    if not sec(i) or R[i - 1][1] != 'Plan': continue
    a = R[i]
    assert a[1] == 'Actual' and a[3] == R[i - 1][3], ('position pair', i)
    out['positions'].append({'sec': sec(i), 'grp': str(R[i - 1][2] or '').strip(), 'name': str(R[i - 1][3]).strip(), 'row': i,
                             'plan': [num(v) if isinstance(v, (int, float)) else v for v in R[i - 1][7:79]],
                             'actual': [num(v) if isinstance(v, (int, float)) else v for v in a[7:79]]})
# Summary cells typed in by hand rather than a formula (user question 19 Dec 2026: why the OOSS gap shows no position):
# month indexes per group, so the page can say that the total does not come from the position rows.
wf = openpyxl.load_workbook(sys.argv[1], read_only=True)['Staffing Actual_Plan']
F = list(wf.iter_rows(min_row=1, max_row=336, values_only=True))
typed = lambda v: v is not None and not str(v).startswith('=')
out['typed'] = {g: {'plan': [k for k in range(72) if typed(F[pr - 1][7 + k])], 'actual': [k for k in range(72) if typed(F[ar - 1][7 + k])]} for g, (pr, ar, _) in ROWS.items()}
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', {g: (v['plan'][35], v['actual'][35]) for g, v in out['groups'].items()})
