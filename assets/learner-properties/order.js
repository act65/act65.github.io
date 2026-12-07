// Section 3: the same 40 points, presented in 30 different orders.
// Model y = a x + b + noise. Sequential Bayes (Gaussian prior, known noise, one rank-1 update
// per point) against SGD with a constant step size, both making passes over the data in that order.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);
  const TRUE = [1.5, 0.5], SIGMA = 0.5, PRIOR_VAR = 100;

  function data(n, seed) {
    const R = LP.rng(seed);
    return Array.from({ length: n }, () => {
      const x = 2 * R.u() - 1;
      return { x, y: TRUE[0] * x + TRUE[1] + SIGMA * R.normal() };
    });
  }

  function shuffle(arr, R) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(R.u() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }

  // Sequential Bayesian linear regression: mean m and covariance P, one point at a time.
  function bayes(pts) {
    let m = [0, 0], P = [[PRIOR_VAR, 0], [0, PRIOR_VAR]];
    for (const { x, y } of pts) {
      const phi = [x, 1];
      const Pphi = [P[0][0] * phi[0] + P[0][1] * phi[1], P[1][0] * phi[0] + P[1][1] * phi[1]];
      const s = phi[0] * Pphi[0] + phi[1] * Pphi[1] + SIGMA * SIGMA;
      const k = [Pphi[0] / s, Pphi[1] / s];
      const r = y - (m[0] * phi[0] + m[1] * phi[1]);
      m = [m[0] + k[0] * r, m[1] + k[1] * r];
      P = [[P[0][0] - k[0] * Pphi[0], P[0][1] - k[0] * Pphi[1]], [P[1][0] - k[1] * Pphi[0], P[1][1] - k[1] * Pphi[1]]];
    }
    return m;
  }

  function sgd(pts, lr, passes) {
    let w = [0, 0];
    for (let e = 0; e < passes; e++)
      for (const { x, y } of pts) {
        const r = w[0] * x + w[1] - y;
        w = [w[0] - lr * r * x, w[1] - lr * r];
      }
    return w;
  }

  const spread = (ws) => {
    const m0 = ws.reduce((s, w) => s + w[0], 0) / ws.length, m1 = ws.reduce((s, w) => s + w[1], 0) / ws.length;
    return Math.sqrt(ws.reduce((s, w) => s + (w[0] - m0) ** 2 + (w[1] - m1) ** 2, 0) / ws.length);
  };

  function mount(el) {
    const canvas = el.querySelector("canvas");
    const out = el.querySelector(".lp-readout");
    const pts = data(40, 5);
    let seed = 1;
    el.querySelector("#or-shuffle").addEventListener("click", () => { seed++; draw(); });
    const draw = () => {
      const lr = Math.pow(10, +el.querySelector("#or-lr").value);
      const passes = +el.querySelector("#or-passes").value;
      const R = LP.rng(seed);
      const orders = Array.from({ length: 30 }, () => shuffle(pts, R));
      const wb = orders.map(bayes), ws = orders.map((o) => sgd(o, lr, passes));
      LP.plot(canvas, { xlim: [0, 3], ylim: [-0.5, 1.5], xlabel: "slope a", ylabel: "intercept b", aspect: 0.55 })
        .points(ws.map((w) => w[0]), ws.map((w) => w[1]), "orange", 3.5, 0.8)
        .points(wb.map((w) => w[0]), wb.map((w) => w[1]), "blue", 5)
        .marker(TRUE[0], TRUE[1], "green", 9, "star")
        .legend([["SGD, one point per order", "orange"], ["Bayes, one point per order", "blue"], ["true (a, b)", "green"]], "left");
      out.textContent = `Spread of the final (a, b) across the 30 orders: SGD ${spread(ws).toExponential(1)}, ` +
        `sequential Bayes ${spread(wb).toExponential(1)} (rounding error).`;
    };
    LP.bind(el, draw);
  }

  const api = { data, bayes, sgd, shuffle, spread };
  if (typeof document !== "undefined") document.querySelectorAll(".lp-order").forEach(mount);
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
