# Summary

Empirical model fitted on I1-I5: beta = 6.963 * n/ln(q/sigma) -31.940

## Block size

| inst | n | alpha | m_sub | d | model beta | estimator beta | observed beta | time (s) |
|---|---|---|---|---|---|---|---|---|
| I1 | 40 | 0.010 | 82 | 83 | 18.5 | 40 | 18 | 0.8 |
| I2 | 40 | 0.015 | 99 | 100 | 22.5 | 40 | 22 | 1.3 |
| I3 | 45 | 0.012 | 114 | 115 | 26.7 | 40 | 24 | 2.2 |
| I4 | 50 | 0.010 | 132 | 133 | 31.1 | 40 | 40 | 6.3 |
| I5 | 60 | 0.005 | 137 | 138 | 35.3 | 40 | 30 | 5.2 |

## Verification on all m samples

| inst | m | ||e||_2 | sigma*sqrt(m) | ||e||_inf | secret matches |
|---|---|---|---|---|---|
| I1 | 1600 | 257.1 | 255.5 | 24 | yes |
| I2 | 1600 | 389.4 | 383.2 | 32 | yes |
| I3 | 2025 | 434.7 | 436.7 | 38 | yes |
| I4 | 2500 | 493.4 | 499.3 | 45 | yes |
| I5 | 3600 | 432.2 | 431.7 | 28 | yes |
