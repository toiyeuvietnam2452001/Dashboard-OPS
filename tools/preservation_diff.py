#!/usr/bin/env python3
"""Compare two preservation_sheet.json files before an update goes on the dashboard.

Usage: python3 -I tools/preservation_diff.py <old.json> <new.json>
Prints whether the figures differ, the KPI figures before and after (same rules as the Preservation tab: progress =
average over the months of the mean of the AQWA, CVWA and KLWA Total %; a report is closed when all its rows are
closed), what changed, and points to report to the user (completed equipment that went down, % above 100%, reports
removed, reopened or without date and status).
"""
import json
import sys


def reports(d):
    g = {}
    for r in d['failures']:
        g.setdefault(r['fr'], []).append(r)
    out = {}
    for k, v in g.items():
        det = [r for r in v if r['date'] or r['status']]
        out[k] = None if not det else 'Closed' if all(r['status'] == 'Closed' for r in det) else 'Open'
    return out


def kpi(d):
    av = [sum(m['total']['p'][i][2] for i in range(3)) / 3 for m in d['months']]
    rep = {k: s for k, s in reports(d).items() if s}
    closed = sum(s == 'Closed' for s in rep.values())
    last = d['months'][-1]
    pl = ', '.join('%s %.2f%% (%s/%s)' % (n.split()[0], p[2] * 100, p[1], p[0]) for n, p in zip(d['platforms'], last['total']['p']))
    fac = ', '.join('%s %d/%d' % (f, sum(s == 'Closed' for k, s in rep.items() if k.startswith(f)), sum(k.startswith(f) for k in rep))
                    for f in ('AQWA', 'CVWA', 'KLWA', 'KLWB'))
    return 'file %s UTC | progress %.2f%% | %s: %s | failure reports closed %d/%d (%.2f%%), open %d; closed/total %s' % (
        d['source']['saved'], sum(av) / len(av) * 100, last['sheet'], pl, closed, len(rep), closed / len(rep) * 100, len(rep) - closed, fac)


old, new = (json.load(open(p, encoding='utf-8')) for p in sys.argv[1:3])
strip = lambda d: {k: v for k, v in d.items() if k != 'source'}
print('FIGURES', 'SAME' if strip(old) == strip(new) else 'CHANGED')
print('before:', kpi(old))
print('after: ', kpi(new))
a, b = reports(old), reports(new)
print('new reports:', [k for k in b if b[k] and not a.get(k)])
print('newly closed:', [k for k in b if b[k] == 'Closed' and a.get(k) != 'Closed'])
down = []
for x, y in zip(old['months'], new['months']):
    ds = {r['name']: r for r in x['disc'] + [x['total']]}
    for r in y['disc'] + [y['total']]:
        for i, n in enumerate(new['platforms']):
            p, q = ds[r['name']]['p'][i] if r['name'] in ds else None, r['p'][i]
            if p and p[:2] != q[:2]:
                print('%s %s %s: %s/%s -> %s/%s' % (y['sheet'], n.split()[0], r['name'], p[1], p[0], q[1], q[0]))
                if q[1] < p[1]:
                    down.append('%s %s %s %s -> %s' % (y['sheet'], n.split()[0], r['name'], p[1], q[1]))
print('TO REPORT')
print('- completed went down:', down)
print('- above 100%:', ['%s %s %s %.2f%%' % (m['sheet'], n.split()[0], t['desc'], p[2] * 100) for m in new['months'] for t in m['types']
                        for n, p in zip(new['platforms'], t['p']) if isinstance(p[2], (int, float)) and p[2] > 1.00001])
print('- removed:', [k for k in a if k not in b], '| reopened:', [k for k in b if a.get(k) == 'Closed' and b[k] != 'Closed'],
      '| no date and status:', [k for k in b if b[k] is None])
