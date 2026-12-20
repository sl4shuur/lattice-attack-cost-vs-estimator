# Forecast for I6 (hold-out)

Written and committed **before** the attack on `I6` was run; the commit is tagged `i6-forecast`.

One later edit: `sigma` was printed as 8.4349 instead of 8.4356. The predictions below did not change.

`I6`: `n = 65`, `alpha = 0.005`, `q = 4229`, `m = 4225`, `sigma = 8.4356`, `tau = 8`. The attack will use the same rule as `I1`-`I5`: `m_sub = 3n = 195`, so `d = 196`, block size growing by 1, `beta` capped at 60.

## Prediction 1: empirical model

The model was fitted on `I1`-`I5` only:

```
beta = 5.930 * n/ln(q/sigma) - 37.831
```

For `I6`, `n/ln(q/sigma) = 10.4548`, so:

**predicted beta = 24.2, rounded to 24.**

How sure is this? The fit leaves an rms error of 3.46 on the five calibration points, and the `m_sub` sweep showed that one run moves by about +-5 inside the flat region. A fair interval is therefore **beta = 19 to 29**.

Note that `x = 10.45` for `I6` is outside the fitted range `7.24 .. 9.65`, so this is already a small extrapolation.

## Prediction 2: lattice-estimator

`LWE.primal_usvp` with `Xs = ND.UniformMod(q)` and `Xe = ND.DiscreteGaussian(8.4356)` gives:

**beta = 40, d = 175, log2(rop) = 40.2** (see [`results/estimator.json`](results/estimator.json)).

This 40 is the smallest value `primal_usvp` can return: its GSA search starts at 40 (`estimator/lwe_primal.py:245-252`). So the real estimator prediction for an instance this small is "40 or less".

## Runtime guess

`I5` needed 7.8 s at `d = 181` with `beta = 15`. `I6` is a bit larger and the predicted `beta` is higher, so **tens of seconds** is expected, and a few minutes at worst.
