"""Build the Vercel dashboard: index.html (reads data.json at load) + data.json.

usage: build.py <gen dir> <data dir> <out dir>
"""
import datetime as dt, json, os, re, sys

G, D, OUT = sys.argv[1:4]
IDS = ['meta', 'manpower', 'staffing', 'cbta', 'mandatory', 'vendor_training', 'orr_teams', 'orr_curve', 'orr_elements',
       'orr_groups', 'procedures', 'packages_no_pr', 'pr_pipeline', 'cmms', 'workstreams', 'permits', 'precom_plan',
       'startup_sequence', 'readiness', 'milestones', 'hse_matrix', 'cbta_modules', 'orr_team_plan', 'tender_schedule',
       'orr_departments', 'orr_risks', 'contract_packages',
       'manpower_groups', 'edms_reports', 'edms_schedule', 'edms_activities', 'aims_schedule',
       'preservation_failures', 'construction_certs', 'construction_cert_notes', 'pressure_vessels', 'gas_fields']
data = {i: json.load(open(os.path.join(D, i + '.json'))) for i in IDS}
data['_updated_at'] = '2026-10-21T00:00:00Z'
VI = json.load(open(os.path.join(G, 'i18n-vi.json'), encoding='utf-8'))

page = open(os.path.join(G, 'page.html')).read()
import base64
FAVICON = base64.b64encode(open(os.path.join(G, 'favicon.png'), 'rb').read()).decode()  # leaf mark of tools/logo.png
TOUCHICON = base64.b64encode(open(os.path.join(G, 'apple-touch-icon.png'), 'rb').read()).decode()
page = page.replace('{{LOGO}}', 'data:image/png;base64,' + base64.b64encode(open(os.path.join(G, 'logo.png'), 'rb').read()).decode())
style, body = page.split('</style>', 1)
style = style.replace('<style>', '')
body = re.sub(r'<script>(.*?)</script>', lambda m: '<script>(function(){' + m.group(1) + '\n})();</script>', body, flags=re.S)
# Translate the fixed text once the markup is parsed, before the drawing scripts run.
body = body.replace('<script>', "<script>dash._translateStatic(document.getElementById('dash-root'));</script>\n<script>", 1)
d3 = open(os.path.join(G, 'd3.min.js')).read().replace('</script', '<\\/script')

