# Baseline Training Guide

## Scope

This guide covers the baseline replication training infrastructure only.

- split mode: `baseline_replication_split`
- supported features: `raw_only`, `raw_plus_movement`
- supported models: `TCNRegressor`, `MovementFusionRegressor`
- not included yet: contact fusion, user-adaptive fine-tuning

## Dataset Inputs

Each subject/window directory is expected to contain:

- `data.npz`
- `meta.csv`
- optional `movement_features_v5a.csv` through `movement_features_v5d.csv`

Training uses `data/processed/baseline_replication_splits.json` to pick train/val/test rows.

## Config Files

Baseline configs live under `configs/baseline_replication/`.

Examples:

- `tcn_raw.yaml`
- `tcn_movement_fusion_v5d.yaml`
- `cnn_bilstm_*` configs are declared for future parity but the current implementation focus is TCN first

## Commands

Dry-run sanity check:

```bash
python scripts/train_baseline.py --config configs/baseline_replication/tcn_raw.yaml --window 20 --dry-run
```

Normal single-run example:

```bash
python scripts/train_baseline.py --config configs/baseline_replication/tcn_movement_fusion_v5d.yaml --window 40
```

## Output Files

Each run writes to `outputs/baseline_replication/{run_name}/`:

- `config_snapshot.yaml`
- `best_model.pt`
- `target_scaler.json` when target normalization is enabled
- `metrics.json`
- `predictions_test.csv`
- `training_log.csv`

## Metric Interpretation

Reported metrics:

- `MAE_T`
- `MAE_H`
- `RMSE_T`
- `RMSE_H`
- `MAE_mean`
- `RMSE_mean`

These are test-set metrics after selecting the best validation checkpoint.

## Important Warnings

- `baseline_replication_split` is not LOSO.
- `user02` and `user03` are currently timestamp-limited.
- For `user02` and `user03`, `w20/w30/w40` must be described as fixed-length pressure sequence windows or nominal windows.
- Do not claim strict real-time validation or final research conclusions from this mode yet.
