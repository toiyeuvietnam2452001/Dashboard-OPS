// Reference only: shared helpers (TC) and a dual-axis combo chart (columns + % line) with read-out, collision-free
// labels, rows on narrow screens and scroll-in motion, from the OPS Readiness Dashboard (21/12/2026).
// Depends on d3 v7 and on dashboard helpers: H.el(tag, cls, text), H.num(n), L('EN', 'VI'), cuReduce (matchMedia
// prefers-reduced-motion), currentPage. Replace these when reusing.
// ---- Training charts: shared look and motion (redesign requested 21/12/2026: "thiết kế concept thật hiện đại, bắt mắt,
// dễ hiểu, có các hiệu ứng xịn xò, và không được che bất kể thông tin số liệu ở trong chính biểu đồ đó").
// Rules every chart on this tab follows:
// - no tooltip floats over the plot: pointing at or tapping a group updates a read-out placed outside the plot;
// - value labels are drawn last, with a halo in the panel colour, and are moved off any marker they would touch;
// - when columns get too narrow for their figures, the chart switches to rows (one bar per series, the figure after
//   the bar, never on it), so every number stays readable;
// - the entrance animation runs once, when the chart scrolls into view; reduced motion and print show the final state.
const TC = { seen: new Set(), pend: new Map(), io: null };
TC.anim = (key) => !cuReduce.matches && !TC.seen.has(key) && 'IntersectionObserver' in window;
TC.wait = (key, el, play) => {
  const old = TC.pend.get(key); if (old && TC.io) TC.io.unobserve(old.el);
  if (!TC.io) TC.io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    for (const [k, p] of TC.pend) if (p.el === e.target) { TC.io.unobserve(p.el); TC.pend.delete(k); TC.seen.add(k); p.play(); }
  }), { threshold: 0.2 });
  TC.pend.set(key, { el, play }); TC.io.observe(el);
};
TC.now = (key, play) => { const old = TC.pend.get(key); if (old && TC.io) TC.io.unobserve(old.el); TC.pend.delete(key); TC.seen.add(key); play(); };
// a column with rounded top corners only
TC.bar = (x, y, w, h, r) => {
  if (!(h > 0)) return `M${x},${y}h${w}v0h${-w}Z`;
  r = Math.min(r, w / 2, h);
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
};
TC.textW = (s, fs) => String(s).length * fs * 0.6 + 2;
TC.hitCirc = (bx, by, bw, bh, c) => { const nx = Math.max(bx, Math.min(c.cx, bx + bw)), ny = Math.max(by, Math.min(c.cy, by + bh)); return (nx - c.cx) ** 2 + (ny - c.cy) ** 2 < c.r * c.r; };
TC.hitBox = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
// true when a label box touches nothing in obs: { circles: [{cx, cy, r}], pts: [{x, y}] (sampled lines), ys: [y] (horizontal lines), boxes: [] }
TC.free = (box, obs) => !(obs.circles || []).some((c) => TC.hitCirc(box.x, box.y, box.w, box.h, c))
  && !(obs.pts || []).some((q) => q.x >= box.x - 2 && q.x <= box.x + box.w + 2 && q.y >= box.y - 2 && q.y <= box.y + box.h + 2)
  && !(obs.ys || []).some((y) => y >= box.y - 2 && y <= box.y + box.h + 2)
  && !(obs.boxes || []).some((b) => TC.hitBox(b, box));
TC.sample = (path, step = 2) => { const n = path.node(), L0 = n.getTotalLength(), out = []; for (let l = 0; l <= L0; l += step) { const q = n.getPointAtLength(l); out.push({ x: q.x, y: q.y }); } return out; };
TC.grad = (defs, id, cls) => {
  const g = defs.append('linearGradient').attr('id', id).attr('class', 'tcg ' + cls).attr('x1', 0).attr('x2', 0).attr('y1', 0).attr('y2', 1);
  g.append('stop').attr('offset', '0%').attr('class', 's0'); g.append('stop').attr('offset', '100%').attr('class', 's1');
};
TC.cw = (el) => { const cs = getComputedStyle(el); return Math.max(280, el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)); };
TC.count = (sel, fmt, from, delay, dur) => sel.transition().delay(delay).duration(dur).ease(d3.easeCubicOut)
  .tween('text', function () { const v = +this.dataset.v, i = d3.interpolateNumber(from == null ? 0 : from, v); return (t) => { this.textContent = fmt(i(t)); }; });