tokens = """
:root{--color-bg:#edf0f6;--color-panel:#ffffff;--color-fg:#18213a;--color-fg-muted:#5a6680;--color-border-line:#dde3ed;--shadow-card:0 1px 2px rgba(24,36,72,.06),0 8px 20px -12px rgba(24,36,72,.18);
--color-ok:#1f7a4d;--color-warn:#a8650a;--color-bad:#c0392b;
--s1:#1f6fb2;--s2:#2a9d8f;--s3:#e0a526;--s4:#7b5ea7;--s5:#d1495b;--s6:#5c7a2e;--s7:#8d6e63;--s8:#455a64;
--cds-chart-grid:#e8ecf1;--cds-chart-axis:#b7c0cc;--cds-chart-reference:#7d8794;--cds-chart-muted:#9aa5b4;--cds-chart-status-critical:#d1495b;
--cds-surface-popover:#ffffff;--cds-border:#d6dbe2;--cds-shadow-popover:0 4px 16px rgba(20,30,45,.12);--cds-text-secondary:#5d6878;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:16px;--cds-gap-lg:24px;--cds-gap-xl:40px;
--cds-pad-xs:4px;--cds-pad-sm:8px;--cds-pad-md:12px;--cds-pad-lg:20px;--cds-radius:8px;
--cds-font-size-caption:12.5px;--cds-font-size-body:14.5px;--cds-font-size-heading:16px;--cds-font-size-title:30px;--cds-font-weight-medium:600;
--cds-dur-slow:.3s;--brand:#2B3990;--brand-2:#00A14B;--brand-ink:#2B3990;--brand-tint:#EEF0FA;--brand-line:#C9CEEC;--rag-g:#1F7A4D;--rag-a:#B7791F;--rag-r:#C0392B;--rag-a-tint:#FDF6E7;--rag-a-line:#F0D9A8;--rag-r-tint:#FCEEEC;--rag-r-line:#F2C4BE;--led:#00A14B;--led-head:#00D26A;--font-anthropic-sans:'IBM Plex Sans',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;--font-anthropic-serif:'Source Serif 4',Georgia,serif;color-scheme:light}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--color-bg:#0d1322;--color-panel:#162035;--color-fg:#e7ebf3;--color-fg-muted:#9ba7bf;--color-border-line:#26314b;--shadow-card:0 1px 2px rgba(0,0,0,.35),0 10px 24px -14px rgba(0,0,0,.7);
--color-ok:#5cc28d;--color-warn:#e5a83b;--color-bad:#ef6f62;--s1:#5aa3e0;--s2:#4cc0b0;--s3:#f0c04a;--s4:#a58bd0;--s5:#ef6f62;--s6:#93b85a;--s7:#b89a8e;--s8:#90a4ae;
--cds-chart-grid:#243049;--cds-chart-axis:#45526b;--cds-chart-reference:#8b96a3;--cds-chart-muted:#6b7786;--cds-chart-status-critical:#ef6f62;
--cds-surface-popover:#1d2842;--cds-border:#34405c;--cds-shadow-popover:0 4px 16px rgba(0,0,0,.4);--cds-text-secondary:#9aa5b4;--brand:#4C5BC4;--brand-ink:#9EA8F0;--brand-tint:#1E2440;--brand-line:#34407A;--rag-g:#5CC28D;--rag-a:#E5A83B;--rag-r:#EF6F62;--rag-a-tint:#2A2414;--rag-a-line:#5A4A20;--rag-r-tint:#2C1A1A;--rag-r-line:#5E2C28;--led:#1FC46B;--led-head:#B4FAD2;color-scheme:dark}}
:root[data-theme="dark"]{--color-bg:#0d1322;--color-panel:#162035;--color-fg:#e7ebf3;--color-fg-muted:#9ba7bf;--color-border-line:#26314b;--shadow-card:0 1px 2px rgba(0,0,0,.35),0 10px 24px -14px rgba(0,0,0,.7);
--color-ok:#5cc28d;--color-warn:#e5a83b;--color-bad:#ef6f62;--s1:#5aa3e0;--s2:#4cc0b0;--s3:#f0c04a;--s4:#a58bd0;--s5:#ef6f62;--s6:#93b85a;--s7:#b89a8e;--s8:#90a4ae;
--cds-chart-grid:#243049;--cds-chart-axis:#45526b;--cds-chart-reference:#8b96a3;--cds-chart-muted:#6b7786;--cds-chart-status-critical:#ef6f62;
--cds-surface-popover:#1d2842;--cds-border:#34405c;--cds-shadow-popover:0 4px 16px rgba(0,0,0,.4);--cds-text-secondary:#9aa5b4;--brand:#4C5BC4;--brand-ink:#9EA8F0;--brand-tint:#1E2440;--brand-line:#34407A;--rag-g:#5CC28D;--rag-a:#E5A83B;--rag-r:#EF6F62;--rag-a-tint:#2A2414;--rag-a-line:#5A4A20;--rag-r-tint:#2C1A1A;--rag-r-line:#5E2C28;--led:#1FC46B;--led-head:#B4FAD2;color-scheme:dark}
@media print{:root,:root[data-theme]{--color-bg:#ffffff;--color-panel:#ffffff;--color-fg:#1b2430;--color-fg-muted:#5d6878;--color-border-line:#d6dbe2;--shadow-card:none;--brand-ink:#2B3990;--brand-tint:#EEF0FA;--rag-a-tint:#FDF6E7;--rag-r-tint:#FCEEEC;color-scheme:light}body{font-size:12px}}
html,body{margin:0;background:var(--color-bg);color:var(--color-fg);font-family:var(--font-anthropic-sans);font-size:14px}
#dash-root{max-width:1280px;margin-inline:auto;padding-block:24px 40px;padding-left:max(var(--dash-gutter,16px),env(safe-area-inset-left,0px));padding-right:max(var(--dash-gutter,16px),env(safe-area-inset-right,0px))}
.dash-skeleton{color:transparent!important;background:var(--cds-chart-grid);border-radius:4px}
[hidden]{display:none!important}
.ops-foot{margin-top:24px;color:var(--color-fg-muted);font-size:12px;line-height:1.5}
.ops-stale{color:var(--color-bad)}
"""

