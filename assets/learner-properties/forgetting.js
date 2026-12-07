// Section 4: two tasks, one set of weights, trained one after the other.
// Each task constrains one direction of w in R^2: L_k(w) = 1/2 (u_k . (w - w*))^2, so its
// minimisers form a line (the valley), and both valleys cross at w*, which solves both tasks.
// Gradient descent on A, then on B. "EWC" adds 1/2 (w - w_A)^T F_A (w - w_A) while training on B,
// with F_A = u_A u_A^T, the Fisher of task A; for quadratic losses this is the exact Bayesian update.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);
  const WSTAR = [1, 1], W0 = [-0.6, -1.2], LR = 0.9, STEPS_A = 20;
  const dir = (deg) => [Math.cos((deg * Math.PI) / 180), Math.sin((deg * Math.PI) / 180)];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
  const lossOf = (u) => (w) => 0.5 * dot(u, sub(w, WSTAR)) ** 2;

  function run(phi, stepsB, ewc) {
    const uA = dir(100), uB = dir(100 - phi);
    const LA = lossOf(uA), LB = lossOf(uB);
    let w = W0.slice();
    const path = [w], la = [LA(w)], lb = [LB(w)];
    for (let i = 0; i < STEPS_A; i++) {
      const g = dot(uA, sub(w, WSTAR));
      w = [w[0] - LR * g * uA[0], w[1] - LR * g * uA[1]];
      path.push(w); la.push(LA(w)); lb.push(LB(w));
    }
    const wA = w.slice();
    for (let i = 0; i < stepsB; i++) {
      const gB = dot(uB, sub(w, WSTAR));
      let g = [gB * uB[0], gB * uB[1]];
      if (ewc) { const gA = dot(uA, sub(w, wA)); g = [g[0] + gA * uA[0], g[1] + gA * uA[1]]; }
      w = [w[0] - LR * g[0], w[1] - LR * g[1]];
      path.push(w); la.push(LA(w)); lb.push(LB(w));
    }
    return { path, la, lb, uA, uB, wA };
  }

  function valley(P, u, color) {
    const p = [-u[1], u[0]];
    for (const c of [-1, -0.5, 0, 0.5, 1]) {
      const a = [WSTAR[0] + c * u[0] - 6 * p[0], WSTAR[1] + c * u[1] - 6 * p[1]];
      const b = [WSTAR[0] + c * u[0] + 6 * p[0], WSTAR[1] + c * u[1] + 6 * p[1]];
      P.line([a[0], b[0]], [a[1], b[1]], color, c === 0 ? 2 : 1, c === 0 ? [] : [2, 4]);
    }
  }

  function mount(el) {
    const [cW, cL] = el.querySelectorAll("canvas");
    const out = el.querySelector(".lp-readout");
    LP.bind(el, () => {
      const phi = +el.querySelector("#fg-phi").value;
      const k = +el.querySelector("#fg-steps").value;
      const plain = run(phi, k, false), ewc = run(phi, k, true);
      const P = LP.plot(cW, { xlim: [-2, 3], ylim: [-1.6, 3], xlabel: "w₁", ylabel: "w₂", aspect: 0.8 });
      valley(P, plain.uA, "#9bbbd9");
      valley(P, plain.uB, "#e8b98a");
      const pa = plain.path.slice(0, STEPS_A + 1);
      P.line(pa.map((w) => w[0]), pa.map((w) => w[1]), "grey", 2)
        .line(plain.path.slice(STEPS_A).map((w) => w[0]), plain.path.slice(STEPS_A).map((w) => w[1]), "red", 2.5)
        .line(ewc.path.slice(STEPS_A).map((w) => w[0]), ewc.path.slice(STEPS_A).map((w) => w[1]), "green", 2.5, [6, 3])
        .marker(W0[0], W0[1], "ink", 6)
        .marker(WSTAR[0], WSTAR[1], "ink", 9, "star")
        .legend([["task A valley", "#9bbbd9"], ["task B valley", "#e8b98a"], ["training on A", "grey"],
                 ["then on B", "red"], ["then on B + EWC", "green", [6, 3]]], "left");
      const xs = plain.la.map((_, i) => i);
      const ymax = 1.05 * Math.max(...plain.la, ...plain.lb);
      LP.plot(cL, { xlim: [0, STEPS_A + 80], ylim: [0, ymax], xlabel: "gradient step", ylabel: "loss", aspect: 0.45 })
        .vline(STEPS_A, "grey", [3, 3])
        .line(xs, plain.la, "blue", 2.5)
        .line(xs, ewc.la, "green", 2.5, [6, 3])
        .line(xs, plain.lb, "orange", 1.5)
        .legend([["loss on A, plain", "blue"], ["loss on A, EWC", "green", [6, 3]], ["loss on B, plain", "orange"]]);
      out.textContent = `After ${k} steps on B: loss on A is ${plain.la.at(-1).toFixed(3)} with plain gradient descent ` +
        `and ${ewc.la.at(-1).toFixed(3)} with EWC (it was ${plain.la[STEPS_A].toFixed(3)} after training on A).`;
    });
  }

  const api = { run };
  if (typeof document !== "undefined") document.querySelectorAll(".lp-forget").forEach(mount);
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
