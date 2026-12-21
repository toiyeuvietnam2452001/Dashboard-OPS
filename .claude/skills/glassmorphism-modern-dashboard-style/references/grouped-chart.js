// Reference only: grouped column chart with reference lines labelled in the margin, scale switch, read-out strip and
// rows on narrow screens (OPS Readiness Dashboard, 21/12/2026). Uses the TC helpers of combo-chart.js; cbSrc, CB_PL,
// cbP2 = d3.format('.2%') are dashboard data helpers.
// Assessment comparison chart (user request 21/12/2026: "vẽ đồ thị theo các nhóm để có thể so sánh mức độ assessment";
// redesigned the same day with the other Training charts, see TC above).
// One group per team (CPP P&P … WHP M&R, as in the weekly report), two columns: Theory and OJT progress
// (assessed ÷ assess points, as written in the report). Dashed lines: the overall Theory and OJT figures of the report,
// labelled in the right margin. Scale: fitted to the largest value (default) or 0–100%.
let caScale = 'fit', caW = 0;
function drawCbtaAsmChart(replay) {
  const box = document.getElementById('cb-achart'), S = cbSrc();
  if (!box) return;
  if (!S || !S.report || !S.report.theory) { box.replaceChildren(); box.hidden = true; return; }
  const R = S.report, rows = [];
  CB_PL.forEach((p) => (R.theory[p] || []).forEach((t) => {
    const o = ((R.ojt && R.ojt[p]) || []).find((x) => x.team === t.team) || {};
    rows.push({ key: `${p} ${t.team}`, p, team: t.team, th: t, oj: o });
  }));
  if (!rows.length) { box.replaceChildren(); box.hidden = true; return; }
  box.hidden = false;
  const full = !!R.theory.totals, key = 'ca';
  const v = (x) => (x && typeof x.progress === 'number' ? x.progress : null);
  const head = H.el('div', 'ca-head'), ttl = H.el('div', 'ca-t');
  ttl.append(H.el('h3', null, L('Assessment progress by team', 'Tiến độ đánh giá theo team')),
    H.el('p', null, L('Theory and OJT progress of each team (assessed ÷ assess points), side by side for comparison.', 'Tiến độ đánh giá lý thuyết và OJT của từng team (số đã đánh giá ÷ số điểm đánh giá), đặt cạnh nhau để so sánh.')));
  const sw = H.el('div', 'ca-sw'); sw.setAttribute('role', 'group'); sw.setAttribute('aria-label', L('Scale', 'Thang đo'));
  [['fit', L('Fitted scale', 'Thang vừa số liệu')], ['full', L('0–100% scale', 'Thang 0–100%')]].forEach(([k, lab]) => {
    const b = H.el('button', k === caScale ? 'on' : '', lab); b.type = 'button'; b.setAttribute('aria-pressed', String(k === caScale));
    b.addEventListener('click', () => { if (caScale === k) return; caScale = k; drawCbtaAsmChart(true); });
    sw.append(b);
  });
  head.append(ttl, sw);
  // read-out strip (outside the plot): all teams by default, the team pointed at or tapped otherwise
  const rd = H.el('div', 'ca-read');
  const chip = (cls, k, val, sub) => { const e = H.el('span', 'c ' + cls); e.append(H.el('i'), H.el('span', 'k', k), H.el('b', null, val)); if (sub) e.append(H.el('small', null, sub)); return e; };
  let pin = null;
  const read = (r) => {
    rd.classList.toggle('sel', !!r);
    if (!r) {
      const tt = full ? R.theory.totals : null, ot = full ? R.ojt.totals : null;
      rd.replaceChildren(H.el('span', 'g', L('All teams', 'Tất cả team')));
      if (full) rd.append(chip('th', L('Theory', 'Lý thuyết'), cbP2(R.theory.overall), `${H.num(tt.CPP.assessed + tt.WHP.assessed)} / ${H.num(tt.all_points)}`), chip('oj', 'OJT', cbP2(R.ojt.overall), `${H.num(ot.CPP.assessed + ot.WHP.assessed)} / ${H.num(ot.all_points)}`));
      rd.append(H.el('span', 'h', L('Point at or tap a team to see its figures', 'Trỏ hoặc bấm vào một team để xem số của team')));
      return;
    }
    rd.replaceChildren(H.el('span', 'g', r.key),
      chip('th', L('Theory', 'Lý thuyết'), v(r.th) == null ? '—' : cbP2(v(r.th)), r.th.points != null ? `${H.num(r.th.assessed)} / ${H.num(r.th.points)}` : ''),
      chip('oj', 'OJT', v(r.oj) == null ? '—' : cbP2(v(r.oj)), r.oj.points != null ? `${H.num(r.oj.assessed)} / ${H.num(r.oj.points)}` : ''));
    const meta = [r.th.manpower ? L('Manpower ', 'Nhân lực ') + r.th.manpower : '', r.th.modules != null ? L(`${r.th.modules} modules`, `${r.th.modules} module`) : '', pin === r ? L('Pinned · select again to release', 'Đã ghim · bấm lại để bỏ ghim') : ''].filter(Boolean).join(' · ');
    if (meta) rd.append(H.el('span', 'h', meta));
  };
  const ctx = { mark: () => {} };
  ctx.hover = (r) => { if (pin) return; read(r); ctx.mark(r); };
  ctx.leave = () => { if (pin) return; read(null); ctx.mark(null); };
  ctx.tap = (r) => { pin = pin === r ? null : r; read(pin); ctx.mark(pin); };
  const leg = H.el('div', 'tm-leg ca-leg'); let lf = null;
  const focus = (f) => { if (f) box.dataset.focus = f; else delete box.dataset.focus; leg.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === lf))); };
  const li = (f, cls, lab) => { const b = H.el('button', 'l ' + cls); b.type = 'button'; b.dataset.f = f; b.setAttribute('aria-pressed', 'false'); b.append(H.el('i'), lab); b.addEventListener('pointerenter', () => focus(f)); b.addEventListener('pointerleave', () => focus(lf)); b.addEventListener('click', () => { lf = lf === f ? null : f; focus(lf); }); leg.append(b); };
  li('th', 'th', L('Theory assessment', 'Đánh giá lý thuyết')); li('oj', 'oj', L('OJT assessment', 'Đánh giá OJT'));
  if (full) { li('th', 'thl', L(`Overall theory ${cbP2(R.theory.overall)}`, `Lý thuyết chung ${cbP2(R.theory.overall)}`)); li('oj', 'ojl', L(`Overall OJT ${cbP2(R.ojt.overall)}`, `OJT chung ${cbP2(R.ojt.overall)}`)); }
  const wrap = H.el('div', 'tm-plot');
  box.replaceChildren(head, rd, leg, wrap); delete box.dataset.focus;
  read(null);
  const W = TC.cw(wrap); caW = box.clientWidth;
  const vmax = d3.max(rows, (r) => Math.max(v(r.th) || 0, v(r.oj) || 0)) || 0;
  const top = caScale === 'full' ? 1 : Math.max(0.01, vmax * 1.2);
  const ov = full ? [['th', R.theory.overall, L('Overall theory', 'Lý thuyết chung')], ['oj', R.ojt.overall, L('Overall OJT', 'OJT chung')]] : [];
  const plats = CB_PL.filter((p) => rows.some((r) => r.p === p));
  const m = { l: 52, r: full ? 118 : 18, t: 34, b: 74 }, gapW = 24;
  const step = (W - m.l - m.r - gapW * (plats.length - 1)) / rows.length, cw = (step * 0.74 - 6) / 2;
  const lw = d3.max(rows, (r) => Math.max(TC.textW(v(r.th) == null ? '—' : cbP2(v(r.th)), 11), TC.textW(v(r.oj) == null ? '—' : cbP2(v(r.oj)), 11)));
  const play = (fn) => { if (replay && !cuReduce.matches) TC.now(key, fn); else if (TC.anim(key)) TC.wait(key, box, fn); };
  if (cw >= 22 && lw <= cw + 4) caVert(); else caRows();

  function caVert() {
    const Hh = 380, xPos = (i) => m.l + i * step + plats.indexOf(rows[i].p) * gapW, off = step * 0.13;
    const y = d3.scaleLinear().domain([0, top]).nice(5).range([Hh - m.b, m.t]), y0 = y(0), rr = Math.min(6, cw / 3);
    const fmtA = d3.format(y.domain()[1] <= 0.05 ? '.1%' : '.0%');
    const svg = d3.select(wrap).append('svg').attr('class', 'tcx').attr('viewBox', `0 0 ${W} ${Hh}`).attr('width', W).attr('height', Hh).attr('role', 'group').attr('aria-label', L('Assessment progress by team', 'Tiến độ đánh giá theo team'));
    const defs = svg.append('defs'); TC.grad(defs, 'ca-gth', 'th'); TC.grad(defs, 'ca-goj', 'oj');
    const g = svg.append('g');
    plats.forEach((p) => {
      const idx = rows.map((r, i) => (r.p === p ? i : -1)).filter((i) => i >= 0), x0 = xPos(idx[0]), x1 = xPos(idx[idx.length - 1]) + step;
      g.append('rect').attr('class', 'ca-pb').attr('x', x0 + 2).attr('y', m.t - 18).attr('width', x1 - x0 - 4).attr('height', Hh - m.t + 18 - 30).attr('rx', 16);
      const T = full && R.theory.totals[p], O = full && R.ojt.totals[p];
      const lab = g.append('text').attr('class', 'ca-pl').attr('x', (x0 + x1) / 2).attr('y', Hh - 10).attr('text-anchor', 'middle');
      lab.append('tspan').attr('class', 'n').text(p);
      if (T) lab.append('tspan').text(L(`  ·  Theory ${cbP2(T.progress)}  ·  OJT ${cbP2(O.progress)}`, `  ·  Lý thuyết ${cbP2(T.progress)}  ·  OJT ${cbP2(O.progress)}`));
    });
    g.append('g').attr('class', 'tm-grid').selectAll('line').data(y.ticks(5)).join('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y).attr('y2', y);
    g.append('g').attr('class', 'tm-ax l').selectAll('text').data(y.ticks(5)).join('text').attr('x', m.l - 10).attr('y', (d) => y(d) + 4).attr('text-anchor', 'end').text(fmtA);
    const gr = g.append('g').selectAll('g').data(rows).join('g').attr('class', 'ca-g').attr('transform', (r, i) => `translate(${xPos(i)},0)`).attr('tabindex', 0).attr('role', 'button')
      .attr('aria-label', (r) => `${r.key}: ${L('theory', 'lý thuyết')} ${v(r.th) == null ? '—' : cbP2(v(r.th))}, OJT ${v(r.oj) == null ? '—' : cbP2(v(r.oj))}`);
    gr.append('rect').attr('class', 'cap').attr('x', 3).attr('y', m.t - 12).attr('width', step - 6).attr('height', Hh - m.b - m.t + 12 + 38).attr('rx', 12);
    const bd = (r) => [['th', r.th, 0], ['oj', r.oj, 1]].map(([c, x, si]) => { const val = v(x) || 0, t = y(val); return { r, c, si, gi: rows.indexOf(r), val, nil: v(x) == null, x: off + si * (cw + 6), w: cw, top: t, h: y0 - t }; });
    const bars = gr.selectAll('path.bar').data(bd).join('path').attr('class', (d) => 'bar ' + d.c).attr('fill', (d) => `url(#ca-g${d.c})`).attr('d', (d) => TC.bar(d.x, d.top, d.w, d.h, rr));
    gr.selectAll('rect.stub').data((r) => bd(r).filter((d) => d.h < 3)).join('rect').attr('class', (d) => 'stub ' + d.c).attr('x', (d) => d.x).attr('y', y0 - 3).attr('width', (d) => d.w).attr('height', 3).attr('rx', 1.5);
    g.append('line').attr('class', 'tm-base').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y0).attr('y2', y0);
    // overall lines, labelled in the right margin (labels pushed apart when the two lines are close)
    const refs = ov.map(([c, val, lab]) => ({ c, val, lab, y: y(val), ly: y(val) }));
    if (refs.length === 2) { const [a, b] = refs[0].ly <= refs[1].ly ? refs : [refs[1], refs[0]], gap = 36; if (b.ly - a.ly < gap) { const mid = (a.ly + b.ly) / 2; a.ly = mid - gap / 2; b.ly = mid + gap / 2; } refs.forEach((r) => { r.ly = Math.max(m.t + 2, Math.min(y0 - 2, r.ly)); }); }
    const rl = g.append('g').selectAll('g').data(refs).join('g').attr('class', (r) => 'ca-ref ' + r.c);
    rl.append('line').attr('class', 'ln').attr('x1', m.l).attr('x2', W - m.r).attr('y1', (r) => r.y).attr('y2', (r) => r.y);
    rl.append('path').attr('class', 'lead').attr('d', (r) => `M${W - m.r},${r.y}C${W - m.r + 8},${r.y} ${W - m.r + 6},${r.ly} ${W - m.r + 14},${r.ly}`);
    const rp = rl.append('g').attr('class', 'pill').attr('transform', (r) => `translate(${W - m.r + 14},${r.ly - 16})`);
    rp.append('rect').attr('width', m.r - 18).attr('height', 32).attr('rx', 10);
    rp.append('text').attr('class', 'k').attr('x', 10).attr('y', 13).text((r) => r.lab);
    rp.append('text').attr('class', 'v').attr('x', 10).attr('y', 26).text((r) => cbP2(r.val));
    // team names
    gr.append('text').attr('class', 'ca-tl').attr('x', step / 2).attr('y', y0 + 19).attr('text-anchor', 'middle').text((r) => r.team);
    gr.append('text').attr('class', 'ca-ts').attr('x', step / 2).attr('y', y0 + 33).attr('text-anchor', 'middle').text((r) => r.th.manpower || '');
    // value labels last, with a halo, so the dashed lines never hide a figure
    const labs = gr.append('g').attr('class', 'ca-lg');
    const obs = { ys: refs.map((r) => r.y) };
    const ly = (d) => {
      const s = d.nil ? '—' : cbP2(d.val), lw = TC.textW(s, 11), cx = d.x + d.w / 2, top = Math.min(d.top, y0 - 3), fitsIn = lw <= d.w + 1;
      const cand = [top - 7];
      if (fitsIn && d.h >= 26) cand.push(d.top + 16, d.top + 32, d.top + 48);
      cand.push(...obs.ys.map((y) => y - 6).filter((yy) => yy <= top - 6 && yy >= top - 22));
      for (let k = 1; k <= 8; k++) cand.push(top - 7 - k * 5);
      for (const yy of cand) { const box = { x: cx - lw / 2, y: yy - 10, w: lw, h: 13 }; const inside = yy - 10 >= d.top + 2; if (box.y < m.t - 14 || yy > y0 - 3) continue; if (inside && d.h < 26) continue; if (TC.free(box, obs)) { d.inLab = inside; return yy; } }
      return top - 7;
    };
    const bvs = labs.selectAll('text').data(bd).join('text').attr('y', ly).attr('class', (d) => 'bv ' + d.c + (d.inLab ? ' in' : ' tc-lab')).attr('x', (d) => d.x + d.w / 2).attr('text-anchor', 'middle')
      .text((d) => (d.nil ? '—' : cbP2(d.val))).each(function (d) { if (!d.nil) this.dataset.v = d.val; });
    ctx.mark = (r) => { gr.classed('on', (d) => d === r).classed('dim', (d) => !!r && d !== r); };
    gr.on('pointerenter', (ev, r) => { if (ev.pointerType === 'mouse') ctx.hover(r); }).on('click', (ev, r) => ctx.tap(r)).on('focus', (ev, r) => ctx.hover(r)).on('blur', () => ctx.leave())
      .on('keydown', (ev, r) => {
        if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); ctx.tap(r); }
        else if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { const n = gr.nodes()[rows.indexOf(r) + (ev.key === 'ArrowRight' ? 1 : -1)]; if (n) { ev.preventDefault(); n.focus(); } }
      });
    svg.on('pointerleave', () => ctx.leave());
    if (!(replay && !cuReduce.matches) && !TC.anim(key)) return;
    const q = replay ? 0.55 : 1, nb = bvs.filter(function () { return this.dataset.v != null; });
    bars.attr('d', (d) => TC.bar(d.x, y0, d.w, 0, rr)); nb.style('opacity', 0).text(cbP2(0));
    rl.select('.ln').attr('x2', m.l); rl.selectAll('.lead, .pill').style('opacity', 0);
    play(() => {
      bars.transition().delay((d) => (d.gi * 90 + d.si * 110) * q).duration(1000 * q).ease(d3.easeCubicOut).attrTween('d', (d) => (k) => TC.bar(d.x, y0 - d.h * k, d.w, d.h * k, rr));
      TC.count(nb, cbP2, 0, 0, 1).delay((d) => (d.gi * 90 + d.si * 110 + 150) * q).duration(900 * q).style('opacity', 1);
      rl.select('.ln').transition().delay(700 * q).duration(1000 * q).ease(d3.easeCubicInOut).attr('x2', W - m.r);
      rl.selectAll('.lead, .pill').transition().delay(1500 * q).duration(450).style('opacity', 1);
    });
  }
  // Narrow screens: a platform header, then one row per team with a Theory and an OJT bar, the figure after each bar,
  // and a thin dashed tick in each track at the overall figure.
  function caRows() {
    wrap.classList.add('rows');
    const list = H.el('div', 'tm-rows ca-rows'), els = [];
    plats.forEach((p) => {
      const T = full && R.theory.totals[p], O = full && R.ojt.totals[p], ph = H.el('div', 'ca-ph');
      ph.append(H.el('b', null, p)); if (T) ph.append(H.el('span', null, L(`Theory ${cbP2(T.progress)} · OJT ${cbP2(O.progress)}`, `Lý thuyết ${cbP2(T.progress)} · OJT ${cbP2(O.progress)}`)));
      list.append(ph);
      rows.filter((r) => r.p === p).forEach((r) => {
        const i = rows.indexOf(r), e = H.el('button', 'tm-row ca-row'); e.type = 'button'; e.style.setProperty('--i', i); e.setAttribute('aria-pressed', 'false');
        const hd = H.el('span', 'hd'); hd.append(H.el('b', null, r.team), H.el('small', null, [r.th.manpower, r.th.modules != null ? L(`${r.th.modules} modules`, `${r.th.modules} module`) : ''].filter(Boolean).join(' · '))); e.append(hd);
        [['th', L('Theory', 'Lý thuyết'), r.th], ['oj', 'OJT', r.oj]].forEach(([c, k, x]) => {
          const ln = H.el('span', 'ln ' + c), tr = H.el('span', 'tr'), bi = H.el('i'), val = v(x), b = H.el('b', 'v tc-n', val == null ? '—' : cbP2(val));
          bi.style.width = Math.min(1, (val || 0) / top) * 100 + '%'; tr.append(bi);
          const o = ov.find((z) => z[0] === c); if (o) { const rf = H.el('span', 'ref'); rf.style.left = Math.min(1, o[1] / top) * 100 + '%'; tr.append(rf); }
          if (val != null) b.dataset.v = val;
          ln.append(H.el('span', 'k', k), tr, b); e.append(ln);
        });
        e.addEventListener('pointerenter', (ev) => { if (ev.pointerType === 'mouse') ctx.hover(r); });
        e.addEventListener('pointerleave', (ev) => { if (ev.pointerType === 'mouse') ctx.leave(); });
        e.addEventListener('click', () => ctx.tap(r));
        list.append(e); els[i] = e;
      });
    });
    wrap.append(list);
    ctx.mark = (r) => els.forEach((e, i) => { e.classList.toggle('on', rows[i] === r); e.classList.toggle('dim', !!r && rows[i] !== r); e.setAttribute('aria-pressed', String(rows[i] === r)); });
    if (!(replay && !cuReduce.matches) && !TC.anim(key)) return;
    const ns = [...list.querySelectorAll('.tc-n')].filter((n) => n.dataset.v != null);
    list.classList.add('wait'); ns.forEach((n) => { n.textContent = cbP2(0); });
    play(() => {
      void list.offsetWidth; list.classList.remove('wait'); list.classList.add('go');
      ns.forEach((n) => TC.count(d3.select(n), cbP2, 0, +n.closest('.tm-row').style.getPropertyValue('--i') * 70 + 250, replay ? 600 : 900));
    });
  }
}
addEventListener('resize', () => { const b = document.getElementById('cb-achart'); if (currentPage !== 'training' || !b || b.hidden) return; if (Math.abs(b.clientWidth - caW) > 30) drawCbtaAsmChart(); });

