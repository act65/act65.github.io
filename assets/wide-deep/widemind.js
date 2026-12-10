// Interactive figures for the post "Wide and deep". No dependencies.
// The 1D kink finder is a port of pieces_1d in github.com/act65/widemind (widemind/transforms.py).
(function () {
  'use strict';

  // ---------- small numerics ----------
  function rng(seed) { // mulberry32
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function gauss(r) { return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()); }

  // a net is a list of layers {W: rows, b}; ReLU after every layer but the last
  function randomNet(sizes, seed) {
    const r = rng(seed), net = [];
    for (let l = 0; l + 1 < sizes.length; l++) {
      const nin = sizes[l], nout = sizes[l + 1], W = [], b = [];
      for (let i = 0; i < nout; i++) {
        const row = [];
        for (let j = 0; j < nin; j++) row.push(gauss(r) * Math.sqrt(2 / nin));
        W.push(row); b.push(gauss(r) / Math.sqrt(nin));
      }
      net.push({ W: W, b: b });
    }
    return net;
  }
  function sawtooth(depth, n) { // zigzag with n^depth pieces on [0, n]
    const c = [n]; for (let i = 1; i < n; i++) c.push(2 * n * (i % 2 ? -1 : 1));
    const knots = []; for (let i = 0; i < n; i++) knots.push(-i);
    const net = [{ W: knots.map(() => [1]), b: knots.slice() }];
    for (let l = 1; l < depth; l++) net.push({ W: knots.map(() => c.slice()), b: knots.slice() });
    net.push({ W: [c.slice()], b: [0] });
    return net;
  }
  function matvec(W, x, b) {
    const out = new Array(W.length);
    for (let i = 0; i < W.length; i++) {
      let s = b ? b[i] : 0; const row = W[i];
      for (let j = 0; j < row.length; j++) s += row[j] * x[j];
      out[i] = s;
    }
    return out;
  }
  function forward(net, x) {
    let h = x;
    for (let l = 0; l + 1 < net.length; l++) h = matvec(net[l].W, h, net[l].b).map(v => (v > 0 ? v : 0));
    return matvec(net[net.length - 1].W, h, net[net.length - 1].b);
  }
  function nParams(net) { return net.reduce((s, L) => s + L.W.length * L.W[0].length + L.b.length, 0); }

  function same(a, b) {
    let scale = 1, diff = 0;
    for (let i = 0; i < a.length; i++) { scale = Math.max(scale, Math.abs(a[i]), Math.abs(b[i])); diff = Math.max(diff, Math.abs(a[i] - b[i])); }
    return diff <= 1e-9 * scale;
  }
  // exact kinks of a scalar-input net: push intervals through the layers
  function pieces1d(net) {
    let pieces = [{ lo: -Infinity, hi: Infinity, A: [1], c: [0] }];
    for (let l = 0; l + 1 < net.length; l++) {
      const next = [];
      for (const p of pieces) {
        const S = matvec(net[l].W, p.A), I = matvec(net[l].W, p.c, net[l].b);
        const cuts = [];
        for (let j = 0; j < S.length; j++) if (S[j] !== 0) { const t = -I[j] / S[j]; if (t > p.lo && t < p.hi) cuts.push(t); }
        cuts.sort((a, b) => a - b);
        const edges = [p.lo];
        for (const t of cuts) if (t !== edges[edges.length - 1]) edges.push(t);
        edges.push(p.hi);
        for (let e = 0; e + 1 < edges.length; e++) {
          const lo = edges[e], hi = edges[e + 1];
          const mid = !isFinite(lo) && !isFinite(hi) ? 0 : !isFinite(lo) ? hi - 1 : !isFinite(hi) ? lo + 1 : 0.5 * (lo + hi);
          const A = S.map((s, j) => (s * mid + I[j] > 0 ? s : 0)), c = I.map((v, j) => (S[j] * mid + v > 0 ? v : 0));
          const last = next[next.length - 1];
          if (last && same(last.A, A) && same(last.c, c)) last.hi = hi; else next.push({ lo: lo, hi: hi, A: A, c: c });
        }
      }
      pieces = next;
    }
    const L = net[net.length - 1], out = [];
    for (const p of pieces) {
      const s = matvec(L.W, p.A), i = matvec(L.W, p.c, L.b), last = out[out.length - 1];
      if (last && same(last.s, s) && same(last.i, i)) last.hi = p.hi; else out.push({ lo: p.lo, hi: p.hi, s: s, i: i });
    }
    return out; // out.length pieces, out.length - 1 kinks at out[k].hi
  }
  function restrictToLine(net, p, v) { // t -> f(p + t v)
    const W = net[0].W;
    return [{ W: W.map(r => [r[0] * v[0] + r[1] * v[1]]), b: W.map((r, i) => r[0] * p[0] + r[1] * p[1] + net[0].b[i]) }].concat(net.slice(1));
  }

  // ---------- drawing helpers ----------
  const INK = '#222', BLUE = '#2b6cb0', ORANGE = '#dd6b20', GREY = '#999';
  function setup(canvas, w, h) {
    const dpr = window.devicePixelRatio || 1;
    canvas.style.width = '100%'; canvas.style.maxWidth = w + 'px'; canvas.style.height = 'auto';
    canvas.width = w * dpr; canvas.height = h * dpr;
    const ctx = canvas.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return ctx;
  }
  function el(tag, attrs, parent) {
    const e = document.createElement(tag);
    for (const k in attrs || {}) { if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }
    if (parent) parent.appendChild(e);
    return e;
  }
  function slider(parent, label, min, max, value, oninput) {
    const wrap = el('label', { style: 'display:inline-block;margin:0 1em .4em 0;font-size:.9em' }, parent);
    const span = el('span', { text: label + ': ' + value + ' ' }, wrap);
    const s = el('input', { type: 'range', min: min, max: max, value: value, step: 1, style: 'vertical-align:middle' }, wrap);
    s.addEventListener('input', () => { span.textContent = label + ': ' + s.value + ' '; oninput(+s.value); });
    return s;
  }
  function fmt(n) { return n >= 1e6 ? n.toExponential(1).replace('e+', 'e') : String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  // ---------- figure 1: scalar input, folded vs random ----------
  function figure1(root) {
    const W = 680, H = 260;
    let n = 2, L = 4, mode = 'folded', seed = 1;
    const controls = el('div', {}, root);
    slider(controls, 'width', 2, 8, n, v => { n = v; draw(); });
    slider(controls, 'depth', 1, 8, L, v => { L = v; draw(); });
    const bFold = el('button', { text: 'folded weights', type: 'button' }, controls);
    const bRand = el('button', { text: 'random weights', type: 'button', style: 'margin-left:.4em' }, controls);
    const ctx = setup(el('canvas', { style: 'display:block;margin:.4em 0' }, root), W, H);
    const read = el('p', { style: 'font-size:.9em;margin:.2em 0 1em' }, root);
    bFold.onclick = () => { mode = 'folded'; draw(); };
    bRand.onclick = () => { mode = 'random'; seed++; draw(); };

    function draw() {
      bFold.style.fontWeight = mode === 'folded' ? 'bold' : 'normal';
      bRand.style.fontWeight = mode === 'random' ? 'bold' : 'normal';
      const sizes = [1].concat(Array(L).fill(n), [1]);
      const net = mode === 'folded' ? sawtooth(L, n) : randomNet(sizes, seed * 7919 + n * 31 + L);
      const x0 = mode === 'folded' ? 0 : -3, x1 = mode === 'folded' ? n : 3;
      const N = W * 4, ys = new Float64Array(N + 1);
      let lo = Infinity, hi = -Infinity;
      for (let i = 0; i <= N; i++) { ys[i] = forward(net, [x0 + (x1 - x0) * i / N])[0]; lo = Math.min(lo, ys[i]); hi = Math.max(hi, ys[i]); }
      if (hi - lo < 1e-9) { hi += 1; lo -= 1; }
      ctx.clearRect(0, 0, W, H);
      const px = x => 10 + (W - 20) * (x - x0) / (x1 - x0), py = y => H - 22 - (H - 40) * (y - lo) / (hi - lo);
      let pieces, shown = null;
      if (mode === 'folded') pieces = Math.pow(n, L);
      else {
        const ps = pieces1d(net); pieces = ps.length; shown = 0;
        ctx.strokeStyle = ORANGE; ctx.lineWidth = 1;
        for (let k = 0; k + 1 < ps.length; k++) {
          const t = ps[k].hi; if (t <= x0 || t >= x1) continue; shown++;
          ctx.beginPath(); ctx.moveTo(px(t), H - 20); ctx.lineTo(px(t), H - 8); ctx.stroke();
        }
      }
      ctx.strokeStyle = BLUE; ctx.lineWidth = 1.2; ctx.beginPath();
      for (let i = 0; i <= N; i++) { const X = px(x0 + (x1 - x0) * i / N), Y = py(ys[i]); if (i) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); }
      ctx.stroke();
      const bound = Math.pow(n + 1, L), neurons = n * L;
      read.innerHTML = '<b>' + neurons + '</b> neurons, <b>' + nParams(net) + '</b> weights. ' +
        (mode === 'folded'
          ? 'Straight pieces: <b>' + fmt(pieces) + '</b> (width<sup>depth</sup>).'
          : 'Straight pieces: <b>' + pieces + '</b> (' + shown + ' kinks in view, marked in orange).') +
        ' One hidden layer needs a neuron per kink, so about <b>' + fmt(pieces) + '</b> neurons. The most any net of this shape can have is ' + fmt(bound) + '.';
    }
    draw();
  }

  // ---------- figure 2: two inputs, straight vs bent kinks ----------
  function figure2(root) {
    const S = 340, PW = 340, PH = 150, R = 2.5;
    let n = 6, deep = true, seed = 3, y0 = 0.4, net, base;
    const controls = el('div', {}, root);
    slider(controls, 'neurons per layer', 2, 12, n, v => { n = v; rebuild(); });
    const bDeep = el('button', { text: 'two hidden layers', type: 'button' }, controls);
    const bShal = el('button', { text: 'one hidden layer', type: 'button', style: 'margin-left:.4em' }, controls);
    const bNew = el('button', { text: 'new weights', type: 'button', style: 'margin-left:.4em' }, controls);
    const row = el('div', { style: 'display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;margin:.4em 0' }, root);
    const cv = el('canvas', { style: 'cursor:ns-resize;touch-action:none' }, row);
    const ctx = setup(cv, S, S);
    const right = el('div', { style: 'flex:1;min-width:260px' }, row);
    const pctx = setup(el('canvas', {}, right), PW, PH);
    const read = el('p', { style: 'font-size:.9em;margin:.4em 0' }, right);
    bDeep.onclick = () => { deep = true; rebuild(); };
    bShal.onclick = () => { deep = false; rebuild(); };
    bNew.onclick = () => { seed++; rebuild(); };

    function rebuild() {
      bDeep.style.fontWeight = deep ? 'bold' : 'normal'; bShal.style.fontWeight = deep ? 'normal' : 'bold';
      net = randomNet(deep ? [2, n, n, 1] : [2, 2 * n, 1], seed * 104729 + n);
      // activation pattern per pixel; colour the pixels where it changes
      const G = S, pat = new Array(G * G);
      for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
        const x = [-R + 2 * R * (i + 0.5) / G, R - 2 * R * (j + 0.5) / G];
        const z1 = matvec(net[0].W, x, net[0].b);
        let k1 = '', k2 = '';
        for (const v of z1) k1 += v > 0 ? '1' : '0';
        if (deep) { const z2 = matvec(net[1].W, z1.map(v => (v > 0 ? v : 0)), net[1].b); for (const v of z2) k2 += v > 0 ? '1' : '0'; }
        pat[j * G + i] = [k1, k2];
      }
      const off = document.createElement('canvas'); off.width = G; off.height = G;
      const octx = off.getContext('2d'), img = octx.createImageData(G, G);
      for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
        const p = pat[j * G + i], q = pat[j * G + Math.min(i + 1, G - 1)], r = pat[Math.min(j + 1, G - 1) * G + i];
        let col = [250, 250, 247];
        if (p[1] !== q[1] || p[1] !== r[1]) col = [221, 107, 32];
        if (p[0] !== q[0] || p[0] !== r[0]) col = [43, 108, 176];
        const o = 4 * (j * G + i); img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2]; img.data[o + 3] = 255;
      }
      octx.putImageData(img, 0, 0); base = off;
      draw();
    }
    function draw() {
      ctx.clearRect(0, 0, S, S); ctx.imageSmoothingEnabled = false; ctx.drawImage(base, 0, 0, S, S);
      const Y = S * (R - y0) / (2 * R);
      ctx.strokeStyle = INK; ctx.lineWidth = 1.5; ctx.setLineDash([6, 4]); ctx.beginPath(); ctx.moveTo(0, Y); ctx.lineTo(S, Y); ctx.stroke(); ctx.setLineDash([]);
      // the slice t -> f(t, y0), with its exact kinks on the whole line
      const ps = pieces1d(restrictToLine(net, [0, y0], [1, 0]));
      const N = PW * 2, ys = []; let lo = Infinity, hi = -Infinity;
      for (let i = 0; i <= N; i++) { const v = forward(net, [-R + 2 * R * i / N, y0])[0]; ys.push(v); lo = Math.min(lo, v); hi = Math.max(hi, v); }
      if (hi - lo < 1e-9) { hi += 1; lo -= 1; }
      pctx.clearRect(0, 0, PW, PH);
      let shown = 0; pctx.strokeStyle = GREY; pctx.lineWidth = 1;
      for (let k = 0; k + 1 < ps.length; k++) {
        const t = ps[k].hi; if (t <= -R || t >= R) continue; shown++;
        const X = PW * (t + R) / (2 * R); pctx.beginPath(); pctx.moveTo(X, 4); pctx.lineTo(X, PH - 4); pctx.stroke();
      }
      pctx.strokeStyle = INK; pctx.lineWidth = 1.5; pctx.beginPath();
      for (let i = 0; i <= N; i++) { const X = PW * i / N, Yp = PH - 10 - (PH - 20) * (ys[i] - lo) / (hi - lo); if (i) pctx.lineTo(X, Yp); else pctx.moveTo(X, Yp); }
      pctx.stroke();
      read.innerHTML = 'The net along the dashed line. Kinks on the whole line, out to infinity: <b>' + (ps.length - 1) + '</b> (' + shown + ' in view).<br>' +
        (deep ? 'Drag the line. The count changes: the orange kinks bend, so a line can miss them or hit them twice.'
              : 'Drag the line. The count stays put: every kink is a straight line, and a straight line meets it exactly once.');
    }
    function move(ev) {
      const r = cv.getBoundingClientRect();
      y0 = Math.max(-R, Math.min(R, R - 2 * R * (ev.clientY - r.top) / r.height)); draw();
    }
    let down = false;
    cv.addEventListener('pointerdown', ev => { down = true; cv.setPointerCapture(ev.pointerId); move(ev); });
    cv.addEventListener('pointermove', ev => { if (down) move(ev); });
    cv.addEventListener('pointerup', () => { down = false; });
    rebuild();
  }

  // ---------- figure 3: deep nets beside their shallow counterparts ----------
  function drawNet(ctx, x0, y0, w, h, sizes, colour) {
    // every neuron is one dot, at the same scale in both diagrams; big layers wrap into blocks
    const P = 4, rows = Math.floor(h / P), gapMin = 14;
    const cols = sizes.map(n => Math.ceil(n / rows));
    const used = cols.reduce((s, c) => s + c * P, 0);
    const gap = Math.max(gapMin, Math.min(46, (w - used) / Math.max(1, sizes.length - 1)));
    const blocks = []; let x = x0;
    sizes.forEach((n, i) => {
      const r = Math.min(n, rows), top = y0 + (h - r * P) / 2;
      blocks.push({ x: x, top: top, r: r, c: cols[i], n: n }); x += cols[i] * P + gap;
    });
    const pos = (b, k) => [b.x + Math.floor(k / rows) * P + 1.5, b.top + (k % rows) * P + 1.5];
    for (let i = 0; i + 1 < blocks.length; i++) {
      const a = blocks[i], b = blocks[i + 1];
      if (a.n * b.n <= 400) {
        ctx.strokeStyle = 'rgba(0,0,0,.13)'; ctx.lineWidth = 0.6; ctx.beginPath();
        for (let p = 0; p < a.n; p++) for (let q = 0; q < b.n; q++) { const u = pos(a, p), v = pos(b, q); ctx.moveTo(u[0], u[1]); ctx.lineTo(v[0], v[1]); }
        ctx.stroke();
      } else {
        ctx.fillStyle = 'rgba(0,0,0,.06)'; ctx.beginPath();
        ctx.moveTo(a.x + a.c * P, a.top); ctx.lineTo(b.x, b.top); ctx.lineTo(b.x, b.top + b.r * P); ctx.lineTo(a.x + a.c * P, a.top + a.r * P); ctx.closePath(); ctx.fill();
      }
    }
    blocks.forEach((b, i) => {
      ctx.fillStyle = (i === 0 || i === blocks.length - 1) ? GREY : colour;
      for (let k = 0; k < b.n; k++) { const p = pos(b, k); ctx.fillRect(p[0] - 1.5, p[1] - 1.5, 3, 3); }
    });
    return x - gap - x0;
  }
  const LAYER_COLS = [[43, 108, 176], [221, 107, 32], [56, 161, 105], [128, 90, 213], [214, 69, 65], [49, 151, 149], [183, 121, 31], [90, 103, 216]];
  function kinkMap(net, G, R) { // offscreen canvas: pixels where the slope of the output changes, coloured by the layer of the neuron that switches
    const pat = new Array(G * G), grad = new Array(G * G), nh = net.length - 1;
    let gmax = 0;
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
      let h = [-R + 2 * R * (i + 0.5) / G, R - 2 * R * (j + 0.5) / G], gx = [1, 0], gy = [0, 1]; const ks = [];
      for (let l = 0; l <= nh; l++) { // carry the two partial derivatives forward with the activations
        const W = net[l].W, z = matvec(W, h, net[l].b), zero = z.map(() => 0);
        let dx = matvec(W, gx, zero), dy = matvec(W, gy, zero);
        if (l < nh) {
          let k = ''; for (const v of z) k += v > 0 ? '1' : '0'; ks.push(k);
          h = z.map(v => (v > 0 ? v : 0)); dx = dx.map((v, q) => (z[q] > 0 ? v : 0)); dy = dy.map((v, q) => (z[q] > 0 ? v : 0));
        }
        gx = dx; gy = dy;
      }
      const g = gx.concat(gy); for (const v of g) gmax = Math.max(gmax, Math.abs(v));
      pat[j * G + i] = ks; grad[j * G + i] = g;
    }
    const differ = (a, b) => { for (let q = 0; q < a.length; q++) if (Math.abs(a[q] - b[q]) > 1e-9 * gmax) return true; return false; };
    const off = document.createElement('canvas'); off.width = G; off.height = G;
    const octx = off.getContext('2d'), img = octx.createImageData(G, G);
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
      const a = j * G + i, b = j * G + Math.min(i + 1, G - 1), c = Math.min(j + 1, G - 1) * G + i;
      const p = pat[a], q = pat[b], r = pat[c];
      let col = [250, 250, 247];
      if (differ(grad[a], grad[b]) || differ(grad[a], grad[c]))
        for (let l = nh - 1; l >= 0; l--) if (p[l] !== q[l] || p[l] !== r[l]) col = LAYER_COLS[l % LAYER_COLS.length];
      const o = 4 * (j * G + i); img.data[o] = col[0]; img.data[o + 1] = col[1]; img.data[o + 2] = col[2]; img.data[o + 3] = 255;
    }
    octx.putImageData(img, 0, 0); return off;
  }
  function figure3(root, data) {
    const W = 680, S = 200, H = S + 30 + 210;
    let cur = 0;
    const controls = el('div', { style: 'margin-bottom:.4em' }, root);
    const buttons = [];
    [1, 2].forEach(d => {
      const line = el('div', { style: 'font-size:.9em;margin:.2em 0' }, controls);
      el('span', { text: (d === 1 ? 'One input: ' : 'Two inputs: ') }, line);
      data.cases.forEach((c, i) => {
        if (c.d !== d) return;
        const b = el('button', { text: c.label, type: 'button', style: 'margin:0 .3em .3em 0' }, line);
        b.onclick = () => { cur = i; draw(); }; buttons[i] = b;
      });
    });
    const ctx = setup(el('canvas', { style: 'display:block;margin:.4em 0' }, root), W, H);
    const read = el('p', { style: 'font-size:.9em;margin:.2em 0 1em' }, root);

    function draw() {
      buttons.forEach((b, i) => { b.style.fontWeight = i === cur ? 'bold' : 'normal'; });
      const c = data.cases[cur], net = c.deep;
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = INK; ctx.font = '12px sans-serif'; ctx.textBaseline = 'top';
      // top left: the function
      if (c.d === 1) {
        const x0 = c.view[0], x1 = c.view[1], N = S * 4, ys = [], zs = [];
        let lo = Infinity, hi = -Infinity;
        for (let i = 0; i <= N; i++) {
          const x = [x0 + (x1 - x0) * i / N], y = forward(net, x)[0]; ys.push(y); lo = Math.min(lo, y); hi = Math.max(hi, y);
          if (c.flat) zs.push(forward(c.flat, x)[0]);
        }
        if (hi - lo < 1e-9) { hi += 1; lo -= 1; }
        const px = i => 4 + (S + 60 - 8) * i / N, py = y => S - 6 - (S - 24) * (y - lo) / (hi - lo) + 14;
        const curve = (v, col, lw, dash) => { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash); ctx.beginPath(); v.forEach((y, i) => { if (i) ctx.lineTo(px(i), py(y)); else ctx.moveTo(px(i), py(y)); }); ctx.stroke(); ctx.setLineDash([]); };
        curve(ys, BLUE, 3, []);
        if (c.flat) curve(zs, ORANGE, 1.2, [5, 4]);
        ctx.fillStyle = INK; ctx.fillText(c.flat ? 'output: deep (blue), shallow (orange, dashed)' : 'output of the deep net', 4, 0);
      } else {
        ctx.imageSmoothingEnabled = false; ctx.drawImage(kinkMap(net, S, 1), 0, 14, S, S);
        ctx.fillStyle = INK; ctx.fillText('creases, coloured by layer', 4, 0);
      }
      // top right: the deep net
      const dx = S + 90;
      ctx.fillStyle = INK; ctx.fillText('deep: ' + c.sizes.slice(1, -1).join(', ') + ' neurons per layer', dx, 0);
      drawNet(ctx, dx, 18, W - dx - 4, S - 8, c.sizes, BLUE);
      // bottom: the shallow net, same dot size
      const fs = [c.sizes[0]].concat(c.flat_widths, [c.sizes[c.sizes.length - 1]]);
      ctx.fillStyle = INK; ctx.fillText('shallow: ' + c.flat_widths.map(fmt).join(' and ') + ' neurons', 0, S + 30);
      drawNet(ctx, 0, S + 48, W - 4, 190, fs, ORANGE);
      const hid = c.sizes.slice(1, -1).reduce((a, b) => a + b, 0), fhid = c.flat_widths.reduce((a, b) => a + b, 0);
      const ratio = c.flat_nonzeros / c.deep_params;
      read.innerHTML = 'Deep: <b>' + fmt(hid) + '</b> neurons, <b>' + fmt(c.deep_params) + '</b> weights. ' +
        'Shallow: <b>' + fmt(fhid) + '</b> neurons in ' + (c.d === 1 ? 'one layer' : 'two layers') + ', <b>' + fmt(c.flat_nonzeros) + '</b> non-zero weights, ' +
        (ratio >= 1 ? '<b>' + (ratio >= 10 ? Math.round(ratio) : ratio.toFixed(1)) + ' times more</b>.' : '<b>' + Math.round(100 * ratio) + '%</b> of the deep net.') +
        ' The function has ' + fmt(c.pieces) + (c.d === 1 ? ' straight pieces' : ' flat regions in the square') +
        '. Largest difference between the two nets, relative to the largest output: ' + (c.max_error > 0 ? c.max_error.toExponential(0).replace('e-', ' &times; 10<sup>&minus;') + '</sup>' : '0') + '.';
    }
    draw();
  }

  const api = { randomNet: randomNet, sawtooth: sawtooth, forward: forward, pieces1d: pieces1d, restrictToLine: restrictToLine, nParams: nParams };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document !== 'undefined') {
    const go = () => {
      const a = document.getElementById('wd-fig1'), b = document.getElementById('wd-fig2');
      if (a) figure1(a); if (b) figure2(b);
      const c = document.getElementById('wd-fig3');
      if (c && window.WD_GALLERY) figure3(c, window.WD_GALLERY);
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  }
})();
