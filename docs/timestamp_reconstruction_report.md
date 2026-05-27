# Timestamp Reconstruction Report

## Overview

- User02/User03 raw CSV files do not provide original second-level timestamps.
- Any 2-second timeline used in preprocessing is reconstructed from row order within each minute bucket.
- Reconstructed timestamps must be tracked as `timestamp_source=reconstructed_from_minute` and never treated as original sensor timestamps.

## Per-File Reconstruction Analysis

### user02

- `data\raw\user02\user2_20251004_log.csv`: {"total_rows": 11392, "valid_minute_rows": 11356, "invalid_or_nonminute_rows": 36, "unique_minute_timestamps": 480, "rows_per_minute": {"min": 6.0, "median": 24.0, "mean": 23.658333333333335, "max": 25.0, "std": 1.0973136389484195, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.0020833333333333333, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 479, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user02\user2_20251005_log.csv`: {"total_rows": 4412, "valid_minute_rows": 4409, "invalid_or_nonminute_rows": 3, "unique_minute_timestamps": 187, "rows_per_minute": {"min": 13.0, "median": 24.0, "mean": 23.577540106951872, "max": 25.0, "std": 1.150739516813952, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.0106951871657754, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 186, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user02\user2_20251006_log.csv`: {"total_rows": 9713, "valid_minute_rows": 9712, "invalid_or_nonminute_rows": 1, "unique_minute_timestamps": 412, "rows_per_minute": {"min": 1.0, "median": 24.0, "mean": 23.57281553398058, "max": 25.0, "std": 1.6061286854800279, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.0048543689320388345, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 411, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user02\user2_20251008_log.csv`: {"total_rows": 11116, "valid_minute_rows": 9940, "invalid_or_nonminute_rows": 1176, "unique_minute_timestamps": 423, "rows_per_minute": {"min": 12.0, "median": 24.0, "mean": 23.498817966903072, "max": 25.0, "std": 0.9066987491500621, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.002364066193853428, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 422, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}
- `data\raw\user02\user2_20251009_log.csv`: {"total_rows": 11250, "valid_minute_rows": 11250, "invalid_or_nonminute_rows": 0, "unique_minute_timestamps": 471, "rows_per_minute": {"min": 12.0, "median": 24.0, "mean": 23.88535031847134, "max": 25.0, "std": 1.0362935311952586, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.004246284501061571, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 470, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user02\user2_20251011_log.csv`: {"total_rows": 15141, "valid_minute_rows": 15141, "invalid_or_nonminute_rows": 0, "unique_minute_timestamps": 637, "rows_per_minute": {"min": 8.0, "median": 24.0, "mean": 23.76923076923077, "max": 25.0, "std": 0.9730085108210398, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.0031397174254317113, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 636, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user02\user2_20251012_log.csv`: {"total_rows": 9562, "valid_minute_rows": 9562, "invalid_or_nonminute_rows": 0, "unique_minute_timestamps": 406, "rows_per_minute": {"min": 2.0, "median": 24.0, "mean": 23.551724137931036, "max": 25.0, "std": 1.6774465942644725, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.007389162561576354, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 405, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}

### user03

- `data\raw\user03\user3_20251006_log.csv`: {"total_rows": 19038, "valid_minute_rows": 19024, "invalid_or_nonminute_rows": 14, "unique_minute_timestamps": 723, "rows_per_minute": {"min": 13.0, "median": 26.0, "mean": 26.312586445366527, "max": 28.0, "std": 1.2093203418767307, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.004149377593360996, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 722, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user03\user3_20251007_log.csv`: {"total_rows": 14521, "valid_minute_rows": 14518, "invalid_or_nonminute_rows": 3, "unique_minute_timestamps": 558, "rows_per_minute": {"min": 4.0, "median": 27.0, "mean": 26.017921146953405, "max": 28.0, "std": 2.634830385858068, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.02867383512544803, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 557, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user03\user3_20251008_log.csv`: {"total_rows": 13406, "valid_minute_rows": 13402, "invalid_or_nonminute_rows": 4, "unique_minute_timestamps": 638, "rows_per_minute": {"min": 1.0, "median": 23.0, "mean": 21.00626959247649, "max": 25.0, "std": 6.048131777357816, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.15203761755485892, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 637, "abnormal_minute_gaps": 1, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "unknown_requires_manual_check", "recommendation": "manual_review_required"}
- `data\raw\user03\user3_20251009_log.csv`: {"total_rows": 15740, "valid_minute_rows": 15717, "invalid_or_nonminute_rows": 23, "unique_minute_timestamps": 799, "rows_per_minute": {"min": 3.0, "median": 20.0, "mean": 19.67083854818523, "max": 22.0, "std": 1.1234392807302735, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.38172715894868586, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 798, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}
- `data\raw\user03\user3_20251010_log.csv`: {"total_rows": 15111, "valid_minute_rows": 15076, "invalid_or_nonminute_rows": 35, "unique_minute_timestamps": 842, "rows_per_minute": {"min": 1.0, "median": 19.0, "mean": 17.90498812351544, "max": 22.0, "std": 3.5970427035636336, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.5997624703087886, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 841, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}
- `data\raw\user03\user3_20251011_log.csv`: {"total_rows": 14536, "valid_minute_rows": 14531, "invalid_or_nonminute_rows": 5, "unique_minute_timestamps": 764, "rows_per_minute": {"min": 4.0, "median": 19.0, "mean": 19.019633507853403, "max": 21.0, "std": 1.6279244717058572, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.5471204188481675, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 763, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}
- `data\raw\user03\user3_20251012_log.csv`: {"total_rows": 14990, "valid_minute_rows": 14988, "invalid_or_nonminute_rows": 2, "unique_minute_timestamps": 779, "rows_per_minute": {"min": 1.0, "median": 20.0, "mean": 19.2400513478819, "max": 22.0, "std": 2.0787173880524588, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.48010269576379977, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 778, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}

## Window Acceptability

- `safe_reconstruct_2s`: defensible for w20/w30/w40, but still document as reconstructed.
- `usable_with_caution`: usable for exploratory baselines; keep session-level evaluation and report timestamp reconstruction caveat.
- `exclude_from_main`: keep out of main experiments and LOSO model selection unless raw second-level timestamps are recovered.
- `unknown_requires_manual_check`: do not use in main experiments until manually reviewed.

### user2_20251008_log.csv

- status: `exclude_from_main`
- analysis: {"total_rows": 11116, "valid_minute_rows": 9940, "invalid_or_nonminute_rows": 1176, "unique_minute_timestamps": 423, "rows_per_minute": {"min": 12.0, "median": 24.0, "mean": 23.498817966903072, "max": 25.0, "std": 0.9066987491500621, "pct_exact_30": 0.0, "pct_exact_29_31": 0.0, "pct_lt_20": 0.002364066193853428, "pct_gt_35": 0.0}, "row_order_monotonic": true, "file_order_appears_stable": true, "minute_bucket_revisit_count": 0, "minute_transitions": 422, "abnormal_minute_gaps": 0, "reconstruction_duplicate_count": 0, "synthetic_2s_reconstruction_plausible": false, "reconstruction_quality": "exclude_from_main", "recommendation": "exclude_from_main"}
- recommendation rationale: malformed/non-minute timestamp rows remain, reconstruction still produces duplicate or unstable behavior, and the file should be excluded from main experiments unless a cleaner export is recovered.

## Subject Imbalance For LOSO

### w20

- per_subject_windows: {"user01": 554386, "user02": 16423, "user03": 22044}
- imbalance_ratio_largest_to_smallest: 33.757

### w30

- per_subject_windows: {"user01": 389582, "user02": 11602, "user03": 15516}
- imbalance_ratio_largest_to_smallest: 33.579

### w40

- per_subject_windows: {"user01": 268573, "user02": 8037, "user03": 10722}
- imbalance_ratio_largest_to_smallest: 33.417

### Main LOSO Folds

- test_subject=`user01` train_windows=135657 test_windows=1212541
- test_subject=`user02` train_windows=1312136 test_windows=36062
- test_subject=`user03` train_windows=1299916 test_windows=48282

### Training Recommendation

- Use a subject-balanced sampler or per-subject window cap in training because user01 dominates all window sizes.
- Keep session-level evaluation and report per-subject metrics, not only pooled metrics.
- If reconstructed files with `exclude_from_main` remain on disk, filter them out before model selection.
