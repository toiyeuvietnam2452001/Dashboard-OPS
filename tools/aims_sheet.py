"""AIMS project schedule (MS Project export: Task_Table, Assignment_Table) -> rows for the Notion table aims_schedule.
Values as written. Assignment rows carry only the task name, and names repeat, so they are matched in file order.
Usage: python3 -I tools/aims_sheet.py <xlsx> <source label> > rows.json"""
import datetime, json, sys, warnings
import openpyxl
warnings.simplefilter('ignore')
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
src = sys.argv[2]
def table(n):
    it = wb[n].iter_rows(values_only=True); h = next(it)
    return [dict(zip(h, r)) for r in it if any(v is not None for v in r)]
def day(v):
    if v is None: return None
    if isinstance(v, str): v = datetime.datetime.strptime(v.strip(), '%B %d, %Y %I:%M %p')
    return v.strftime('%Y-%m-%d')
tasks, asg, i, out = table('Task_Table'), table('Assignment_Table'), 0, []
for t in tasks:
    assert t['Active'] == 'Yes', t
    a = None
    if i < len(asg) and asg[i]['Task Name'].strip() == t['Name'].strip(): a = asg[i]; i += 1
    p = t['Predecessors']
    out.append({'task': t['Name'].strip(), 'task_id': int(t['ID']), 'outline': int(t['Outline Level']), 'mode': t['Task Mode'], 'duration': t['Duration'],
                'start': day(t['Start']), 'finish': day(t['Finish']), 'predecessors': None if p is None else str(p),
                'resource': a and a['Resource Name'], 'work': a and a['Work'], 'work_complete_pct': a and round(float(a['% Work Complete']) * 100, 2), 'source': src})
assert i == len(asg), f'unmatched assignment row: {asg[i]}'
print(json.dumps(out, ensure_ascii=False, indent=1))
