#!/usr/bin/env python3
"""Mandatory training progress by group, from sheet "PROGRESS BY GROUPS" of 01_TRAINING PROGRESS AND RECORDS - ALL.xlsm.

Usage: python3 -I tools/training_sheet.py <file.xlsm> tools/training_sheet.json

Reads the cached values of two blocks, as written: "ALL CREW" (rows 7-15) and "PQPOC" (rows 20-26), columns
B (Area), C Planned, D Earned, E Balance, F % COMP of the MANDATORY group. These are the blocks behind the file's
own charts "MANDATORY TRAINING PROGRESS - ALL CREW" and "... - PQPOC OFFSHORE STAFF". Header labels are checked
first, so a moved block stops the script instead of giving wrong figures. No personal data is read.
"""
import json
import sys

import openpyxl


def txt(v):
    return ' '.join(str(v).split()) if v is not None else ''


def block(ws, title_row, title):
    assert txt(ws[f'B{title_row}'].value) == title, (title_row, ws[f'B{title_row}'].value)
    h1, h2 = title_row + 1, title_row + 2
    assert txt(ws[f'B{h1}'].value) == 'Area' and txt(ws[f'C{h1}'].value) == 'MANDATORY', (h1, ws[f'C{h1}'].value)
    assert [txt(ws[f'{c}{h2}'].value) for c in 'CDEF'] == ['Planned', 'Earned', 'Balance', '% COMP'], h2
    rows, r = [], h2 + 1
    while True:
        g = txt(ws[f'B{r}'].value)
        assert g, ('empty row before Total', r)
        rec = {'group': g, 'row': r, 'planned': ws[f'C{r}'].value, 'earned': ws[f'D{r}'].value,
               'balance': ws[f'E{r}'].value, 'pct': ws[f'F{r}'].value}
        if g == 'Total':
            return {'title': title, 'rows': rows, 'total': rec}
        rows.append(rec)
        r += 1


def main(src, out):
    wb = openpyxl.load_workbook(src, data_only=True, read_only=False)
    ws = wb['PROGRESS BY GROUPS']
    data = {
        'source': {'file': '01_TRAINING PROGRESS AND RECORDS - ALL.xlsm', 'sheet': 'PROGRESS BY GROUPS',
                   'saved': wb.properties.modified.strftime('%Y-%m-%d') if wb.properties.modified else None},
        'all_crew': block(ws, 4, 'ALL CREW'),
        'pqpoc': block(ws, 17, 'PQPOC'),
    }
    for b in (data['all_crew'], data['pqpoc']):
        t = b['total']
        assert t['planned'] == sum(x['planned'] for x in b['rows']) and t['earned'] == sum(x['earned'] for x in b['rows']), b['title']
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write('\n')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
