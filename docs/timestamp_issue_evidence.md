# Timestamp Issue Evidence

## Summary

- User02/User03 are not approved for main time-series experiments because raw CSV timestamps do not include seconds.
- Current minute-bucket row-order reconstruction does not provide defensible original timing for `w20`, `w30`, or `w40` windows.
- Required replacement format: `YYYY-MM-DD HH:MM:SS`
- Model training remains blocked until original second-level timestamp logs for User02/User03 are obtained.

## Evidence Files

- `docs\evidence\user02_timestamp_bucket_summary.csv`
- `docs\evidence\user03_timestamp_bucket_summary.csv`
- `docs\evidence\excluded_files_summary.csv`

## File-Level Evidence

### user02

- `user2_20251004_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 6.0, median 24.0, mean 23.658, max 25.0, std 1.097, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: targetTemperature=27"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-05 8:49", "row_count": 6}]
- `user2_20251005_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 13.0, median 24.0, mean 23.578, max 25.0, std 1.151, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: targetTemperature=27", "[NVS] 저장: autoTempLimit=29"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-06 2:57", "row_count": 17}, {"minute_bucket": "2025-10-06 6:03", "row_count": 13}]
- `user2_20251006_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 1.0, median 24.0, mean 23.573, max 25.0, std 1.606, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: autoTempMinLimit=25"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-07 1:36", "row_count": 4}, {"minute_bucket": "2025-10-07 8:27", "row_count": 1}]
- `user2_20251008_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.957, reconstruction_quality=exclude_from_main, dataset_usage=excluded_from_main
  rows_per_minute=min 12.0, median 24.0, mean 23.499, max 25.0, std 0.907, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Malformed/non-minute timestamp rows remain; reconstruction is not defensible for main experiments.
  problematic_timestamp_examples=["2025-10-09 09"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-09 7:18", "row_count": 12}]
- `user2_20251009_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 12.0, median 24.0, mean 23.885, max 25.0, std 1.036, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=[]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-10 2:00", "row_count": 13}, {"minute_bucket": "2025-10-10 9:50", "row_count": 12}]
- `user2_20251011_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 8.0, median 24.0, mean 23.769, max 25.0, std 0.973, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=[]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-11 23:56", "row_count": 8}, {"minute_bucket": "2025-10-12 10:32", "row_count": 18}]
- `user2_20251012_log.csv`
  timestamp_format_detected=mixed/unknown, duplicate_timestamp_ratio=0.958, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 2.0, median 24.0, mean 23.552, max 25.0, std 1.677, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=[]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-13 0:25", "row_count": 2}, {"minute_bucket": "2025-10-13 4:30", "row_count": 15}, {"minute_bucket": "2025-10-13 7:10", "row_count": 3}]

### user03

- `user3_20251006_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.962, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 13.0, median 26.0, mean 26.313, max 28.0, std 1.209, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: targetTemperature=30"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-06 21:33", "row_count": 17}, {"minute_bucket": "2025-10-07 7:40", "row_count": 18}, {"minute_bucket": "2025-10-07 9:35", "row_count": 13}]
- `user3_20251007_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.962, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 4.0, median 27.0, mean 26.018, max 28.0, std 2.635, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: targetTemperature=30"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-07 21:59", "row_count": 8}, {"minute_bucket": "2025-10-07 23:06", "row_count": 8}, {"minute_bucket": "2025-10-08 3:54", "row_count": 17}, {"minute_bucket": "2025-10-08 3:55", "row_count": 18}, {"minute_bucket": "2025-10-08 3:56", "row_count": 19}]
- `user3_20251008_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.952, reconstruction_quality=unknown_requires_manual_check, dataset_usage=pending_manual_check
  rows_per_minute=min 1.0, median 23.0, mean 21.006, max 25.0, std 6.048, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Original second-level timestamps are unavailable. Current reconstruction_quality=unknown_requires_manual_check, so this data is not approved for strict main experiments.
  problematic_timestamp_examples=["[NVS] 저장: targetTemperature=30"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-08 20:42", "row_count": 2}, {"minute_bucket": "2025-10-08 20:54", "row_count": 19}, {"minute_bucket": "2025-10-08 21:12", "row_count": 12}, {"minute_bucket": "2025-10-08 21:13", "row_count": 3}, {"minute_bucket": "2025-10-08 21:14", "row_count": 8}]
- `user3_20251009_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.949, reconstruction_quality=exclude_from_main, dataset_usage=excluded_from_main
  rows_per_minute=min 3.0, median 20.0, mean 19.671, max 22.0, std 1.123, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Minute-bucket counts are too irregular for defensible 2-second reconstruction.
  problematic_timestamp_examples=["[NVS] 저장: autoTempLimit=32", "[NVS] 저장: autoTempMinLimit=28"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-09 19:56", "row_count": 9}, {"minute_bucket": "2025-10-09 20:02", "row_count": 19}, {"minute_bucket": "2025-10-09 20:38", "row_count": 19}, {"minute_bucket": "2025-10-09 20:51", "row_count": 19}, {"minute_bucket": "2025-10-09 20:57", "row_count": 19}]
- `user3_20251010_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.944, reconstruction_quality=exclude_from_main, dataset_usage=excluded_from_main
  rows_per_minute=min 1.0, median 19.0, mean 17.905, max 22.0, std 3.597, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Minute-bucket counts are too irregular for defensible 2-second reconstruction.
  problematic_timestamp_examples=["[NVS] 저장: autoTempMinLimit=29", "[NVS] 저장: autoTempLimit=31"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-10 19:57", "row_count": 10}, {"minute_bucket": "2025-10-10 19:58", "row_count": 18}, {"minute_bucket": "2025-10-10 19:59", "row_count": 17}, {"minute_bucket": "2025-10-10 20:01", "row_count": 18}, {"minute_bucket": "2025-10-10 20:02", "row_count": 17}]
- `user3_20251011_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.947, reconstruction_quality=exclude_from_main, dataset_usage=excluded_from_main
  rows_per_minute=min 4.0, median 19.0, mean 19.020, max 21.0, std 1.628, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Minute-bucket counts are too irregular for defensible 2-second reconstruction.
  problematic_timestamp_examples=["[NVS] 저장: autoTempLimit=31", "[NVS] 저장: autoTempMinLimit=29"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-11 20:56", "row_count": 19}, {"minute_bucket": "2025-10-11 21:00", "row_count": 19}, {"minute_bucket": "2025-10-11 21:01", "row_count": 18}, {"minute_bucket": "2025-10-11 21:02", "row_count": 17}, {"minute_bucket": "2025-10-11 21:03", "row_count": 16}]
- `user3_20251012_log.csv`
  timestamp_format_detected=YYYY-MM-DD HH:MM, duplicate_timestamp_ratio=0.948, reconstruction_quality=exclude_from_main, dataset_usage=excluded_from_main
  rows_per_minute=min 1.0, median 20.0, mean 19.240, max 22.0, std 2.079, pct_exact_30=0.000, pct_29_31=0.000
  exclusion_reason=Minute-bucket counts are too irregular for defensible 2-second reconstruction.
  problematic_timestamp_examples=["[NVS] 저장: autoTempLimit=32"]
  problematic_bucket_examples=[{"minute_bucket": "2025-10-12 20:17", "row_count": 18}, {"minute_bucket": "2025-10-12 20:45", "row_count": 19}, {"minute_bucket": "2025-10-12 20:46", "row_count": 19}, {"minute_bucket": "2025-10-12 20:48", "row_count": 19}, {"minute_bucket": "2025-10-12 21:00", "row_count": 17}]

## Decision

- Current User02/User03 data cannot defensibly support `w20`, `w30`, `w40` time-series windows for strict main experiments.
- Any remaining `pending_manual_check` files still require original second-level timestamp exports before approval.
- Files already marked `excluded_from_main` should stay excluded even for exploratory model selection unless cleaner source logs are received.

## Replacement Data Request

- Please re-export User02/User03 logs with a timestamp column that includes seconds, for example `YYYY-MM-DD HH:MM:SS`.
- Keep the current pressure/temperature/humidity/posture columns, but provide original sensor logging time rather than minute-only buckets.
