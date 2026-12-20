# Engineering note: the estimator against a real attack

## (a) How close was `lattice-estimator` to the real block sizes?

`LWE.primal_usvp` returned `beta = 40` for all six instances. The attack needed `3, 7, 17, 19, 15, 23`.

The 40 is a floor, not an answer. The search over block sizes starts at 40 (`estimator/lwe_primal.py:245-252`), so the function cannot return less. As an upper bound it is correct, but it carries no information here.

The model underneath is still defined below 40. The root-Hermite factors it uses for `beta <= 40` are a measured table taken from real `fpylll` runs (`estimator/reduction.py:59-66`), so the uSVP condition can simply be evaluated there. [`scripts/estimator_min_beta.py`](scripts/estimator_min_beta.py) does that:

| inst | reported by primal_usvp | smallest beta its condition allows | measured at `m_sub = 3n` | measured at the estimator's `d` |
|---|---|---|---|---|
| I1 | 40 | 2 | 3 | 23 |
| I2 | 40 | 20 | 7 | 22 |
| I3 | 40 | 25 | 17 | 17 |
| I4 | 40 | 28 | 19 | 25 |
| I5 | 40 | 25 | 15 | 29 |
| I6 | 40 | 38 | 23 | 21 |

So the model itself is 1.5 to 1.7 times high on `I3`-`I6`, 2.9 times high on `I2`, and slightly low on `I1`. That is a real answer, and it is much closer than the flat 40. The same holds across the 25 dimensions of the `m_sub` sweep: the condition is too high at 19 of the 22 points where both sides give a number, with a median ratio of 1.67. Two things keep it coarse. The table of root-Hermite factors has only eight entries below 40, so the answer lands on its steps. And the estimator chooses its own `d` (83 to 175) while we use `m_sub = 3n` (`d` = 121 to 196), which is worth a factor of 2 to 9 on its own.

Nothing here is a bug. The floor is a design choice: the cost models the estimator reports (`RC.MATZOV` by default) describe sieving, which means nothing at `beta < 40`. The tool answers "how expensive", not "which block size will my laptop need".

For an engineer: use `lattice-estimator` to choose parameters for a real scheme. For a small instance, measure, and if you want a number from the estimator anyway, read its condition directly instead of its reported block size.

## (b) Can we put `n = 512` into the empirical model?

No.

The model is `beta = 5.930 * n/ln(q/sigma) - 37.831`. It was fitted on five points whose `x = n/ln(q/sigma)` lies between 7.24 and 9.65. ML-KEM-512 has `n = 512`, `q = 3329` and a centred binomial error with standard deviation 1.2247, so `x = 64.75`: 6.7 times the largest `x` we fitted. The model gives `beta = 346`, against the estimator's `beta = 406, d = 998, ~2^143.8` operations. The 15% gap looks good, but it is luck. Four reasons not to trust the number:

1. Different secret. Our secret is uniform mod `q`. Kyber's secret is small. A small secret changes the attack, so the estimator also puts the secret into the lattice and uses `d = 998`. Our embedding never does that.
2. Different number of samples. We have `m = n^2` and picked `m_sub = 3n`. That choice alone changed `beta` by a factor of 2 to 9. Kyber gives `m = n = 512`, so there is no such choice.
3. The fit is noisy, and so is the thing it is fitted to. Its residuals have an rms of 3.46 on the five points used. Repeating the six instances over six seeds gives spreads of 5 to 20 block sizes, so one measurement carries a wide error bar. An error in the slope grows with `x`, and `x` is 6.7 times larger for Kyber than anywhere we fitted.
4. Wrong size range. The block size needed follows from a condition on `delta(beta)`, the quality factor of BKZ. The usual formula for `delta(beta)` only holds for `beta` above about 50, and every point we fitted is below 25. The line we drew describes behaviour that does not continue up to `beta ~ 400`.

Kyber is module-LWE, so its matrix is structured, while ours is uniform.

Use the model only where it was fitted: `n` from 40 to 65, uniform secret, many samples. For ML-KEM-512 use `lattice-estimator`.
