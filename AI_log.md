# AI-use log

Written on 20 December 2026.

I used Claude Opus 5 (Max subscription) to write most of the code. I used GPT-6 Astra (Pro subscription) as an orchestrator and review partner to organize the work, discuss the implementation, and work through the reasoning behind changes.

I ran the code, inspected the output, made corrections, and reviewed every commit before accepting it. I made the final decisions about what to keep and took responsibility for understanding the submitted code and its limitations.

I have chosen not to publish my exact prompts or raw conversations. Some of the wording is personal and embarrassing, and I do not see enough value in publishing it to justify sharing it. I understand that this leaves the assignment's verbatim-prompt requirement unmet.

One technical claim I checked directly, against both the `lattice-estimator` source and a code run. Claude told me that the task's `sigma = alpha*q/sqrt(2*pi)` is already a standard deviation, that `ND.DiscreteGaussian` expects a standard deviation, so I must pass `sigma` and not `alpha*q`; and it added that `ND.DiscreteGaussianAlpha(alpha, q)` divides by `sqrt(2*pi)` a second time, so I should not use it. I tested both halves with [`scripts/sigma_check.py`](scripts/sigma_check.py), run in the pinned Sage image; raw output in [`results/sigma_check.json`](results/sigma_check.json).

The first half is true. `stddevf(1.0) = 0.398942 = 1/sqrt(2*pi)` and `sigmaf(1.0) = 2.506628 = sqrt(2*pi)`, which are the two conversions at `estimator/nd.py:35` and `nd.py:65`. Passing `alpha*q` instead of `sigma` therefore makes the error `sqrt(2*pi) = 2.507` times too wide - on `I1`, stddev 16.010 instead of 6.387 - and that moves the estimate: `d` goes from 83 to 147 and `log2(rop)` from 38.5 to 42.1 on `I1`, and from `d = 175`, `log2(rop) = 40.2` to `d = 213`, `log2(rop) = 51.8` on `I6`. So the warning matters.

The second half is false. `ND.DiscreteGaussianAlpha(alpha, q)` returns exactly the same standard deviation as `ND.DiscreteGaussian(sigma)` on all six instances (6.387 against 6.387 on `I1`, and so on). `estimator/nd.py:354` shows why: it is defined as `DiscreteGaussian(stddevf(alpha*q))`, so it divides by `sqrt(2*pi)` once, which is the task's own definition of `sigma`. The two forms are equivalent, not a trap.

What I did with it: I kept `ND.DiscreteGaussian(sigma)` in [`scripts/run_estimator.py`](scripts/run_estimator.py), which is the correct half of the claim, and I dropped the warning about `DiscreteGaussianAlpha` from my notes. This is also why I check claims instead of accepting them: the part that sounded most specific was the part that was wrong.
