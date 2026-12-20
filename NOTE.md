# Engineering note: the estimator against a real attack

## (a) How close was `lattice-estimator` to the real block sizes?

Not close on these instances, but for a reason that is easy to state.

`LWE.primal_usvp` returned `beta = 40` for all six instances. The attack needed `3, 7, 17, 19, 15, 23`.

The `40` is a floor, not an answer. In the GSA branch of `primal_usvp` the search over block sizes starts at 40 (`estimator/lwe_primal.py:245-252`), so the function cannot return anything smaller. The honest reading of its output here is "`beta` is at most 40", and that reading is correct: every measured value is below 40. The tool is written for real scheme parameters, where its cost models (sieving, `RC.MATZOV` by default) make sense. Our instances are an order of magnitude smaller, so the estimator simply has no resolution in this range.

A second part of the gap is the embedding dimension, and this one is our choice, not the estimator's fault. The estimator optimises `d` for `beta = 40` and returns `d = 83 .. 175`. When the attack ran at exactly those `d`, the measured block sizes were `18, 22, 24, 40, 30` - much closer to 40. With our rule `m_sub = 3n` (`d = 121 .. 196`) the same instances need only `3 .. 23`. So "the required `beta`" is not a property of the instance alone. It depends on how many samples you embed, and with `m = n^2` samples available there is a lot of room.

What did match: the ordering. Both the estimator's `d` and the measured `beta` grow with `n/ln(q/sigma)`, and nothing we measured contradicts the estimator's bound.

For an engineer: use `lattice-estimator` to pick parameters for a real scheme. Do not use it to guess how long a small lab instance will take - measure that.

## (b) Can we put `n = 512` into the empirical model?

No.

The model is `beta = 5.930 * n/ln(q/sigma) - 37.831`, fitted on five points whose `x = n/ln(q/sigma)` lies between 7.24 and 9.65. ML-KEM-512 has `n = 512`, `q = 3329` and a centred binomial error with standard deviation 1.2247, which gives `x = 64.75`: about 6.7 times outside the fitted range. The model outputs `beta = 346`, against the estimator's `beta = 406, d = 998, ~2^143.8` operations. The 15% gap looks reassuring. It is luck. Four reasons why the number must not be used:

1. **Different secret.** Our secret is uniform mod `q`. Kyber's secret is small. A small secret changes the attack itself, so the estimator embeds the secret as well and works with `d = 998`, which is larger than the number of samples plus one. Our embedding never does that.
2. **Different number of samples.** We have `m = n^2` and freely chose `m_sub = 3n`. That choice alone moved `beta` by a factor of 2 to 5. Kyber gives `m = n = 512`; the freedom is gone.
3. **The fit is noisy.** The residual rms on the calibration set is 3.46, and the `m_sub` sweep shows about `+-5` on a single run. Stretching a straight line 6.7 times past its data multiplies that uncertainty, and the slope is the part that gets multiplied.
4. **Wrong regime.** The block size needed is set by a condition on the root-Hermite factor `delta(beta)`. The usual formula for `delta(beta)` is asymptotic and is only trusted for `beta` above roughly 50. Every point we fitted is below that, so the line describes a regime that does not continue up to `beta ~ 400`. Kyber is also module-LWE, with structured `A`, which our instances do not have.

Use the model only inside the box it was fitted in: `n` from 40 to 65, uniform secret, many samples. For ML-KEM-512, use `lattice-estimator`, and do not attack it.
