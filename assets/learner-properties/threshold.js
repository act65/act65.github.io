// Section 2: one confident label among many noisy ones.
// Hypotheses: thresholds theta in [0, 1]; the true label of x is 1 if x > theta.
// A crowd of labels, each flipped with probability eps_crowd, plus one extra label at x_s,
// flipped with probability eps_s. Exact Bayesian posterior on a grid, uniform prior.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);
  const THETA_TRUE = 0.6;
  const G = 600;
  const grid = Array.from({ length: G }, (_, i) => (i + 0.5) / G);

  function crowd(n, eps, seed) {
    const R = LP.rng(seed);
    return Array.from({ length: n }, () => {
      const x = R.u();
      const y = (x > THETA_TRUE ? 1 : 0) ^ (R.u() < eps ? 1 : 0);
      return { x, y, eps };
    });
  }

  // log posterior (unnormalised) over the grid, then normalised to a density
  function posterior(points) {
    const lp = grid.map((th) => points.reduce((s, p) => {
      const agree = (p.x > th ? 1 : 0) === p.y;
      return s + Math.log(agree ? 1 - p.eps : p.eps);
    }, 0));
    const mx = Math.max(...lp);
    const w = lp.map((v) => Math.exp(v - mx));
    const Z = w.reduce((a, b) => a + b, 0) / G;
    return w.map((v) => v / Z);
  }

  function mount(el) {
    const [cData, cPost] = el.querySelectorAll("canvas");
    const out = el.querySelector(".lp-readout");
    let seed = 11;
    el.querySelector("#th-new").addEventListener("click", () => { seed++; draw(); });
    const draw = () => {
      const n = +el.querySelector("#th-n").value;
      const epsC = +el.querySelector("#th-epsc").value;
      const xs = +el.querySelector("#th-xs").value;
      const epsS = Math.pow(10, +el.querySelector("#th-epss").value);
      const pts = crowd(n, epsC, seed);
      const special = { x: xs, y: xs > THETA_TRUE ? 1 : 0, eps: epsS };
      const p0 = posterior(pts), p1 = posterior(pts.concat([special]));
      const ymax = 1.08 * Math.max(...p0, ...p1);

      const top = LP.plot(cData, { xlim: [0, 1], ylim: [-0.5, 1.5], height: 90, yticks: 1, margin: { b: 20 } });
      top.ctx.fillStyle = LP.COLORS.ink; top.ctx.textAlign = "left";
      top.points(pts.filter((p) => p.y === 1).map((p) => p.x), pts.filter((p) => p.y === 1).map(() => 1), "grey", 4, 0.8)
        .points(pts.filter((p) => p.y === 0).map((p) => p.x), pts.filter((p) => p.y === 0).map(() => 0), "grey", 4, 0.8)
        .marker(special.x, special.y, "red", 9, "star")
        .vline(THETA_TRUE, "green", [4, 3], 1.5);
      top.ctx.fillText("label 1", top.X(0) + 4, top.Y(1.3));
      top.ctx.fillText("label 0", top.X(0) + 4, top.Y(0.3));

      LP.plot(cPost, { xlim: [0, 1], ylim: [0, ymax], xlabel: "threshold θ", ylabel: "posterior density", aspect: 0.4 })
        .line(grid, p0, "grey", 2, [5, 4])
        .line(grid, p1, "blue", 2.5)
        .vline(THETA_TRUE, "green", [4, 3], 1.5)
        .vline(special.x, "red", [2, 3], 1.5)
        .legend([["crowd only", "grey", [5, 4]], ["crowd + one label ★", "blue"], ["true θ", "green", [4, 3]]], "left");

      const ev = Math.log((1 - epsS) / epsS), evC = Math.log((1 - epsC) / epsC);
      out.textContent = `The starred label carries log((1−ε)/ε) = ${ev.toFixed(2)} nats of evidence about which side of x★ the threshold is on; ` +
        `each crowd label carries ${evC.toFixed(2)}. One ★ is worth about ${(ev / evC).toFixed(1)} crowd labels.`;
    };
    LP.bind(el, draw);
  }

  const api = { posterior, crowd, grid };
  if (typeof document !== "undefined") document.querySelectorAll(".lp-threshold").forEach(mount);
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
