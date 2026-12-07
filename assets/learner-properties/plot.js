// Minimal canvas plotting for the widgets in "How much should one observation move a learner?".
// No dependencies. Each widget calls LP.plot(canvas, opts) and redraws from scratch on every change.
(function (root) {
  const COLORS = {
    blue: "#2a6fb0", orange: "#d9822b", green: "#3c8d4f", red: "#c0392b",
    purple: "#7b4fa0", grey: "#888888", light: "#dddddd", ink: "#222222",
  };

  function niceTicks(lo, hi, n) {
    const span = hi - lo;
    if (!(span > 0)) return [lo];
    const raw = span / n;
    const mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => span / s <= n) || 10 * mag;
    const ticks = [];
    for (let t = Math.ceil(lo / step) * step; t <= hi + 1e-9 * span; t += step) ticks.push(+t.toPrecision(12));
    return ticks;
  }

  function fmt(t) {
    const a = Math.abs(t);
    if (a === 0) return "0";
    if (a >= 1e4 || a < 1e-3) return t.toExponential(0);
    return +t.toPrecision(3) + "";
  }

  function plot(canvas, o) {
    const dpr = (typeof window !== "undefined" && window.devicePixelRatio) || 1;
    const W = canvas.clientWidth || 600;
    const Hh = o.height || Math.round(W * (o.aspect || 0.55));
    canvas.width = W * dpr;
    canvas.height = Hh * dpr;
    canvas.style.height = Hh + "px";
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, Hh);
    const m = Object.assign({ l: 52, r: 12, t: o.title ? 24 : 10, b: 40 }, o.margin || {});
    const pw = W - m.l - m.r, ph = Hh - m.t - m.b;
    const [x0, x1] = o.xlim, [y0, y1] = o.ylim;
    const lx = (x) => (o.logx ? Math.log10(x) : x);
    const X = (x) => m.l + ((lx(x) - lx(x0)) / (lx(x1) - lx(x0))) * pw;
    const Y = (y) => m.t + (1 - (y - y0) / (y1 - y0)) * ph;

    ctx.font = "12px sans-serif";
    ctx.fillStyle = COLORS.ink;
    ctx.strokeStyle = COLORS.light;
    ctx.lineWidth = 1;
    // grid + ticks
    const xt = o.logx
      ? niceTicks(Math.log10(x0), Math.log10(x1), 5).filter((t) => Number.isInteger(t)).map((t) => Math.pow(10, t))
      : niceTicks(x0, x1, o.xticks || 6);
    const yt = niceTicks(y0, y1, o.yticks || 5);
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    xt.forEach((t) => {
      ctx.beginPath(); ctx.moveTo(X(t), m.t); ctx.lineTo(X(t), m.t + ph); ctx.stroke();
      ctx.fillText(fmt(t), X(t), m.t + ph + 4);
    });
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    yt.forEach((t) => {
      ctx.beginPath(); ctx.moveTo(m.l, Y(t)); ctx.lineTo(m.l + pw, Y(t)); ctx.stroke();
      ctx.fillText(fmt(t), m.l - 4, Y(t));
    });
    ctx.strokeStyle = COLORS.ink;
    ctx.strokeRect(m.l, m.t, pw, ph);
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    if (o.xlabel) ctx.fillText(o.xlabel, m.l + pw / 2, Hh - 2);
    if (o.title) { ctx.textBaseline = "top"; ctx.font = "bold 12px sans-serif"; ctx.fillText(o.title, m.l + pw / 2, 4); ctx.font = "12px sans-serif"; }
    if (o.ylabel) {
      ctx.save(); ctx.translate(12, m.t + ph / 2); ctx.rotate(-Math.PI / 2);
      ctx.textBaseline = "middle"; ctx.fillText(o.ylabel, 0, 0); ctx.restore();
    }

    const clip = (f) => {
      ctx.save(); ctx.beginPath(); ctx.rect(m.l, m.t, pw, ph); ctx.clip(); f(); ctx.restore();
    };
    const api = {
      X, Y, ctx,
      line(xs, ys, color, width, dash) {
        clip(() => {
          ctx.strokeStyle = COLORS[color] || color; ctx.lineWidth = width || 2; ctx.setLineDash(dash || []);
          ctx.beginPath();
          let pen = false;
          for (let i = 0; i < xs.length; i++) {
            if (!isFinite(ys[i])) { pen = false; continue; }
            pen ? ctx.lineTo(X(xs[i]), Y(ys[i])) : ctx.moveTo(X(xs[i]), Y(ys[i]));
            pen = true;
          }
          ctx.stroke(); ctx.setLineDash([]);
        });
        return api;
      },
      band(xs, lo, hi, color, alpha) {
        clip(() => {
          ctx.fillStyle = COLORS[color] || color; ctx.globalAlpha = alpha || 0.2;
          ctx.beginPath();
          xs.forEach((x, i) => (i ? ctx.lineTo(X(x), Y(hi[i])) : ctx.moveTo(X(x), Y(hi[i]))));
          for (let i = xs.length - 1; i >= 0; i--) ctx.lineTo(X(xs[i]), Y(lo[i]));
          ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
        });
        return api;
      },
      points(xs, ys, color, r, alpha) {
        clip(() => {
          ctx.fillStyle = COLORS[color] || color; ctx.globalAlpha = alpha || 1;
          xs.forEach((x, i) => { ctx.beginPath(); ctx.arc(X(x), Y(ys[i]), r || 3, 0, 2 * Math.PI); ctx.fill(); });
          ctx.globalAlpha = 1;
        });
        return api;
      },
      marker(x, y, color, r, shape) {
        clip(() => {
          const c = COLORS[color] || color, s = r || 6;
          ctx.strokeStyle = c; ctx.fillStyle = c; ctx.lineWidth = 2;
          if (shape === "x") {
            ctx.beginPath(); ctx.moveTo(X(x) - s, Y(y) - s); ctx.lineTo(X(x) + s, Y(y) + s);
            ctx.moveTo(X(x) - s, Y(y) + s); ctx.lineTo(X(x) + s, Y(y) - s); ctx.stroke();
          } else if (shape === "star") {
            ctx.beginPath();
            for (let k = 0; k < 10; k++) {
              const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = k % 2 ? s / 2.2 : s;
              const px = X(x) + rr * Math.cos(a), py = Y(y) + rr * Math.sin(a);
              k ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
            }
            ctx.closePath(); ctx.fill();
          } else {
            ctx.beginPath(); ctx.arc(X(x), Y(y), s / 1.5, 0, 2 * Math.PI); ctx.fill();
          }
        });
        return api;
      },
      vline(x, color, dash, width) { return api.line([x, x], [y0, y1], color, width || 1, dash); },
      hline(y, color, dash, width) { return api.line([x0, x1], [y, y], color, width || 1, dash); },
      legend(items, corner) {
        // items: [[label, color, dash]]
        const lh = 16, wBox = Math.max(...items.map(([l]) => ctx.measureText(l).width)) + 34;
        const right = corner !== "left";
        const bx = right ? m.l + pw - wBox - 6 : m.l + 6, by = corner === "bottom" ? m.t + ph - items.length * lh - 10 : m.t + 6;
        ctx.fillStyle = "rgba(255,255,255,0.85)";
        ctx.fillRect(bx, by, wBox, items.length * lh + 4);
        ctx.textAlign = "left"; ctx.textBaseline = "middle";
        items.forEach(([label, color, dash], i) => {
          const yy = by + 10 + i * lh;
          ctx.strokeStyle = COLORS[color] || color; ctx.lineWidth = 2; ctx.setLineDash(dash || []);
          ctx.beginPath(); ctx.moveTo(bx + 6, yy); ctx.lineTo(bx + 26, yy); ctx.stroke(); ctx.setLineDash([]);
          ctx.fillStyle = COLORS.ink; ctx.fillText(label, bx + 30, yy);
        });
        return api;
      },
    };
    return api;
  }

  // ---- random numbers (seedable, so every widget redraw is reproducible) ----
  function rng(seed) {
    let s = seed >>> 0 || 1;
    const u = () => {
      // mulberry32
      s = (s + 0x6d2b79f5) >>> 0;
      let t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const normal = () => {
      let a = 0;
      while (a === 0) a = u();
      return Math.sqrt(-2 * Math.log(a)) * Math.cos(2 * Math.PI * u());
    };
    const gamma = (k) => {
      // Marsaglia & Tsang; k >= 1 here (Beta(1+S, 1+F) parameters)
      if (k < 1) return gamma(k + 1) * Math.pow(u(), 1 / k);
      const d = k - 1 / 3, c = 1 / Math.sqrt(9 * d);
      for (;;) {
        let x, v;
        do { x = normal(); v = 1 + c * x; } while (v <= 0);
        v = v * v * v;
        const uu = u();
        if (uu < 1 - 0.0331 * x * x * x * x) return d * v;
        if (Math.log(uu) < 0.5 * x * x + d * (1 - v + Math.log(v))) return d * v;
      }
    };
    const beta = (a, b) => { const x = gamma(a); return x / (x + gamma(b)); };
    return { u, normal, gamma, beta };
  }

  // Wire a set of <input> elements so that any change calls `draw`; also update `<span data-for=id>` readouts.
  function bind(container, draw) {
    const inputs = container.querySelectorAll("input, select");
    const update = () => {
      inputs.forEach((el) => {
        const out = container.querySelector(`[data-for="${el.id}"]`);
        if (out) out.textContent = el.dataset.fmt ? root.LP.fmts[el.dataset.fmt](+el.value) : el.value;
      });
      draw();
    };
    inputs.forEach((el) => el.addEventListener("input", update));
    if (typeof window !== "undefined") window.addEventListener("resize", draw);
    update();
  }

  const fmts = {
    pow10: (v) => (+Math.pow(10, v).toPrecision(2)).toString(),
    pct: (v) => Math.round(100 * v) + "%",
  };

  const LP = { plot, rng, bind, COLORS, fmts };
  root.LP = LP;
  if (typeof module !== "undefined") module.exports = LP;
})(typeof window !== "undefined" ? window : globalThis);
