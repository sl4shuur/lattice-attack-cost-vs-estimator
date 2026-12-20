# Engineering note: the estimator against a real attack

## (a) How close was `lattice-estimator` to the real block sizes?

`LWE.primal_usvp` returned `beta = 40` for all six instances. The attack needed `3, 7, 17, 19, 15, 23`.

The 40 is a floor, not an answer: the search starts at 40 (`estimator/lwe_primal.py:245-252`), so the function cannot return less. Within the estimator's heuristic model 40 is a valid answer, but it is not a guaranteed upper bound on what a real attack needs.

The model underneath is still defined below 40, because the root-Hermite factors it uses for `beta <= 40` are a table measured with `fpylll` (`estimator/reduction.py:22-68`). [`scripts/estimator_condition.py`](scripts/estimator_condition.py) evaluates the condition there directly:

| inst | reported by primal_usvp | smallest beta its condition allows | measured at `m_sub = 3n` | measured at the estimator's `d` |
|---|---|---|---|---|
| I1 | 40 | 2 | 3 | 23 |
| I2 | 40 | 20 | 7 | 22 |
| I3 | 40 | 25 | 17 | 17 |
| I4 | 40 | 28 | 19 | 25 |
| I5 | 40 | 25 | 15 | 29 |
| I6 | 40 | 38 | 23 | 21 |

On `I3`-`I6` the model asks for 1.5 to 1.7 times the block size the attack needed, on `I2` for 2.9 times, and on `I1` for a little less than it needed. Across the 25 sweep points the picture is the same: too high at 22 of them, median ratio 1.67. So the real answer is "about 1.7 times the block size you need", not the flat 40. The three low points are all `I1`, where the condition returns 2, the bottom of the search range.

Two things keep it coarse. Below 40, `delta(beta)` is a step function with only seven distinct values, so the condition moves in jumps; `beta` itself still enters it through `beta - 1` and `2*beta - d - 1` (`estimator/lwe_primal.py:117-123`), which is why it also returns values such as 24, 33 and 38. And the estimator picks its own `d` (83 to 175) while we use `d = 121 to 196`; that choice alone is worth a factor of 2 to 9.

The rest of the error is close to a constant factor, with scatter I could not explain. None of `d`, `beta`, `beta/d` or `d/n` orders it, and the measured basis profile matches the straight line the condition assumes within a few percent at both ends. Much of it is the single draw per point: at `I2` with `d = 121` the ratio drops from 3.43 to 1.80 on a six-seed mean.

None of this is a bug. The floor is a design choice: the cost model it reports (`RC.MATZOV`) describes sieving, which means nothing at `beta < 40`. The tool answers "how expensive", not "what block size will my laptop need".

For an engineer: use `lattice-estimator` to choose parameters for a real scheme. For a small instance, measure. If you want a number from it anyway, read its condition instead of its reported block size.

## (b) Can we put `n = 512` into the empirical model?

No.

The model is `beta = 5.930 * n/ln(q/sigma) - 37.831`, fitted on five points whose `x` lies between 7.24 and 9.65. ML-KEM-512 has `n = 512`, `q = 3329` and a centred binomial error of standard deviation 1.2247, so `x = 64.75`: 6.7 times the largest `x` we fitted. The model gives `beta = 346`, against the estimator's `beta = 406, d = 998, ~2^143.8` operations. The 15% gap looks good, but it is luck. Four reasons not to trust it:

1. Different secret. Ours is uniform mod `q`, Kyber's is small. A small secret changes the attack, so the estimator puts the secret into the lattice too and uses `d = 998`. Our embedding never does that.
2. Different number of samples. We have `m = n^2` and picked `m_sub = 3n`, a choice worth a factor of 2 to 9 in `beta`. Kyber gives `m = n = 512`, so the choice does not exist.
3. The fit is noisy, and so is what it was fitted to. Its residuals have an rms of 3.46, and repeating the six instances over six seeds gives spreads of 5 to 20 block sizes, the widest of which is one rare run. An error in the slope grows with `x`, and Kyber's `x` is 6.7 times larger than any we fitted.
4. Wrong size range. Below `beta = 40` the estimator reads `delta(beta)` off a measured table; the formula only takes over above that. Every point we fitted sits in the table range, so the line we drew describes behaviour that does not continue to `beta` near 400.

One more difference, outside that list: Kyber is module-LWE, so its matrix is structured and ours is not.

Use the model only where it was fitted: `n` from 40 to 65, uniform secret, many samples. For ML-KEM-512, use `lattice-estimator`.
