// Section 1: free samples of the best arm, fed to UCB and to Thompson Sampling.
// Two Bernoulli arms, means (0.5 + gap, 0.5). Every round the learner is handed `extra`
// free samples of the better arm before it chooses. mode "naive" adds them to the counts
// on arrival; mode "meta" is Algorithm 1 of Krishnamurthy (NeurIPS 2026): buffer them, and
// hand one over only when the learner asks for that arm and that arm has not consumed more
// free samples than any other arm.
(function (root) {
  const LP = root.LP || (typeof require !== "undefined" ? require("./plot.js") : null);

  function choose(alg, n, S, t, R) {
    if (alg === "ucb") {
      let best = -1, bi = 0;
      for (let i = 0; i < 2; i++) {
        const v = n[i] === 0 ? Infinity : S[i] / n[i] + Math.sqrt((2 * Math.log(Math.max(t, 1))) / n[i]);
        if (v > best) { best = v; bi = i; }
      }
      return bi;
    }
    const a = R.beta(1 + S[0], 1 + n[0] - S[0]), b = R.beta(1 + S[1], 1 + n[1] - S[1]);
    return a >= b ? 0 : 1;
  }

  // Returns mean cumulative regret at each round and the standard error at the end.
  function simulate({ alg, mode, gap, extra, T, seeds, seed }) {
    const mu = [0.5 + gap, 0.5];
    const R = LP.rng(seed || 1);
    const mean = new Float64Array(T);
    const finals = [];
    for (let s = 0; s < seeds; s++) {
      const n = [0, 0], S = [0, 0];
      const buf = [0, 0], bufOnes = [0, 0], c = [0, 0];
      let h = 0, reg = 0;
      for (let t = 1; t <= T; t++) {
        let ones = 0;
        for (let k = 0; k < extra; k++) ones += R.u() < mu[0] ? 1 : 0;
        if (mode === "naive") { n[0] += extra; S[0] += ones; }
        else if (mode === "meta") { buf[0] += extra; bufOnes[0] += ones; }
        let a = choose(alg, n, S, mode === "meta" ? h + 1 : t, R);
        if (mode === "meta") {
          while (buf[a] > 0 && c[a] <= Math.min(c[0], c[1])) {
            const v = R.u() < bufOnes[a] / buf[a] ? 1 : 0;
            buf[a]--; bufOnes[a] -= v; n[a]++; S[a] += v; c[a]++; h++;
            a = choose(alg, n, S, h + 1, R);
          }
        }
        const r = R.u() < mu[a] ? 1 : 0;
        n[a]++; S[a] += r; h++;
        reg += a === 0 ? 0 : gap;
        mean[t - 1] += reg / seeds;
      }
      finals.push(reg);
    }
    const m = finals.reduce((a, b) => a + b, 0) / seeds;
    const sd = Math.sqrt(finals.reduce((a, b) => a + (b - m) * (b - m), 0) / (seeds - 1));
    return { mean: Array.from(mean), final: m, se: sd / Math.sqrt(seeds) };
  }

  function mount(el) {
    const canvas = el.querySelector("canvas");
    const out = el.querySelector(".lp-readout");
    const T = 1500, seeds = 150;
    const xs = Array.from({ length: T }, (_, i) => i + 1);
    const cache = {};
    const get = (alg, mode, gap, extra) => {
      const key = [alg, mode, gap, extra].join();
      if (!cache[key]) cache[key] = simulate({ alg, mode, gap, extra, T, seeds, seed: 7 });
      return cache[key];
    };
    LP.bind(el, () => {
      const extra = +el.querySelector("#bd-extra").value;
      const gap = +el.querySelector("#bd-gap").value;
      const meta = el.querySelector("#bd-meta").checked;
      const ucb0 = get("ucb", "naive", gap, 0), ts0 = get("ts", "naive", gap, 0);
      const ucb = get("ucb", meta ? "meta" : "naive", gap, extra), ts = get("ts", meta ? "meta" : "naive", gap, extra);
      const ymax = 1.1 * Math.max(ucb0.final, ucb.final, ts0.final, ts.final, 1);
      LP.plot(canvas, { xlim: [0, T], ylim: [0, ymax], xlabel: "round", ylabel: "regret", aspect: 0.5 })
        .line(xs, ucb0.mean, "blue", 1.5, [5, 4])
        .line(xs, ts0.mean, "orange", 1.5, [5, 4])
        .line(xs, ucb.mean, "blue", 2.5)
        .line(xs, ts.mean, "orange", 2.5)
        .legend([
          ["UCB, no free samples", "blue", [5, 4]],
          [`UCB, ${extra} free/round${meta ? " via META" : ""}`, "blue"],
          ["TS, no free samples", "orange", [5, 4]],
          [`TS, ${extra} free/round${meta ? " via META" : ""}`, "orange"],
        ], "left");
      const f = (r) => `${r.final.toFixed(1)} ± ${(2 * r.se).toFixed(1)}`;
      out.textContent = `Regret at round ${T} (mean ± 2 s.e., ${seeds} runs): ` +
        `UCB ${f(ucb0)} → ${f(ucb)};  TS ${f(ts0)} → ${f(ts)}.`;
    });
  }

  const api = { simulate };
  if (typeof document !== "undefined") document.querySelectorAll(".lp-bandit").forEach(mount);
  if (typeof module !== "undefined") module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
