# Engineering note: the estimator against a real attack

## (a) How close was `lattice-estimator` to the real block sizes?

`LWE.primal_usvp` returned `beta = 40` for all six instances. The attack needed `3, 7, 17, 19, 15, 23`.

The 40 is a floor, not an answer. In the GSA branch of `primal_usvp` the search over block sizes starts at 40 (`estimator/lwe_primal.py:245-252`, at commit `6876cd0`), so the function cannot return less. Its output here only means "40 or less", and that is true for all six. The tool is made for real scheme sizes, where its cost model (`RC.MATZOV` by default) describes sieving. Our instances are far below that range, so it says nothing useful there.

Part of the gap is our own choice, not the estimator's. It picks `d` together with its `beta`, and returned `d = 83 .. 175`. We ran at `m_sub = 3n`, so `d = 121 .. 196`. To compare at the same dimension we also ran the attack at the estimator's `d` ([`results/attack_at_estimator_d/`](results/attack_at_estimator_d)): there the measured block sizes are `23, 22, 17, 25, 29, 21`. So the reported 40 is 1.4 to 2.4 times the block size really needed at its own `d`. Using more samples explains most of the rest: at `m_sub = 3n` four instances get easier (`I1`, `I2`, `I4`, `I5`), `I3` stays at 17, and `I6` even goes up from 21 to 23.

So the required `beta` is not a property of the instance alone. It also depends on how many samples you embed, and with `m = n^2` available there is a lot of choice.

For an engineer: use `lattice-estimator` to choose parameters for a real scheme. Do not use it to guess how long a small lab instance will take. Measure that instead.

## (b) Can we put `n = 512` into the empirical model?

No.

The model is `beta = 5.930 * n/ln(q/sigma) - 37.831`. It was fitted on five points whose `x = n/ln(q/sigma)` lies between 7.24 and 9.65. ML-KEM-512 has `n = 512`, `q = 3329` and a centred binomial error with standard deviation 1.2247, so `x = 64.75`: 6.7 times the largest `x` we fitted. The model gives `beta = 346`, against the estimator's `beta = 406, d = 998, ~2^143.8` operations. The 15% gap looks good, but it is luck. Four reasons not to trust the number:

1. Different secret. Our secret is uniform mod `q`. Kyber's secret is small. A small secret changes the attack, so the estimator also puts the secret into the lattice and uses `d = 998`. Our embedding never does that.
2. Different number of samples. We have `m = n^2` and picked `m_sub = 3n`. That choice alone changed `beta` by a factor of 2 to 9. Kyber gives `m = n = 512`, so there is no such choice.
3. The fit is noisy. Its residuals have an rms of 3.46 on the five points it was fitted on. Repeating the six instances with two more seeds gives a spread of 4 to 14 block sizes, so one measurement is only good to about `+-5`, and to `+-7` on `I4`. An error in the slope grows with `x`, and `x` is 6.7 times larger for Kyber than anywhere we fitted.
4. Wrong size range. The block size needed follows from a condition on `delta(beta)`, the quality factor of BKZ. The usual formula for `delta(beta)` only holds for `beta` above about 50, and every point we fitted is below 25. The line we drew describes behaviour that does not continue up to `beta ~ 400`.

Kyber is module-LWE, so its matrix is structured, while ours is uniform.

Use the model only where it was fitted: `n` from 40 to 65, uniform secret, many samples. For ML-KEM-512 use `lattice-estimator`.
