# Pressure-Based Temperature & Humidity Estimation

## Overview

Smart bedding pressure sensor based temperature and humidity regression research project.

## Project Structure

## Progress

- [x] Project scaffold and CI setup
- [x] Multi-period data loader (user01, mrs_park)
- [x] Label mapping verification (Korean ↔ DM/NM/UM/LM/RM)
- [x] Data dictionary and subject timeline
- [x] Phase-based analysis (sensor change at 2026-01-25 confirmed)
- [ ] Contact structure features (entropy, CoP, area, concentration)
- [ ] Movement features (replicating baseline v5a~v5d)
- [x] Preprocessing & windowing pipeline
- [ ] Model implementation (TCN, CNN-BiLSTM, Fusion)
- [ ] LOSO + user-adaptive fine-tuning
- [ ] Statistical validation
- [ ] Paper writing

## Installation

## Development setup

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
nbstripout --install
```

`nbstripout --install` must be run before committing notebooks to prevent output leakage.

## Data

⚠️ This repository is part of an industry-academic collaboration.
Raw sensor data is NOT included and must be obtained through proper agreements.

## Usage

### Experiment Modes

- `strict_main_timeseries`: only subjects with approved original second-level timestamps are allowed. At the moment this means `user01` only, so LOSO is unavailable.
- `pragmatic_sequence_loso`: `user01`, `user02`, `user03` can be used as fixed-length pressure sequence windows, but `user02`/`user03` are not defensible real-time 20/30/40-second windows.
- `baseline_replication_split`: grouped train/val/test split for senior-paper-style replication using `user01`, `user02`, `user03` pragmatic data. This is not LOSO.

When discussing `pragmatic_sequence_loso`, prefer the wording `fixed-length pressure sequence windows` or `nominal windows` instead of guaranteed `20-second/30-second/40-second windows`.

### Dataset Integrity Check

```bash
python scripts/check_dataset_integrity.py
```

`docs/dataset_integrity_report.md` must be reviewed after any raw-data integration. If timestamp precision is only minute-level, it is treated as a blocking issue for time-series validity until explicitly accepted.

### Timestamp Reconstruction Validation

```bash
python scripts/validate_timestamp_reconstruction.py
```

This generates `docs/timestamp_reconstruction_report.md`. For `user02` and `user03`, any synthetic 2-second timestamp is reconstructed from row order inside each minute bucket, not recovered from original second-level timestamps.

### Movement Feature Generation

```bash
python scripts/build_movement_features.py --subjects user01 user02 user03 --windows 20 30 40 --versions v5a v5b v5c v5d
```

This generates `movement_features_v5a.csv` through `movement_features_v5d.csv` under each `data/processed/{subject}/w{window}` directory.

### Feature Correlation Report

```bash
python scripts/report_feature_correlation.py
```

This generates `docs/feature_correlation_report.md` for movement/contact redundancy checks.

### Baseline Training

```bash
python scripts/train_baseline.py --config configs/baseline_replication/tcn_raw.yaml --window 20 --dry-run
```

- This trains one baseline model on `baseline_replication_split`, not LOSO.
- `user02` and `user03` samples in this mode are row-order sequence windows, not guaranteed real-time `20/30/40-second` windows.
- Current baseline configs use train-only target normalization for temperature/humidity and report metrics back in original units.
- Outputs are written under `outputs/baseline_replication/{run_name}/`.

## Preprocessing Metadata

- `timestamp_source`: `original_seconds`, `reconstructed_from_minute`, or `unknown`
- `reconstruction_method`: `none` or `minute_bucket_row_order_2s`
- `reconstruction_quality`: `safe_reconstruct_2s`, `usable_with_caution`, `exclude_from_main`, or `unknown_requires_manual_check`
- `dataset_usage`: `main_timeseries_approved`, `pragmatic_sequence_allowed`, `auxiliary_only`, `excluded_from_main`, or `pending_manual_check`
- `experiment_mode_eligible`: comma-separated experiment modes such as `strict_main_timeseries` and `pragmatic_sequence_loso`

Reconstructed timestamps must remain explicitly marked in `meta.csv` and should be filtered out of main experiments when `reconstruction_quality=exclude_from_main`.

## Citation

## License
