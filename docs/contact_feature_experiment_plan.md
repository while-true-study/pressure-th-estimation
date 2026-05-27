# Contact Feature Experiment Plan

## Scope

- No contact model training is run in this step.
- The next experiment should stay under the frozen baseline policy:
  - `experiment_mode=baseline_replication_split`
  - `target_normalization=true`
  - `sampling.strategy=subject_balanced`
  - `sampling.alpha=0.5`
  - `model.family=tcn`

## Experiment Groups

- A. Raw-only
- B. Raw + Movement
- C. Raw + Contact
- D. Raw + Movement + Contact

## Representative Settings

Primary:
- `w40 + movement v5d`

Secondary:
- `w30 + movement v5c`
- `w20 + movement v5c`

For each representative setting, compare:
- raw
- raw + movement
- raw + contact
- raw + movement + contact

## Metrics

- `MAE_T`
- `MAE_H`
- `MAE_mean`
- `RMSE_T`
- `RMSE_H`
- `RMSE_mean`
- `macro_MAE_mean`
- per-subject humidity bias

## Success Criteria

- `Raw + Movement + Contact` improves over `Raw + Movement` in `MAE_mean` or `macro_MAE_mean`.
- `Raw + Contact` improves over `Raw`, or at least reduces subject-level humidity bias.
- If contact hurts micro but improves macro, report it as a robustness-oriented improvement rather than an overall accuracy improvement.

## Execution Order

1. `w40 v5d`: raw vs raw+movement vs raw+contact vs raw+movement+contact
2. `w30 v5c`: same four-way comparison
3. `w20 v5c`: same four-way comparison

## Reporting Guidance

- Treat `w40 v5d` as the main baseline carry-forward condition.
- Treat `w30 v5c` as the macro-robust secondary condition.
- Treat `w20 v5c` as a short-window sensitivity check.
- Keep timestamp limitations explicit for `user02/user03`.