# data.json is read synchronously so every page script below sees the same numbers;
# the embedded copy is only a fallback when data.json can't be read.
# Keep every version of the preservation figures: a new copy, with the time it first went on the dashboard (Vietnam
# time), whenever tools/preservation_sheet.json differs from the last one saved. Earlier days read these copies.
def keep_preservation():
    folder = os.path.join(sys.argv[3], 'history', 'preservation')
    path = os.path.join(folder, 'index.json')
    if not os.path.exists(path):
        return
    new = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preservation_sheet.json'), encoding='utf-8').read()
    idx = json.load(open(path, encoding='utf-8'))
    if json.loads(new) == json.load(open(os.path.join(folder, idx[-1]['file']), encoding='utf-8')):
        return
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=7)))
    name = now.strftime('%Y-%m-%d-%H%M') + '.json'
    open(os.path.join(folder, name), 'w', encoding='utf-8').write(new)
    idx = [v for v in idx if v['file'] != name] + [{'from': now.strftime('%Y-%m-%d %H:%M'), 'file': name}]
    json.dump(idx, open(path, 'w', encoding='utf-8'))


keep_preservation()

shim = """<script>
window.dash = (function () {
  var FALLBACK = %s;
  // Language: ?lang=en|vi in the address wins, else the viewer's last choice, else English.
  var VI = %s, lang = 'en';
  try { if (localStorage.getItem('ops-lang') === 'vi') lang = 'vi'; } catch (e) {}
  var qLang = (location.search.match(/[?&]lang=(en|vi)(?:&|$)/) || [])[1]; if (qLang) lang = qLang;
  // Theme: the viewer's choice from the switch (bottom right), else the device setting.
  try { var th = localStorage.getItem('ops-theme'); if (th === 'light' || th === 'dark') document.documentElement.setAttribute('data-theme', th); } catch (e) {}
  if (lang === 'vi') {
    document.documentElement.lang = 'vi';
    document.title = VI.ui[document.title] || document.title;
    d3.formatDefaultLocale({ decimal: ',', thousands: '.', grouping: [3], currency: ['', ' ₫'], minus: '\u2212' });
  }
  var own = function (o, k) { return k != null && Object.prototype.hasOwnProperty.call(o, k); };
  function translateStatic(root) {
    if (lang !== 'vi' || !root) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(function (n) {
      var p = n.parentNode, t = n.nodeValue, k = t.trim();
      if (!k || !p || p.closest('script,style')) return;
      var v = p.hasAttribute('data-vi') ? p.getAttribute('data-vi') : own(VI.ui, k) ? VI.ui[k] : null;
      if (v == null) return;
      var i = t.indexOf(k); n.nodeValue = t.slice(0, i) + v + t.slice(i + k.length);
    });
    root.querySelectorAll('[title],[placeholder],[aria-label]').forEach(function (e) {
      ['title', 'placeholder', 'aria-label'].forEach(function (a) { var v = (e.getAttribute(a) || '').trim(); if (own(VI.ui, v)) e.setAttribute(a, VI.ui[v]); });
    });
  }
  function setLang(l) {
    try { localStorage.setItem('ops-lang', l); } catch (e) {}
    var q = new URLSearchParams(location.search); q.set('lang', l);
    location.assign(location.pathname + '?' + q.toString() + location.hash);
  }
  var DATA = FALLBACK, live = false;
  function getJSON(url, cached) {
    try {
      var x = new XMLHttpRequest();
      x.open('GET', cached ? url : url + (url.indexOf('?') < 0 ? '?' : '&') + 't=' + Date.now(), false);
      x.send();
      return x.status === 200 ? JSON.parse(x.responseText) : null;
    } catch (e) { return null; }
  }
  // The live figures come from api/data (Notion, edge-cached ~60 s); data.json, written by GitHub Actions,
  // stands in when Notion cannot be reached. Earlier days and versions are read from history/.
  var asked = (location.search.match(/[?&]date=(\\d{4}-\\d{2}-\\d{2})/) || [])[1] || null;
  var askedAt = asked && ((location.search.match(/[?&]at=(\\d{4})/) || [])[1] || null);
  var viewDate = null, viewAt = null, missingDate = null, source = null, apiURL = 'api/data';
  function use(d, src, url) { if (d && d.manpower) { DATA = d; live = true; source = src; if (url) apiURL = url; return true; } return false; }
  // An earlier day: history/<date>.json (its latest figures) or, with ?at=HHMM, one saved version of it.
  if (asked) {
    if (askedAt && use(getJSON('history/' + asked + '/' + askedAt + '.json'), 'archive')) { viewDate = asked; viewAt = askedAt; }
    else if (use(getJSON('history/' + asked + '.json'), 'archive')) viewDate = asked;
    else missingDate = asked;
  }
  if (!live) use(getJSON('api/data', true), 'notion') || use(getJSON('data.json'), 'file');
  var index = { latest: null, reports: [] };
  if (DATA._reports) index = { latest: DATA._current, reports: DATA._reports.slice().reverse() };
  else index = getJSON('history/index.json') || index;
  var meta = (DATA.meta || [])[0] || {};
  // Manpower (user decision 18 Dec 2026): the whole Manpower section takes only the sheet "Staffing Actual_Plan"
  // of the mobilisation file (tools/manpower_sheet.json, from tools/manpower_sheet.py), not Notion. Its summary
  // rows are used as written. Actual figures for months after the report month go to *_actual_fc, drawn dashed.
  var MP = %s;
  if (!viewDate && MP && MP.groups) {
    var rm = String(meta.as_of || meta.report_date || new Date().toISOString().slice(0, 10)).slice(0, 7), G = MP.groups, mo = MP.months;
    var split = function (m, v) { return m <= rm ? [v, null] : [null, v]; };
    DATA.manpower = mo.map(function (m, k) {
      var r = { month: m };
      [['total', 'Grand Total'], ['onshore', 'Onshore'], ['offshore', 'Offshore Staff'], ['outsource', 'Outsource Offshore']].forEach(function (p) {
        var g = G[p[1]], sp = split(m, g.actual[k]); r[p[0] + '_plan'] = g.plan[k]; r[p[0] + '_actual'] = sp[0]; r[p[0] + '_actual_fc'] = sp[1];
      });
      return r;
    });
    DATA.manpower_groups = [];
    Object.keys(G).forEach(function (n, i) {
      if (n === 'Grand Total') return;
      mo.forEach(function (m, k) { var sp = split(m, G[n].actual[k]); DATA.manpower_groups.push({ group: n, order: i + 1, month: m, key: n + ' ' + m, plan: G[n].plan[k], actual: sp[0], actual_fc: sp[1] }); });
    });
    var at = function (n, f) { var k = mo.indexOf(rm); return k < 0 ? null : G[n][f][k]; };
    DATA.staffing = [['Onshore', 'Onshore'], ['Offshore', 'Offshore Staff'], ['Outsource (Offshore)', 'Outsource Offshore']].map(function (p) { return { group: p[0], filled: at(p[1], 'actual'), required: at(p[1], 'plan') }; });
    DATA._mp_source = MP.source;
    window.MP_POS = MP.positions ? { months: mo, list: MP.positions, typed: MP.typed || {} } : null;
  }
  // CBTA (user request 20 Dec 2026): the Training tab takes module development and the theory / OJT assessment
  // from the CPP and WHP module files and the weekly CBTA progress report (tools/cbta_sheet.json, from
  // tools/cbta_sheet.py), as written. Archived days keep their Notion figures (window.CBTA stays unset).
  var CB = %s;
  if (!viewDate && CB && CB.modules && CB.report) {
    window.CBTA = CB;
    // The tables the Overview and the Changes tab read take the same figures (Notion stays as it is).
    var R = CB.report, asm = function (k, p, t) { var x = (R[k][p] || []).filter(function (r) { return r.team === t; })[0]; return x ? x.progress * 100 : null; };
    DATA.cbta = [];
    ['CPP', 'WHP'].forEach(function (p) { (R.dev[p] || []).forEach(function (d) {
      DATA.cbta.push({ platform: p, team: d.team, modules: d.modules, developing: d.developing, review: d.review, completed: d.completed, theory_pct: asm('theory', p, d.team), ojt_modules: d.modules, ojt_pct: asm('ojt', p, d.team) });
    }); });
    DATA.cbta_modules = CB.modules;
  }
  // Mandatory training (user request 20 Dec 2026): sheet "PROGRESS BY GROUPS" of 01_TRAINING PROGRESS AND RECORDS - ALL.xlsm,
  // blocks ALL CREW and PQPOC, as written (tools/training_sheet.json, from tools/training_sheet.py). Current report only.
  var TM = %s;
  if (!viewDate && TM && TM.all_crew) window.TRN_MAND = TM;
  // Preservation (user request 21/12/2026): sheets Summary Month 1-12 and Failure Report of "Offshore Presevation
  // Database.xlsx", as written (tools/preservation_sheet.json, from tools/preservation_sheet.py). A saved day reads the version that
  // was on the dashboard at the end of that day (or at ?at=) from history/preservation/ (user request 30/12/2026).
  var PV = %s;
  if (viewDate) {
    var pvAt = viewDate + ' ' + (viewAt ? viewAt.slice(0, 2) + ':' + viewAt.slice(2) : '23:59');
    var pvV = (getJSON('history/preservation/index.json') || []).filter(function (v) { return v.from <= pvAt; }).pop();
    PV = pvV ? getJSON('history/preservation/' + pvV.file) : null;
  }
  if (PV && PV.months && PV.failures) window.PRES = PV;
  // Pre-commissioning and commissioning (user request 21/12/2026): sheets STATUS and Master Plan of "CPP_LQ pre-com and
  // commissioning schedule (Execution) N02.xlsx", as written (tools/precom_sheet.json, from tools/precom_sheet.py). Current report only.
  var PC = %s;
  if (!viewDate && PC && PC.systems && PC.activities) window.PRECOM = PC;
  // Pre-com tab, Schedule and progress (user request 21/12/2026): the 21/12/2026 copy of the same schedule file
  // (tools/precom_sched.json, from tools/precom_sched.py), kept apart from the Training data above. Current report only.
  var PS = %s;
  if (!viewDate && PS && PS.activities) window.PRECOM2 = PS;
  // The report just before this one, for "change since last report" figures; fetched after the page draws.
  var prevDate = null;
  (index.reports || []).forEach(function (r) { if (meta.report_date && r.date < meta.report_date && (!prevDate || r.date > prevDate)) prevDate = r.date; });
  // Re-check Notion every minute; reload when someone has edited this report.
  if (source === 'notion') {
    setInterval(function () {
      fetch(apiURL).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
        if (j && j._updated_at && j._updated_at !== DATA._updated_at) location.reload();
      }).catch(function () {});
    }, 60000);
  }
  // A new version of the page (new code or figures embedded in it) reloads open copies within two minutes, so
  // the Overview always reflects what every tab shows (user request 18 Dec 2026).
  if (!asked && window.fetch) {
    var tagOf = function () { return fetch(location.pathname, { method: 'HEAD', cache: 'no-store' }).then(function (r) { return r.ok ? (r.headers.get('etag') || r.headers.get('last-modified')) : null; }).catch(function () { return null; }); };
    tagOf().then(function (t0) { if (t0) setInterval(function () { tagOf().then(function (t) { if (t && t !== t0) location.reload(); }); }, 120000); });
  }
  var res = {}, fns = [];
  function input(i) { return i in DATA ? DATA[i] : res[i]; }
  var api = {
    live: live, updatedAt: DATA._updated_at, source: source, prev: null, prevDate: null,
    reports: index.reports || [], latestDate: index.latest, viewDate: viewDate, viewAt: viewAt, missingDate: missingDate,
    archived: !!viewDate && (viewDate !== index.latest || !!viewAt),
    // A saved earlier day is never live, whatever state it was saved with.
    state: viewDate && (viewDate !== index.latest || viewAt) ? 'closed' : meta.state || null, carriedFrom: DATA._carried_from || null,
    data: function (id) { var d = input(id); return d === undefined ? { status: 'missing', data: [], meta: [] } : { status: 'ok', data: d, refreshing: false, meta: [] }; },
    calc: function (id, o) { try { res[id] = o.fn.apply(null, o.inputs.map(function (i) { return input(i) || []; })); } catch (e) { console.error('calc ' + id, e); } },
    loader: function () {},
    onData: function (fn) { fns.push(fn); fn(); },
    colors: ['var(--s1)', 'var(--s2)', 'var(--s3)', 'var(--s4)', 'var(--s5)', 'var(--s6)', 'var(--s7)', 'var(--s8)'],
    setLink: function (n) { try { history.replaceState(null, '', '#' + n); } catch (e) {} },
    params: function () { return {}; }, setParams: function () {}, resetParams: function () {}, refresh: function () {},
    _redraw: function () { fns.forEach(function (f) { f(); }); },
    lang: lang, setLang: setLang, _translateStatic: translateStatic,
    // L('English', 'Tiếng Việt') picks the text for the current language; D(value) translates a known data label.
    L: function (en, vi) { return lang === 'vi' ? vi : en; },
    D: function (s) { return lang === 'vi' && own(VI.data, s) ? VI.data[s] : s; }
  };
  if (prevDate) {
    var json = function (u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); };
    json('api/data?date=' + prevDate).then(function (j) { return j && j.manpower ? j : json('history/' + prevDate + '.json'); }).then(function (j) {
      if (j && j.manpower) { api.prev = j; api.prevDate = prevDate; api._redraw(); }
    });
  }
  return api;
})();
var __rt; window.addEventListener('resize', function () { clearTimeout(__rt); __rt = setTimeout(dash._redraw, 150); });
</script>""" % (json.dumps(data, ensure_ascii=False), json.dumps({'ui': VI['ui'], 'data': VI['data']}, ensure_ascii=False),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manpower_sheet.json')).read(),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cbta_sheet.json')).read(),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'training_sheet.json')).read(),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preservation_sheet.json')).read(),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'precom_sheet.json')).read(),
       open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'precom_sched.json')).read())

