# Data Usage Decision Report

## Decision Summary

- `user01` remains `main_timeseries_approved`.
- `user02` remains `pending_manual_check` by default.
- `user03` remains `pending_manual_check` by default.
- `mrs_park` remains `auxiliary_only`.
- Strict main time-series LOSO is currently unavailable because fewer than 2 approved human subjects exist.

## Why User02/User03 Are Not Approved

- Raw CSV files do not contain original second-level timestamps.
- Any 2-second timeline is reconstructed from row order inside minute buckets.
- Reconstruction validation did not classify any `user02` or `user03` file as `safe_reconstruct_2s`.
- Therefore `user02` and `user03` must not be used in strict main time-series experiments at this stage.

## Excluded Files

- `user2_20251008_log.csv`
- `user3_20251009_log.csv`
- `user3_20251010_log.csv`
- `user3_20251011_log.csv`
- `user3_20251012_log.csv`

These files are locked to `excluded_from_main` in code policy.

## Files Requiring Manual Check

- `user2_20251004_log.csv`
- `user2_20251005_log.csv`
- `user2_20251006_log.csv`
- `user2_20251009_log.csv`
- `user2_20251011_log.csv`
- `user2_20251012_log.csv`
- `user3_20251006_log.csv`
- `user3_20251007_log.csv`
- `user3_20251008_log.csv`

These remain `pending_manual_check` and must not silently enter strict main experiments.

## Why User01 Remains Approved

- `user01` raw logs contain original second-level timestamps.
- Existing preprocessing and windowing are based on actual time resolution rather than reconstructed minute buckets.
- `user01` is still the only subject currently approved for strict time-series analysis.

## Why Mrs.Park Remains Auxiliary

- `mrs_park` is a 5-channel dataset and is not shape-compatible with the main 6-channel setup.
- It remains auxiliary/domain-shift material only.

## Data Still Required

- Original second-level timestamp logs for `user02`
- Original second-level timestamp logs for `user03`

Without those logs, strict main time-series LOSO results must not include `user02` or `user03`.

## Training Blocker

- Model training for validated multi-subject time-series experiments is blocked until second-level timestamp exports are received for `user02` and `user03`.
- A compact request package is available in `docs/timestamp_issue_evidence.md` and `docs/evidence/*.csv`.
