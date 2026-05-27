# Pragmatic Sequence Experiment Policy

## Summary

`strict_main_timeseries` remains unavailable because fewer than 2 human subjects have approved original second-level timestamps. `user01` is approved, but `user02` and `user03` only provide minute-level timestamps, so their reconstructed timestamps cannot be defended as true 2-second wall-clock recovery.

To keep the project moving without weakening the strict policy, this repository adds a separate `pragmatic_sequence_loso` mode.

## Why Pragmatic Sequence LOSO Exists

- `user02` and `user03` still contain ordered pressure sequences with posture labels.
- These files can support fixed-length sample-count windows.
- They cannot support defensible real-time `20/30/40-second` claims because the original timestamps do not include seconds.

## Included And Excluded Data

Included in `pragmatic_sequence_loso`:

- `user01`
- `user02` except explicitly excluded files
- `user03` except explicitly excluded files

Excluded from `pragmatic_sequence_loso`:

- `user2_20251008_log.csv`
- `user3_20251009_log.csv`
- `user3_20251010_log.csv`
- `user3_20251011_log.csv`
- `user3_20251012_log.csv`
- `mrs_park` because it remains 5-channel auxiliary/domain-shift data

## Interpretation Rule

- `user01` windows can still be interpreted as real-time windows because approved second-level timestamps exist.
- `user02` and `user03` windows in this mode must be interpreted as row-order-preserving fixed-length pressure sequence windows.
- For `user02` and `user03`, `w20`, `w30`, `w40` are nominal window labels tied to the current processed pipeline, not guaranteed elapsed-time windows.

## Required Warning Wording

All pragmatic split outputs should carry this warning:

`User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.`

## Reporting Guidance

- Do not describe pragmatic results as validated main time-series LOSO results.
- Do not say `20-second/30-second/40-second windows` without qualification for `user02` and `user03`.
- Preferred wording: `fixed-length pressure sequence windows` or `nominal windows`.
- Any results from this mode must mention the timestamp limitation explicitly.
