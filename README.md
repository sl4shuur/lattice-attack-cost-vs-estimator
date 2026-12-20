# BONUS ASSIGNMENT: "How Hard Is a Lattice Key in Practice?"

**Question:** Do textbook lattice security estimates (`lattice-estimator`) match what a real BKZ attack actually requires on concrete LWE instances, and what happens when you try to extrapolate from small dimensions to real post-quantum parameters?

**Environment and tools:**
Because `lattice-estimator` requires SageMath and `fpylll` is pre-installed inside it, the fastest setup is the official SageMath Docker image with a mounted working folder (so your files persist when the container stops):

```bash
docker run -it --rm -p 8888:8888 -v "$(pwd):/home/sage/work" sagemath/sagemath sage-jupyter
```

Alternatively, use WSL2/Linux with SageMath or CoCalc. Clone `https://github.com/malb/lattice-estimator` into your working directory.

**Fixed instances:**
Generate six search-LWE instances following the TU Darmstadt LWE Challenge convention:

- $q = \text{next\_prime}(n^2)$, $m = n^2$ samples, uniform $A \in \mathbb{Z}_q^{m \times n}$ and secret $s \in \mathbb{Z}_q^n$;
- rounded Gaussian error $e$ with standard deviation $\sigma = \alpha q / \sqrt{2\pi}$;
- $b = (A s + e) \bmod q$.

Use a single personal integer `seed` (for example, the last four digits of your student ID) and record it in your code and README. Use these exact six parameter sets:

- **Calibration set (5 instances):**
  - `I1`: $n = 40,\ \alpha = 0.010\ (q = 1601,\ \sigma \approx 6.39)$
  - `I2`: $n = 40,\ \alpha = 0.015\ (q = 1601,\ \sigma \approx 9.58)$
  - `I3`: $n = 45,\ \alpha = 0.012\ (q = 2027,\ \sigma \approx 9.70)$
  - `I4`: $n = 50,\ \alpha = 0.010\ (q = 2503,\ \sigma \approx 9.99)$
  - `I5`: $n = 60,\ \alpha = 0.005\ (q = 3607,\ \sigma \approx 7.19)$
- **Hold-out self-test (1 instance):**
  - `I6`: $n = 65,\ \alpha = 0.005\ (q = 4229,\ \sigma \approx 8.44)$

**What you build:**

1. **Verified primal attack (`I1`–`I5`).** A script or notebook using `fpylll` (Kannan's embedding with embedding factor $\tau = \text{round}(\sigma)$, LLL followed by progressive BKZ using `fpylll`'s `BKZ.DEFAULT_STRATEGY` loaded via `load_strategies_json`) that recovers the secret $s$ on `I1`–`I5`. You may choose how many samples $m_{\text{sub}} \le m$ to embed, but you must verify each recovered candidate against **all $m$ samples** by checking the centered residual $e = (b - A s) \bmod^{\pm} q$ (report $\|e\|_2$, $\sigma\sqrt{m}$, and $\|e\|_\infty$). Record the smallest successful block size $\beta$ ($\beta = 2$ for LLL), $m_{\text{sub}}$, and wall-clock time for each instance.
2. **Comparison with `lattice-estimator` and empirical fit.** Run `LWE.primal_usvp` from `lattice-estimator` on `I1`–`I5` using `ND.UniformMod(q)` for the secret and `ND.DiscreteGaussian(sigma)` with `sigma = alpha * q / sqrt(2*pi)` for the error (do not double-divide by $\sqrt{2\pi}$). Fit a simple empirical model on `I1`–`I5` (using at most 2–3 parameters, e.g., in terms of $n$ and $\alpha$ or $n / \log(q/\sigma)$) that predicts the required block size $\beta$.
3. **Hold-out self-test (`I6`).** Before running the attack on `I6`, save your empirical model's predicted $\beta$ and `lattice-estimator`'s predicted $\beta$ for `I6` into `I6_forecast.md` and commit it. Then run your attack on `I6`, verify the recovered secret on all $m$ samples, and present a summary table and plot comparing empirical forecast, `lattice-estimator`, and actual observed $\beta$ across all six instances.
4. **Short engineering note (half to one page, Markdown or PDF).** Run `lattice-estimator` on `schemes.Kyber512` (ML-KEM-512) — do not attempt to attack it. Write a concise note for a software engineer explaining: (a) how closely `lattice-estimator` tracked your actual `fpylll` block sizes on `I1`–`I6`; and (b) whether plugging $n = 512$ into your empirical model gives a reliable estimate for ML-KEM-512, and why or why not.
5. **YOUR OWN FORECAST — AT THE END.** After you have finished all runs, plots, and your analysis, write in your own words a short forecast (6–8 lines, with brief reasoning) for two LWE instances that you did **not** attack or run through `lattice-estimator` in this assignment (do not attack or run `lattice-estimator` on `T1` or `T2`):
   - `T1`: $n = 80,\ \alpha = 0.005\ (q = 6421)$ — expected minimum BKZ block size $\beta$ and rough runtime regime on a standard laptop (seconds, minutes, hours, days, or infeasible);
   - `T2`: $n = 80,\ \alpha = 0.015\ (q = 6421)$ — expected $\beta$ and rough runtime regime;
   - Whether `lattice-estimator` (`primal_usvp`) will overestimate or underestimate the empirical `fpylll` block size $\beta$ at $n = 80$, and what main technical factor will affect a naive extrapolation to ML-KEM-512.

   Save this as `MY_FORECAST.md` and **commit it to your repository as your final step**.
