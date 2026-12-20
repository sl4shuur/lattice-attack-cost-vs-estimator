# Summary

Empirical model fitted on I1-I5: beta = 5.930 * n/ln(q/sigma) - 37.831

## Block size

| inst | n | alpha | m_sub | d | model beta | estimator beta | observed beta | time (s) |
|---|---|---|---|---|---|---|---|---|
| I1 | 40 | 0.010 | 120 | 121 | 5.1 | 40 | 3 | 0.8 |
| I2 | 40 | 0.015 | 120 | 121 | 8.5 | 40 | 7 | 1.2 |
| I3 | 45 | 0.012 | 135 | 136 | 12.1 | 40 | 17 | 3.4 |
| I4 | 50 | 0.010 | 150 | 151 | 15.8 | 40 | 19 | 5.5 |
| I5 | 60 | 0.005 | 180 | 181 | 19.4 | 40 | 15 | 7.8 |
| I6 | 65 | 0.005 | 195 | 196 | 24.2 | 40 | 23 | 16.1 |

`estimator beta` is 40 everywhere because 40 is the lowest value `primal_usvp` can return.

## Verification on all m samples

| inst | m | L2 norm of e | sigma*sqrt(m) | max abs e_i | secret matches |
|---|---|---|---|---|---|
| I1 | 1600 | 257.1 | 255.5 | 24 | yes |
| I2 | 1600 | 389.4 | 383.2 | 32 | yes |
| I3 | 2025 | 434.7 | 436.7 | 38 | yes |
| I4 | 2500 | 493.4 | 499.3 | 45 | yes |
| I5 | 3600 | 432.2 | 431.7 | 28 | yes |
| I6 | 4225 | 540.6 | 548.3 | 31 | yes |

## Noise between seeds

| inst | runs | min beta | max beta | mean beta | model beta |
|---|---|---|---|---|---|
| I1 | 6 | 2 | 7 | 4.5 | 5.1 |
| I2 | 6 | 7 | 27 | 13.3 | 8.5 |
| I3 | 6 | 11 | 17 | 14.3 | 12.1 |
| I4 | 6 | 15 | 29 | 21.7 | 15.8 |
| I5 | 6 | 15 | 21 | 17.2 | 19.4 |
| I6 | 6 | 22 | 29 | 25.5 | 24.2 |

Rms error of the model: 3.19 against the seed 4729 run, 3.39 against the mean over seeds.
