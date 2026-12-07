// Section 6: training on P = U[-1, 1], testing on Q = U[-1 + d, 1 + d].
// Polynomial least squares (Chebyshev basis, tiny ridge) on 20 noisy samples of f(x) = sin(2.5 x).
// The test risk under Q, and the bound R_Q <= R_P + L * W1(P, Q), where W1(P, Q) = d for a pure
// shift and L is the Lipschitz constant of the pointwise risk g(x) = (fhat(x) - f(x))^2 + sigma^2
// on [-1, 1 + d], estimated on a fine grid.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);
  const SIGMA = 0.15, N = 20;
  const f = (x) => Math.sin(2.5 * x);

  function cheb(x, deg) {
    const T = [1, x];
    for (let k = 2; k <= deg; k++) T.push(2 * x * T[k - 1] - T[k - 2]);
    return T.slice(0, deg + 1);
  }

  function solve(A, b) {
    const n = b.length, M = A.map((r, i) => r.concat([b[i]]));
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < n; r++) {
        if (r === c) continue;
        const k = M[r][c] / M[c][c];
        for (let j = c; j <= n; j++) M[r][j] -= k * M[c][j];
      }
    }
    return M.map((r, i) => r[n] / r[i]);
  }

  function fit(pts, deg) {
    const k = deg + 1, A = Array.from({ length: k }, () => new Array(k).fill(0)), b = new Array(k).fill(0);
    for (const { x, y } of pts) {
      const t = cheb(x, deg);
      for (let i = 0; i < k; i++) { b[i] += t[i] * y; for (let j = 0; j < k; j++) A[i][j] += t[i] * t[j]; }
    }
    for (let i = 0; i < k; i++) A[i][i] += 1e-6;
    const c = solve(A, b);
    return (x) => cheb(x, deg).reduce((s, t, i) => s + t * c[i], 0);
  }

  function data(seed) {
    const R = LP.rng(seed);
    return Array.from({ length: N }, () => { const x = 2 * R.u() - 1; return { x, y: f(x) + SIGMA * R.normal() }; });
  }

  // risk under U[lo, hi], and Lipschitz constant of g on [a, b]
  function analyse(fh, dMax) {
    const g = (x) => (fh(x) - f(x)) ** 2 + SIGMA * SIGMA;
    const risk = (lo, hi) => { let s = 0; const m = 400; for (let i = 0; i < m; i++) s += g(lo + ((i + 0.5) / m) * (hi - lo)); return s / m; };
    const ds = Array.from({ length: 41 }, (_, i) => (i / 40) * dMax);
    const h = 1e-3;
    const slope = [];
    for (let x = -1; x <= 1 + dMax + 1e-9; x += h) slope.push([x, Math.abs(g(x + h) - g(x)) / h]);
    const Lip = (d) => slope.filter(([x]) => x <= 1 + d).reduce((m, [, s]) => Math.max(m, s), 0);
    const RP = risk(-1, 1);
    return { ds, RQ: ds.map((d) => risk(-1 + d, 1 + d)), bound: ds.map((d) => RP + Lip(d) * d), RP, Lip };
  }

  function mount(el) {
    const [cF, cR] = el.querySelectorAll("canvas");
    const out = el.querySelector(".lp-readout");
    const pts = data(4);
    const grid = Array.from({ length: 301 }, (_, i) => -1.2 + (i / 300) * 3.4);
    LP.bind(el, () => {
      const deg = +el.querySelector("#sh-deg").value;
      const d = +el.querySelector("#sh-d").value;
      const fh = fit(pts, deg);
      const A = analyse(fh, 1);
      const P = LP.plot(cF, { xlim: [-1.2, 2.2], ylim: [-2, 2], xlabel: "x", ylabel: "y", aspect: 0.45 });
      P.ctx.fillStyle = "rgba(42,111,176,0.08)";
      P.ctx.fillRect(P.X(-1), P.Y(2), P.X(1) - P.X(-1), P.Y(-2) - P.Y(2));
      P.ctx.fillStyle = "rgba(217,130,43,0.12)";
      P.ctx.fillRect(P.X(-1 + d), P.Y(2), P.X(1 + d) - P.X(-1 + d), P.Y(-2) - P.Y(2));
      P.line(grid, grid.map(f), "ink", 1.5, [4, 3])
        .line(grid, grid.map(fh), "purple", 2.5)
        .points(pts.map((p) => p.x), pts.map((p) => p.y), "ink", 3)
        .legend([["true f", "ink", [4, 3]], [`degree-${deg} fit`, "purple"], ["train range P", "rgba(42,111,176,0.4)"], ["test range Q", "rgba(217,130,43,0.6)"]], "left");
      const lg = (v) => Math.log10(v);
      const i = Math.round(d * 40);
      LP.plot(cR, { xlim: [0, 1], ylim: [-2, 3], xlabel: "shift d = W₁(P, Q)", ylabel: "log₁₀ risk", aspect: 0.4 })
        .line(A.ds, A.RQ.map(lg), "orange", 2.5)
        .line(A.ds, A.bound.map(lg), "orange", 1.5, [5, 4])
        .marker(A.ds[i], lg(A.RQ[i]), "orange", 7)
        .hline(lg(SIGMA * SIGMA), "grey", [2, 3])
        .legend([["test risk R_Q", "orange"], ["bound R_P + L·d", "orange", [5, 4]], ["noise floor σ²", "grey", [2, 3]]], "left");
      out.textContent = `Degree ${deg}: risk on P ${A.RP.toFixed(3)}; risk on Q at d = ${d.toFixed(2)} is ${A.RQ[i].toFixed(3)}; ` +
        `Lipschitz constant of the pointwise risk on [−1, ${(1 + d).toFixed(2)}] is L = ${A.Lip(d).toFixed(2)}.`;
    });
  }

  const api = { fit, data, analyse };
  if (typeof document !== "undefined") document.querySelectorAll(".lp-shift").forEach(mount);
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