foot = """<div class="ops-docctl" id="docctl" hidden></div>
<p class="ops-foot" id="ops-foot"></p>
<script>(function(){
  var f = document.getElementById('ops-foot'), m = (dash.data('meta').data || [])[0] || {}, L = dash.L;
  var t = dash.updatedAt ? new Date(dash.updatedAt) : null;
  var when = t && !isNaN(t) ? t.toLocaleString(L('en-GB', 'vi-VN'), { timeZone: 'Asia/Ho_Chi_Minh', hour12: false, day: 'numeric', month: L('short', '2-digit'), year: 'numeric', hour: '2-digit', minute: '2-digit' }) : '—';
  f.textContent = L('Source: ', 'Nguồn: ') + (m.report_title || 'OPS Dashboard Data') + (m.prepared_by ? ', ' + m.prepared_by : '')
    + (dash.source === 'notion' ? L(' · Live from Notion, last edited ', ' · Trực tiếp từ Notion, sửa lần cuối ') : L(' · Data updated ', ' · Số liệu cập nhật ')) + when + L(' (Vietnam time).', ' (giờ Việt Nam).');
  var dc = document.getElementById('docctl'), items = [[L('Document no.', 'Số tài liệu'), m.doc_no], [L('Revision', 'Phiên bản'), m.revision], [L('Classification', 'Mức độ mật'), dash.D(m.classification)], [L('Prepared by', 'Người lập'), m.prepared_by], [L('Reviewed by', 'Người soát xét'), m.reviewed_by], [L('Approved by', 'Người phê duyệt'), m.approved_by]].filter(function (x) { return x[1]; });
  if (items.length) { dc.hidden = false; items.forEach(function (x) { var d = document.createElement('div'), s = document.createElement('span'); s.textContent = x[0]; d.append(s, x[1]); dc.append(d); }); }
  var cls = document.getElementById('doc-class'); if (cls && m.classification) { cls.hidden = false; cls.textContent = dash.D(m.classification); }
  if (!dash.live) { var s = document.createElement('span'); s.className = 'ops-stale'; s.textContent = L(' Could not read data.json; showing fallback data.', ' Không đọc được data.json; đang hiển thị số liệu dự phòng.'); f.append(s); }
})();</script>"""

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>OPS Readiness Dashboard</title>
<link rel="icon" type="image/png" sizes="64x64" href="data:image/png;base64,{FAVICON}">
<link rel="apple-touch-icon" href="data:image/png;base64,{TOUCHICON}">
<meta name="theme-color" content="#0B5D3B">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,400&display=swap" rel="stylesheet">
<style>{tokens}{style}</style>
<script>{d3}</script>
{shim}
</head>
<body>
<div id="dash-root">
{body}
{foot}
</div>
</body>
</html>"""
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'index.html'), 'w').write(html)
# data.json holds live numbers pushed from Excel: only create it, never overwrite it here.
if not os.path.exists(os.path.join(OUT, 'data.json')):
    json.dump(data, open(os.path.join(OUT, 'data.json'), 'w'), ensure_ascii=False, indent=1)
print('index.html', len(html), 'data.json', os.path.getsize(os.path.join(OUT, 'data.json')))