addEventListener('beforeprint', () => {
  if (!TC.pend.size) return;
  TC.pend.forEach((p, k) => TC.seen.add(k)); TC.pend.clear(); if (TC.io) TC.io.disconnect(); TC.io = null;
  drawTrainingMand(); drawCbtaAsmChart();
});

// Mandatory training progress by group (user request 20/12/2026): sheet "PROGRESS BY GROUPS" of
// 01_TRAINING PROGRESS AND RECORDS - ALL.xlsm (window.TRN_MAND). Two charts, as in the file's own charts:
// ALL CREW and PQPOC (the file titles it "PQPOC OFFSHORE STAFF"). Columns on the left axis: Planned, Earned, Balance;
// % COMP on the right axis, with the figure written above each group. Group order as the user listed it, with WHP TEAM
// before CATERING (user request 21/12/2026, so the groups with figures run on without a gap).
const TM_ORDER = ['MANAGEMENT', 'CPP P&P', 'CPP M&R', 'CPP E&I', 'CPP DECK CREW', 'WHP TEAM', 'CATERING', 'OTHER'];
const TM_S = [['planned', 'p', 'Planned', L('total mandatory courses', 'tổng số khóa bắt buộc')], ['earned', 'e', 'Earned', L('completed', 'đã hoàn thành')], ['balance', 'b', 'Balance', L('not yet completed', 'chưa hoàn thành')]];
const TM_M = { l: 56, r: 56, t: 54, b: 58 };
const tmPct = d3.format('.1%');
let tmW = 0;
function drawTrainingMand() {
  const sec = document.getElementById('tm-sec'), T = window.TRN_MAND;
  sec.hidden = !T;
  if (!T) return;
  tmW = document.getElementById('tm-all').clientWidth;
  [['all_crew', 'tm-all'], ['pqpoc', 'tm-pq']].forEach(([k, id]) => tmChart(document.getElementById(id), T[k], 'tm-' + k));
}
addEventListener('resize', () => { const b = document.getElementById('tm-all'); if (currentPage !== 'training' || !b || !window.TRN_MAND) return; const w = b.clientWidth; if (w && Math.abs(w - tmW) > 30) drawTrainingMand(); });
function tmGeo(W, rows) {
  const x = d3.scaleBand().domain(rows.map((r) => r.group)).range([TM_M.l, W - TM_M.r]).paddingInner(0.2).paddingOuter(0.06);
  const xi = d3.scaleBand().domain(TM_S.map((s) => s[0])).range([0, x.bandwidth()]).padding(0.12);
  return { x, xi };
}
function tmChart(box, B, key) {
  const t = B.total, card = box.closest('.ops-card');
  card.querySelector('.ops-banner-n').textContent = L(`${H.num(t.earned)} / ${H.num(t.planned)} courses · ${tmPct(t.pct)}`, `${H.num(t.earned)} / ${H.num(t.planned)} khóa · ${tmPct(t.pct)}`);
  const rows = TM_ORDER.map((g) => B.rows.find((r) => r.group === g) || { group: g, missing: true });
  rows.push(...B.rows.filter((r) => !TM_ORDER.includes(r.group)));
  const num = (k, v) => (k === 'pct' ? tmPct(v) : H.num(Math.round(v)));
  // read-out: the four figures of the Total row, or of the group pointed at (no tooltip over the plot)
  const cap = H.el('div', 'tm-cap'), sum = H.el('div', 'tm-sum'), tiles = {};
  [['planned', 'p', 'Planned'], ['earned', 'e', 'Earned'], ['balance', 'b', 'Balance'], ['pct', 'c', '% COMP']].forEach(([k, c, a]) => {
    const e = H.el('div', 'it ' + c), b = H.el('b'); e.append(H.el('i'), H.el('span', 'k', a), b); tiles[k] = b; sum.append(e);
  });
  let pin = null;
  const read = (r, dur) => {
    const src = r || t;
    cap.classList.toggle('sel', !!r); sum.classList.toggle('sel', !!r);
    cap.replaceChildren(H.el('span', 'g', r ? r.group : L('All groups', 'Tất cả nhóm')), H.el('span', 'h', r
      ? (r.missing ? L(`Not in the ${B.title} table of the file`, `Không có trong bảng ${B.title} của file`) : pin === r ? L('Pinned · select again to release', 'Đã ghim · bấm lại để bỏ ghim') : L('Selected group', 'Nhóm đang chọn'))
      : L(`Total row of the ${B.title} table · point at or tap a group to see its figures`, `Dòng Total của bảng ${B.title} · trỏ hoặc bấm vào một nhóm để xem số của nhóm`)));
    Object.entries(tiles).forEach(([k, b]) => {
      const v = r && r.missing ? null : src[k];
      d3.select(b).interrupt();
      if (typeof v !== 'number') { b.textContent = v == null ? '—' : String(v); delete b.dataset.v; return; }
      const from = b.dataset.cur != null ? +b.dataset.cur : v; b.dataset.v = v;
      if (!dur || cuReduce.matches || from === v) { b.textContent = num(k, v); b.dataset.cur = v; return; }
      d3.select(b).transition().duration(dur).ease(d3.easeCubicOut).tween('text', () => { const i = d3.interpolateNumber(from, v); return (x) => { b.textContent = num(k, i(x)); b.dataset.cur = i(x); }; });
    });
  };
  const ctx = { rows, B, key, box, read, mark: () => {} };
  ctx.hover = (r) => { if (pin) return; read(r, 280); ctx.mark(r); };
  ctx.leave = () => { if (pin) return; read(null, 280); ctx.mark(null); };
  ctx.tap = (r) => { pin = pin === r ? null : r; read(pin, 280); ctx.mark(pin); };
  ctx.zeroTiles = () => Object.entries(tiles).forEach(([k, b]) => { if (b.dataset.v != null) { b.textContent = num(k, 0); b.dataset.cur = 0; } });
  ctx.countTiles = (delay, dur) => Object.entries(tiles).forEach(([k, b]) => { if (b.dataset.v == null) return; const v = +b.dataset.v; d3.select(b).interrupt().transition().delay(delay).duration(dur).ease(d3.easeCubicOut).tween('text', () => { const i = d3.interpolateNumber(0, v); return (x) => { b.textContent = num(k, i(x)); b.dataset.cur = i(x); }; }); });
  // legend: point at an item to bring its series forward, select it to keep it forward
  const leg = H.el('div', 'tm-leg'); let lf = null;
  const focus = (f) => { if (f) box.dataset.focus = f; else delete box.dataset.focus; leg.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === lf))); };
  [...TM_S.map(([, c, a, d]) => [c, `${a} · ${d}`]), ['c', L('% COMP · competency (right axis)', '% COMP · tỷ lệ hoàn thành (trục phải)')]].forEach(([c, lab]) => {
    const b = H.el('button', 'l ' + c); b.type = 'button'; b.dataset.f = c; b.setAttribute('aria-pressed', 'false'); b.append(H.el('i'), lab);
    b.addEventListener('pointerenter', () => focus(c)); b.addEventListener('pointerleave', () => focus(lf));
    b.addEventListener('click', () => { lf = lf === c ? null : c; focus(lf); });
    leg.append(b);
  });
  const wrap = H.el('div', 'tm-plot');
  box.replaceChildren(cap, sum, leg, wrap);
  delete box.dataset.focus;
  const miss = rows.filter((r) => r.missing);
  if (miss.length) box.append(H.el('p', 'ops-note', L(`${miss.map((r) => r.group).join(' and ')}: not in the ${B.title} table of the file, so no figures are shown.`, `${miss.map((r) => r.group).join(' và ')}: không có trong bảng ${B.title} của file, nên không có số liệu.`)));
  read(null, 0);
  const W = TC.cw(wrap), { xi } = tmGeo(W, rows);
  const lw = d3.max(rows, (r) => (r.missing ? 0 : TC.textW(H.num(r.planned), 11))) || 0;
  (xi.bandwidth() >= 16 && lw <= xi.step() - 1 ? tmVert : tmRows)(wrap, ctx, W);
}
function tmVert(wrap, ctx, W) {
  const { rows, key } = ctx, Hh = 420, m = TM_M, { x, xi } = tmGeo(W, rows);
  const yL = d3.scaleLinear().domain([0, (d3.max(rows, (r) => r.planned || 0) || 1) * 1.1]).nice(5).range([Hh - m.b, m.t]);
  const yR = d3.scaleLinear().domain([0, 1]).range([Hh - m.b, m.t]);
  const y0 = yL(0), bw = xi.bandwidth(), rr = Math.min(6, bw / 3), gx = (r) => x(r.group) + x.bandwidth() / 2;
  const svg = d3.select(wrap).append('svg').attr('class', 'tcx').attr('viewBox', `0 0 ${W} ${Hh}`).attr('width', W).attr('height', Hh).attr('role', 'group')
    .attr('aria-label', ctx.box.closest('.ops-card').querySelector('.ops-banner-t').textContent);
  const defs = svg.append('defs');
  ['p', 'e', 'b'].forEach((c) => TC.grad(defs, `${key}-g${c}`, c));
  defs.append('pattern').attr('id', key + '-h').attr('width', 8).attr('height', 8).attr('patternUnits', 'userSpaceOnUse').attr('patternTransform', 'rotate(45)')
    .append('line').attr('class', 'tm-hl').attr('x1', 0).attr('y1', 0).attr('x2', 0).attr('y2', 8);
  const g = svg.append('g');
  g.append('g').attr('class', 'tm-grid').selectAll('line').data(yL.ticks(5)).join('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', yL).attr('y2', yL);
  g.append('g').attr('class', 'tm-ax l').selectAll('text').data(yL.ticks(5)).join('text').attr('x', m.l - 10).attr('y', (d) => yL(d) + 4).attr('text-anchor', 'end').text((d) => H.num(d));
  g.append('g').attr('class', 'tm-ax r').selectAll('text').data([0, 0.25, 0.5, 0.75, 1]).join('text').attr('x', W - m.r + 10).attr('y', (d) => yR(d) + 4).text(d3.format('.0%'));
  g.append('text').attr('class', 'tm-at').attr('transform', `translate(14,${(m.t + Hh - m.b) / 2}) rotate(-90)`).attr('text-anchor', 'middle').text(L('Mandatory courses', 'Số khóa bắt buộc'));
  g.append('text').attr('class', 'tm-at r').attr('transform', `translate(${W - 12},${(m.t + Hh - m.b) / 2}) rotate(90)`).attr('text-anchor', 'middle').text(L('% competency', '% hoàn thành'));
  // one group per area: highlight capsule, hatched slot when the file has no row, columns
  const padX = x.step() * x.paddingInner() / 2;
  const gr = g.append('g').selectAll('g').data(rows).join('g').attr('class', (r) => 'tm-g' + (r.missing ? ' miss' : '')).attr('transform', (r) => `translate(${x(r.group)},0)`)
    .attr('tabindex', 0).attr('role', 'button')
    .attr('aria-label', (r) => (r.missing ? `${r.group}: ${L('no data in this table', 'không có số liệu trong bảng này')}` : `${r.group}: Planned ${H.num(r.planned)}, Earned ${H.num(r.earned)}, Balance ${H.num(r.balance)}, % COMP ${typeof r.pct === 'number' ? tmPct(r.pct) : r.pct}`));
  gr.append('rect').attr('class', 'cap').attr('x', -padX + 2).attr('y', m.t - 42).attr('width', x.step() - 4).attr('height', Hh - m.t + 42 - 4).attr('rx', 14);
  const ms = gr.filter((r) => r.missing);
  ms.append('rect').attr('class', 'na').attr('x', 0).attr('y', m.t).attr('width', x.bandwidth()).attr('height', y0 - m.t).attr('rx', 10).attr('fill', `url(#${key}-h)`);
  if (x.bandwidth() >= 54) ms.append('text').attr('class', 'na-t tc-lab').attr('x', x.bandwidth() / 2).attr('y', (m.t + y0) / 2).attr('text-anchor', 'middle').text(L('No data', 'Không có số liệu'));
  const bd = (r) => TM_S.map(([k, c], si) => { const v = r[k] || 0, top = yL(v); return { r, k, c, si, gi: rows.indexOf(r), v, x: xi(k), w: bw, top, h: y0 - top }; });
  const bars = gr.filter((r) => !r.missing).selectAll('path.bar').data(bd).join('path')
    .attr('class', (d) => 'bar ' + d.c).attr('fill', (d) => `url(#${key}-g${d.c})`).attr('d', (d) => TC.bar(d.x, d.top, d.w, d.h, rr));
  g.append('line').attr('class', 'tm-base').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y0).attr('y2', y0);
  // % COMP: line and dots on the right axis (broken where the file has no row)
  const okP = (r) => !r.missing && typeof r.pct === 'number', pts = rows.filter(okP);
  const line = g.append('path').attr('class', 'tm-line').attr('d', d3.line().defined(okP).x(gx).y((r) => yR(r.pct)).curve(d3.curveMonotoneX)(rows));
  const dots = g.append('g').selectAll('circle').data(pts).join('circle').attr('class', 'tm-dot').attr('cx', gx).attr('cy', (r) => yR(r.pct)).attr('r', 5);
  // % figure above each group
  const pw = Math.min(60, x.step() - 6);
  const pills = g.append('g').selectAll('g').data(rows).join('g').attr('class', (r) => 'tm-pc' + (r.missing ? ' na' : '')).attr('transform', (r) => `translate(${gx(r)},${m.t - 26})`);
  const pin = pills.append('g').attr('class', 'in');
  pin.append('rect').attr('x', -pw / 2).attr('y', -12).attr('width', pw).attr('height', 24).attr('rx', 12);
  const pt = pin.append('text').attr('y', 4.5).attr('text-anchor', 'middle').text((r) => (r.missing ? '—' : typeof r.pct === 'number' ? tmPct(r.pct) : String(r.pct)))
    .each(function (r) { if (okP(r)) this.dataset.v = r.pct; });
  // group names
  g.append('g').attr('class', 'tm-xl').selectAll('text').data(rows).join('text').attr('x', gx).attr('y', Hh - m.b + 20).attr('text-anchor', 'middle')
    .each(function (r) { const w = r.group.split(' '), a = w.length > 1 && /^(CPP|WHP)$/.test(w[0]) ? [w[0], w.slice(1).join(' ')] : [r.group]; d3.select(this).selectAll('tspan').data(a).join('tspan').attr('x', gx(r)).attr('dy', (d, i) => (i ? 14 : 0)).text((d) => d); });
  // value labels, last: above the column, or inside it, whichever touches no marker and no other label
  const FS = 11, labs = g.append('g').attr('class', 'tm-labs');
  const lgs = labs.selectAll('g').data(rows).join('g').attr('class', 'tm-lg').attr('transform', (r) => `translate(${x(r.group)},0)`);
  const linePts = TC.sample(line);
  lgs.each(function (r) {
    if (r.missing) return;
    const ox = x(r.group), dot = okP(r) ? { cx: x.bandwidth() / 2, cy: yR(r.pct), r: 9 } : null, placed = [];
    const obs = { circles: dot ? [dot] : [], pts: linePts.filter((q) => q.x >= ox - 4 && q.x <= ox + x.bandwidth() + 4).map((q) => ({ x: q.x - ox, y: q.y })), boxes: placed };
    bd(r).forEach((d) => {
      const s = H.num(d.v), lw = TC.textW(s, FS), cx = d.x + d.w / 2, fitsIn = lw <= d.w + 1;
      const cand = [{ y: d.top - 6 }];
      if (fitsIn && d.h >= 26) cand.push({ y: d.top + 16 });
      if (fitsIn && d.h >= 46) cand.push({ y: d.top + 34 });
      if (fitsIn && d.h >= 66) cand.push({ y: d.top + 52 });
      if (dot) cand.push({ y: dot.cy - dot.r - 4 }, { y: dot.cy + dot.r + 13 }, { y: dot.cy - dot.r - 18 });
      const valid = (c) => {
        const box = { x: cx - lw / 2, y: c.y - 10, w: lw, h: 13 };
        const above = c.y <= d.top - 2, inside = box.y >= d.top + 2 && fitsIn && c.y <= y0 - 3;
        if (!(above || inside) || box.y < m.t - 12 || c.y > y0 - 2) return null;
        if (!TC.free(box, obs)) return null;
        return { box, inside };
      };
      let pick = null;
      for (const c of cand) { const v = valid(c); if (v) { pick = { ...c, ...v }; break; } }
      if (!pick) pick = { y: d.top - 6, inside: false, box: { x: cx - lw / 2, y: d.top - 16, w: lw, h: 13 } };
      placed.push(pick.box);
      d3.select(this).append('text').datum(d).attr('class', 'bv ' + d.c + (pick.inside ? ' in' : ' tc-lab')).attr('x', cx).attr('y', pick.y).attr('text-anchor', 'middle').text(s)
        .each(function () { this.dataset.v = d.v; });
    });
  });
  // interaction: the read-out above the chart shows the group; the others fade back
  ctx.mark = (r) => {
    gr.classed('on', (d) => d === r).classed('dim', (d) => !!r && d !== r);
    lgs.classed('dim', (d) => !!r && d !== r); pills.classed('on', (d) => d === r).classed('dim', (d) => !!r && d !== r);
    dots.classed('on', (d) => d === r);
  };
  gr.on('pointerenter', (ev, r) => { if (ev.pointerType === 'mouse') ctx.hover(r); }).on('click', (ev, r) => ctx.tap(r)).on('focus', (ev, r) => ctx.hover(r)).on('blur', () => ctx.leave())
    .on('keydown', (ev, r) => {
      if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); ctx.tap(r); }
      else if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { const n = gr.nodes()[rows.indexOf(r) + (ev.key === 'ArrowRight' ? 1 : -1)]; if (n) { ev.preventDefault(); n.focus(); } }
    });
  svg.on('pointerleave', () => ctx.leave());
  if (!TC.anim(key)) return;
  // entrance: columns rise group by group with their figures counting up, then the % line draws and the dots pop
  const bvs = labs.selectAll('text.bv');
  bars.attr('d', (d) => TC.bar(d.x, y0, d.w, 0, rr)); bvs.style('opacity', 0).text('0');
  const len = line.node().getTotalLength() || 1; line.attr('stroke-dasharray', `${len} ${len}`).attr('stroke-dashoffset', len);
  dots.attr('r', 0); pin.style('opacity', 0).attr('transform', 'scale(.4)'); pt.filter(function () { return this.dataset.v != null; }).text(tmPct(0));
  ctx.zeroTiles();
  TC.wait(key, ctx.box, () => {
    bars.transition().delay((d) => d.gi * 80 + d.si * 90).duration(1000).ease(d3.easeCubicOut).attrTween('d', (d) => (k) => TC.bar(d.x, y0 - d.h * k, d.w, d.h * k, rr));
    TC.count(bvs, (v) => H.num(Math.round(v)), 0, 0, 1).delay((d) => d.gi * 80 + d.si * 90 + 150).duration(900).style('opacity', 1);
    pin.transition().delay((r, i) => 500 + i * 80).duration(600).ease(d3.easeBackOut.overshoot(1.7)).style('opacity', 1).attr('transform', 'scale(1)');
    TC.count(pt.filter(function () { return this.dataset.v != null; }), tmPct, 0, 0, 1).delay((r) => 550 + rows.indexOf(r) * 80).duration(900);
    line.transition().delay(800).duration(1300).ease(d3.easeCubicInOut).attr('stroke-dashoffset', 0).on('end', () => line.attr('stroke-dasharray', null).attr('stroke-dashoffset', null));
    dots.transition().delay((r) => 900 + rows.indexOf(r) * 120).duration(500).ease(d3.easeBackOut.overshoot(2.2)).attr('r', 5);
    ctx.countTiles(100, 1200);
  });
}
// Narrow screens: one row per group (Planned, Earned, Balance as bars with the figure after each bar, % COMP as a gauge)
function tmRows(wrap, ctx) {
  const { rows, key, B } = ctx, max = d3.max(rows, (r) => r.planned || 0) || 1;
  wrap.classList.add('rows');
  const list = H.el('div', 'tm-rows');
  const els = rows.map((r, i) => {
    const e = H.el('button', 'tm-row' + (r.missing ? ' miss' : '')); e.type = 'button'; e.style.setProperty('--i', i); e.setAttribute('aria-pressed', 'false');
    const hd = H.el('span', 'hd'), pc = H.el('span', 'pc tc-n', r.missing ? '—' : typeof r.pct === 'number' ? tmPct(r.pct) : String(r.pct));
    if (!r.missing && typeof r.pct === 'number') { pc.dataset.v = r.pct; pc.dataset.f = 'p'; }
    hd.append(H.el('b', null, r.group), pc); e.append(hd);
    if (r.missing) e.append(H.el('span', 'na', L(`No data: not in the ${B.title} table of the file`, `Không có số liệu: không có trong bảng ${B.title} của file`)));
    else {
      const ga = H.el('span', 'gauge'), gi = H.el('i'); gi.style.width = Math.max(0, Math.min(1, +r.pct || 0)) * 100 + '%'; ga.append(gi); e.append(ga);
      TM_S.forEach(([k, c, a]) => {
        const ln = H.el('span', 'ln ' + c), tr = H.el('span', 'tr'), bi = H.el('i'), v = H.el('b', 'v tc-n', H.num(r[k] || 0));
        bi.style.width = (r[k] || 0) / max * 100 + '%'; tr.append(bi); v.dataset.v = r[k] || 0; ln.append(H.el('span', 'k', a), tr, v); e.append(ln);
      });
    }
    e.addEventListener('pointerenter', (ev) => { if (ev.pointerType === 'mouse') ctx.hover(r); });
    e.addEventListener('pointerleave', (ev) => { if (ev.pointerType === 'mouse') ctx.leave(); });
    e.addEventListener('click', () => ctx.tap(r));
    list.append(e); return e;
  });
  wrap.append(list);
  ctx.mark = (r) => els.forEach((e, i) => { e.classList.toggle('on', rows[i] === r); e.classList.toggle('dim', !!r && rows[i] !== r); e.setAttribute('aria-pressed', String(rows[i] === r)); });
  if (!TC.anim(key)) return;
  const ns = [...list.querySelectorAll('.tc-n')].filter((n) => n.dataset.v != null);
  list.classList.add('wait'); ns.forEach((n) => { n.textContent = n.dataset.f === 'p' ? tmPct(0) : '0'; }); ctx.zeroTiles();
  TC.wait(key, ctx.box, () => {
    void list.offsetWidth; list.classList.remove('wait'); list.classList.add('go');
    ns.forEach((n) => TC.count(d3.select(n), n.dataset.f === 'p' ? tmPct : (v) => H.num(Math.round(v)), 0, +n.closest('.tm-row').style.getPropertyValue('--i') * 70 + 250, 900));
    ctx.countTiles(100, 1100);
  });
}

