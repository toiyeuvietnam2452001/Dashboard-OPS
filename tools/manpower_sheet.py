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
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', {g: (v['plan'][35], v['actual'][35]) for g, v in out['groups'].items()})
