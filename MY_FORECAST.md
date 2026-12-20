# My forecast

Written after all the runs, the plots and the analysis. I did not attack `T1` or `T2`, and I did not run `lattice-estimator` on them. Both have `n = 80` and `q = 6421`, and I assume the protocol used on `I1`-`I6`: `m_sub = 3n = 240`, block size growing by 1, cap `beta = 60`.

1. `T1` (`alpha = 0.005`, `sigma = 12.81`): I expect `beta` near 38, inside 30 to 50. My line gives 38.5, and `T1` is only 3 units of `x` past the data I fitted. The wide interval is not modesty: over six seeds the same instance moved by 5 to 20 block sizes.
2. `T1` runtime on a normal laptop: minutes. `I6` took 16 s at `beta = 23` and `d = 196`, and the enumeration cost climbs fast with `beta`.
3. `T2` (`alpha = 0.015`, `sigma = 38.42`): I expect `beta` near 55, inside 44 to 70. At `n = 80` the step from `alpha = 0.005` to `0.015` raises `x` by 2.8, a bit more than the step from `n = 65` to `n = 80` raises it.
4. `T2` runtime: tens of minutes up to a few hours, and a cap of `beta = 60` may well be reached with nothing found. This is the one I would leave running overnight, with the cap raised.
5. For `T1` I expect `primal_usvp` to return its floor, `beta = 40`, against my forecast of 38. That is still too high, but only just, and by accident.
6. For `T2` I expect `primal_usvp` to return a real value above 40, close to the measurement and possibly below it. Above `beta` of about 50 its `delta(beta)` formula becomes accurate, and the gain we got from embedding many samples shrinks as the instance gets harder.
7. So at `n = 80` I expect a much smaller gap than on `I1`-`I6`, and on `T2` the estimator may end up too low, because it picks its own best `d` while we keep `m_sub = 3n`.
8. For ML-KEM-512 the main technical factor is that my model only sees `n` and `q/sigma`. It has no term for the secret distribution and none for the number of samples. Kyber has a small secret and only `m = n` samples, so the embedding is a different one, and a line fitted where `beta < 30` says nothing about `beta` near 400.
