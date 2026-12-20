# My forecast

Written after all the runs. I did not attack `T1` or `T2`, and I did not run `lattice-estimator` on them. Both have `n = 80` and `q = 6421`, and I assume the same protocol as `I1`-`I6`: `m_sub = 3n = 240`, block size growing by 1.

1. `T1` (`alpha = 0.005`, `sigma = 12.81`): I expect `beta` near 38, in a range of 32 to 45. My line gives 38.5, and `T1` sits only 3 units of `x` past the data I fitted, so this is a short step outside.
2. `T1` runtime on a normal laptop: minutes. `I6` took 16 s at `beta = 23` and `d = 196`, and enumeration cost rises steeply with `beta`, so I expect a few minutes rather than hours.
3. `T2` (`alpha = 0.015`, `sigma = 38.42`): I expect `beta` near 55, in a range of 45 to 65. The larger `alpha` costs more than the larger `n` does: `x` goes from 12.9 to 15.6.
4. `T2` runtime: tens of minutes up to a few hours, and there is a real chance my cap of `beta = 60` is reached with nothing found. This is the one I would leave running overnight.
5. For `T1` I expect `primal_usvp` to return its floor, `beta = 40`, against a real 38. So it still overestimates, but only just, and almost by accident.
6. For `T2` I expect `primal_usvp` to return a real value above 40 and to land close to the measurement, possibly below it. Above `beta` of about 50 its `delta(beta)` formula starts to be accurate, and the cheap win we got from embedding many samples shrinks as the instance gets harder.
7. So at `n = 80` I expect the overestimate to be much smaller than on `I1`-`I6`, and for `T2` it may turn into an underestimate, because the estimator picks its own optimal `d` while we keep `m_sub = 3n`.
8. For ML-KEM-512 the main technical factor is that my model only sees `n` and `q/sigma`. It has no term for the secret distribution and none for how many samples exist. Kyber has a small secret and only `m = n` samples, so the embedding itself is a different one, and a line fitted where `beta < 25` says nothing about `beta` near 400.
