// Section 5: staying able to learn.
// (a) Tracking a mean that jumps at t = 200. A Bayesian learner that assumes the mean never changes
//     (running average, step 1/t) against a Kalman filter that assumes it drifts with variance q per step.
// (b) A small ReLU network trained on 150 memorisation tasks in a row; data from
//     code/learner-properties/plasticity.py.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);
  const T = 400, JUMP = 200, SIZE = 2, NOISE = 1;

  function track(q, seed) {
    const R = LP.rng(seed);
    const truth = [], ys = [], avg = [], kal = [], gain = [];
    let a = 0, m = 0, P = 100;
    for (let t = 1; t <= T; t++) {
      const mu = t > JUMP ? SIZE : 0;
      const y = mu + NOISE * R.normal();
      a += (y - a) / t;
      P += q;
      const K = P / (P + NOISE * NOISE);
      m += K * (y - m);
      P *= 1 - K;
      truth.push(mu); ys.push(y); avg.push(a); kal.push(m); gain.push(K);
    }
    return { truth, ys, avg, kal, gain };
  }

  const mse = (est, truth, lo, hi) => {
    let s = 0;
    for (let i = lo; i < hi; i++) s += (est[i] - truth[i]) ** 2;
    return s / (hi - lo);
  };

  function mountTrack(el) {
    const canvas = el.querySelector("canvas");
    const out = el.querySelector(".lp-readout");
    const xs = Array.from({ length: T }, (_, i) => i + 1);
    LP.bind(el, () => {
      const q = Math.pow(10, +el.querySelector("#pl-q").value);
      // average the error over 200 runs; draw one
      let e = [0, 0, 0, 0];
      for (let s = 0; s < 200; s++) {
        const r = track(q, 100 + s);
        e[0] += mse(r.avg, r.truth, 50, JUMP) / 200; e[1] += mse(r.kal, r.truth, 50, JUMP) / 200;
        e[2] += mse(r.avg, r.truth, JUMP, T) / 200; e[3] += mse(r.kal, r.truth, JUMP, T) / 200;
      }
      const r = track(q, 3);
      LP.plot(canvas, { xlim: [0, T], ylim: [-1.5, 3.5], xlabel: "time step t", ylabel: "estimate of the mean", aspect: 0.45 })
        .points(xs, r.ys, "light", 2)
        .line(xs, r.truth, "ink", 1.5, [4, 3])
        .line(xs, r.avg, "blue", 2.5)
        .line(xs, r.kal, "orange", 2.5)
        .legend([["true mean", "ink", [4, 3]], ["running average (assumes no change)", "blue"], ["Kalman filter (assumes drift q)", "orange"]], "left");
      out.textContent = `Step size at t = ${T}: running average ${(1 / T).toFixed(4)}, Kalman ${r.gain.at(-1).toFixed(4)}. ` +
        `Mean squared error over 200 runs, steps 50–200 (no change yet): ${e[0].toFixed(3)} vs ${e[1].toFixed(3)}; ` +
        `steps 200–400 (after the jump): ${e[2].toFixed(3)} vs ${e[3].toFixed(3)}.`;
    });
  }

  function mountNet(el) {
    const [cL, cD] = el.querySelectorAll("canvas");
    const out = el.querySelector(".lp-readout");
    fetch(el.dataset.src).then((r) => r.json()).then((d) => {
      const methods = [["continue", "red", "keep training"], ["shrink_perturb", "green", "shrink & perturb"], ["reset", "grey", "fresh network per task"]];
      const n = d.config.TASKS, xs = Array.from({ length: n }, (_, i) => i + 1);
      const stat = (runs, key) => {
        const mean = xs.map((_, t) => runs.reduce((s, r) => s + r[key][t], 0) / runs.length);
        const lo = xs.map((_, t) => Math.min(...runs.map((r) => r[key][t])));
        const hi = xs.map((_, t) => Math.max(...runs.map((r) => r[key][t])));
        return { mean, lo, hi };
      };
      const draw = () => {
        const PL = LP.plot(cL, { xlim: [1, n], ylim: [0, 1.1], xlabel: "task", ylabel: "loss at end of task", aspect: 0.4 });
        const PD = LP.plot(cD, { xlim: [1, n], ylim: [0, 0.7], xlabel: "task", ylabel: "dead units", aspect: 0.3 });
        methods.forEach(([k, c]) => {
          const L = stat(d[k], "loss"), D = stat(d[k], "dead");
          PL.band(xs, L.lo, L.hi, c, 0.15).line(xs, L.mean, c, 2);
          PD.band(xs, D.lo, D.hi, c, 0.15).line(xs, D.mean, c, 2);
        });
        PL.legend(methods.map(([, c, l]) => [l, c]), "left");
      };
      draw();
      if (typeof window !== "undefined") window.addEventListener("resize", draw);
      const last = (k, key) => d[k].reduce((s, r) => s + r[key].slice(-10).reduce((a, b) => a + b, 0) / 10, 0) / d[k].length;
      const first = (k) => d[k].reduce((s, r) => s + r.loss.slice(0, 10).reduce((a, b) => a + b, 0) / 10, 0) / d[k].length;
      out.textContent = `Loss at the end of a task, averaged over the first 10 tasks → the last 10 (${d.config.SEEDS} seeds): ` +
        `keep training ${first("continue").toFixed(3)} → ${last("continue", "loss").toFixed(3)}, ` +
        `shrink & perturb ${first("shrink_perturb").toFixed(3)} → ${last("shrink_perturb", "loss").toFixed(3)}, ` +
        `fresh network ${first("reset").toFixed(3)} → ${last("reset", "loss").toFixed(3)}. ` +
        `Predicting zero scores about 1.`;
    });
  }

  const api = { track };
  if (typeof document !== "undefined") {
    document.querySelectorAll(".lp-track").forEach(mountTrack);
    document.querySelectorAll(".lp-net").forEach(mountNet);
  }
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
