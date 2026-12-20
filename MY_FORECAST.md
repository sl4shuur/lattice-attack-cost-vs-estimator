# My forecast

Written after all the runs, the plots and the analysis. I did not attack `T1` or `T2`, and I did not run `lattice-estimator` on them. Both have `n = 80` and `q = 6421`, and I assume the protocol used on `I1`-`I6`: `m_sub = 3n = 240`, block size growing by 1.

1. `T1` (`alpha = 0.005`, `sigma = 12.81`): I expect `beta` near 38, inside 30 to 50. My line gives 38.5, and `T1` is only 3 units of `x` past the data I fitted. The interval is wide on purpose: over six seeds the same instance moved by 5 to 20 block sizes.
2. `T1` runtime on a normal laptop: minutes. `I6` took 16 s at `beta = 23` and `d = 196`, and the enumeration cost climbs fast with `beta`.
3. `T2` (`alpha = 0.015`, `sigma = 38.42`): I expect `beta` near 55, inside 44 to 70. At `n = 80` the step from `alpha = 0.005` to `0.015` raises `x` by 2.8, a little more than the step from `n = 65` to `n = 80` raises it.
4. `T2` runtime: tens of minutes up to a few hours, and a cap of `beta = 60` may well be reached with nothing found. This is the one I would leave running overnight, with the cap raised.
5. I expect `primal_usvp` to return a real block size for both, not its floor of 40. On `I1`-`I6` the smallest `beta` its condition allows rises by about 6 to 7 per unit of `x`, and `I6` already sits at 38, so `T1` and `T2`, which are 2.4 and 5.2 units further out, should land near 53 and 71.
6. So I expect it to overestimate both, by roughly 1.4 times. That is the ratio it already shows on `I3`-`I6` and at 19 of the 22 sweep points. The flat 40 in this assignment is an artefact of small instances and should not repeat at `n = 80`.
7. The one way the direction could flip: at `m_sub = 3n` we hand the attack more samples than the estimator assumes. If `T2` is harder than my line says, its number could end up below the measurement instead of above it.
8. For ML-KEM-512 the main technical factor is that my model only sees `n` and `q/sigma`. It has no term for the secret distribution and none for the number of samples. Kyber has a small secret and only `m = n` samples, so the embedding is a different one, and a line fitted where the estimator still reads `delta(beta)` off a measured table says nothing about `beta` near 400.
