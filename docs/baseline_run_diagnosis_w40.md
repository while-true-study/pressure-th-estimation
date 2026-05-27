# Baseline Run Diagnosis W40

## Executive Summary

- Raw-only `MAE_mean=2.0000`, `RMSE_mean=2.5000`
- Fusion `MAE_mean=2.2000`, `RMSE_mean=2.6000`
- Raw-only macro `macro_MAE_mean=2.7500`, `macro_RMSE_mean=2.7500`
- Fusion macro `macro_MAE_mean=2.4000`, `macro_RMSE_mean=2.4000`
- `improvement_pct=-10.00%` relative to raw-only on `MAE_mean`
- Baseline direction was not reproduced because movement fusion is worse than raw-only on `MAE_mean`.

## Main Suspected Causes

- 1. Train/test humidity distribution shift is material: mean shift=20.000, std gap=0.000.
- 2. No target normalization is used, so humidity and temperature are optimized on very different scales in the same MSE objective.
- 3. Movement feature scaling is unchecked: near_constant=[], skewed=[].
- 5. Training dynamics suggest raw=mild_or_unclear, fusion=mild_or_unclear, so optimization and generalization should be checked before any sweep.

## Evidence Tables

### Per-Subject Metrics

Raw-only

```text
subject_id  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H run
    user01  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
    user02  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
    user03  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
```

Fusion

```text
subject_id  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H    run
    user01  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
    user02  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
    user03  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
```

### Macro-Subject Metrics

Raw-only macro

```text
run  macro_MAE_T  macro_MAE_H  macro_RMSE_T  macro_RMSE_H  macro_MAE_mean  macro_RMSE_mean  subject_count
raw          0.5          5.0           0.5           5.0            2.75             2.75              3
```

Fusion macro

```text
   run  macro_MAE_T  macro_MAE_H  macro_RMSE_T  macro_RMSE_H  macro_MAE_mean  macro_RMSE_mean  subject_count
fusion          0.8          4.0           0.8           4.0             2.4              2.4              3
```

### By Source File

Raw-only

```text
                 source_file  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H run
data/raw/user01/user01_c.csv  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
data/raw/user02/user02_c.csv  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
data/raw/user03/user03_c.csv  1    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
```

Fusion

```text
                 source_file  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H    run
data/raw/user01/user01_c.csv  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
data/raw/user02/user02_c.csv  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
data/raw/user03/user03_c.csv  1    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
```

### By Reconstruction Quality

Raw-only

```text
       reconstruction_quality  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H run
unknown_requires_manual_check  3    0.5    5.0     0.5     5.0      2.75       2.75    -0.5    -5.0 raw
```

Fusion

```text
       reconstruction_quality  n  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  bias_T  bias_H    run
unknown_requires_manual_check  3    0.8    4.0     0.8     4.0       2.4        2.4    -0.8    -4.0 fusion
```

### Target Distribution By Split

Split summary

```text
split  n  T_min  T_mean    T_std  T_max  T_q0  T_q5  T_q25  T_q50  T_q75  T_q95  T_q100  H_min  H_mean    H_std  H_max  H_q0  H_q5  H_q25  H_q50  H_q75  H_q95  H_q100
train  3   20.0    21.0 0.816497   22.0  20.0  20.1   20.5   21.0   21.5   21.9    22.0   40.0    50.0 8.164966   60.0  40.0  41.0   45.0   50.0   55.0   59.0    60.0
  val  3   21.0    22.0 0.816497   23.0  21.0  21.1   21.5   22.0   22.5   22.9    23.0   50.0    60.0 8.164966   70.0  50.0  51.0   55.0   60.0   65.0   69.0    70.0
 test  3   22.0    23.0 0.816497   24.0  22.0  22.1   22.5   23.0   23.5   23.9    24.0   60.0    70.0 8.164966   80.0  60.0  61.0   65.0   70.0   75.0   79.0    80.0
```

Subject x split summary

```text
split  n  T_min  T_mean  T_std  T_max  T_q0  T_q5  T_q25  T_q50  T_q75  T_q95  T_q100  H_min  H_mean  H_std  H_max  H_q0  H_q5  H_q25  H_q50  H_q75  H_q95  H_q100 subject_id
train  1   20.0    20.0    0.0   20.0  20.0  20.0   20.0   20.0   20.0   20.0    20.0   40.0    40.0    0.0   40.0  40.0  40.0   40.0   40.0   40.0   40.0    40.0     user01
train  1   21.0    21.0    0.0   21.0  21.0  21.0   21.0   21.0   21.0   21.0    21.0   50.0    50.0    0.0   50.0  50.0  50.0   50.0   50.0   50.0   50.0    50.0     user02
train  1   22.0    22.0    0.0   22.0  22.0  22.0   22.0   22.0   22.0   22.0    22.0   60.0    60.0    0.0   60.0  60.0  60.0   60.0   60.0   60.0   60.0    60.0     user03
  val  1   21.0    21.0    0.0   21.0  21.0  21.0   21.0   21.0   21.0   21.0    21.0   50.0    50.0    0.0   50.0  50.0  50.0   50.0   50.0   50.0   50.0    50.0     user01
  val  1   22.0    22.0    0.0   22.0  22.0  22.0   22.0   22.0   22.0   22.0    22.0   60.0    60.0    0.0   60.0  60.0  60.0   60.0   60.0   60.0   60.0    60.0     user02
  val  1   23.0    23.0    0.0   23.0  23.0  23.0   23.0   23.0   23.0   23.0    23.0   70.0    70.0    0.0   70.0  70.0  70.0   70.0   70.0   70.0   70.0    70.0     user03
 test  1   22.0    22.0    0.0   22.0  22.0  22.0   22.0   22.0   22.0   22.0    22.0   60.0    60.0    0.0   60.0  60.0  60.0   60.0   60.0   60.0   60.0    60.0     user01
 test  1   23.0    23.0    0.0   23.0  23.0  23.0   23.0   23.0   23.0   23.0    23.0   70.0    70.0    0.0   70.0  70.0  70.0   70.0   70.0   70.0   70.0    70.0     user02
 test  1   24.0    24.0    0.0   24.0  24.0  24.0   24.0   24.0   24.0   24.0    24.0   80.0    80.0    0.0   80.0  80.0  80.0   80.0   80.0   80.0   80.0    80.0     user03
```

### Prediction Bias

Raw-only prediction distribution

```text
run subject_id  n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max  bias_T  bias_H
raw        all  3           23.0      0.816497          22.0          24.0           22.5      0.816497          21.5          23.5           70.0      8.164966          60.0          80.0           65.0      8.164966          55.0          75.0    -0.5    -5.0
raw     user01  1           22.0      0.000000          22.0          22.0           21.5      0.000000          21.5          21.5           60.0      0.000000          60.0          60.0           55.0      0.000000          55.0          55.0    -0.5    -5.0
raw     user02  1           23.0      0.000000          23.0          23.0           22.5      0.000000          22.5          22.5           70.0      0.000000          70.0          70.0           65.0      0.000000          65.0          65.0    -0.5    -5.0
raw     user03  1           24.0      0.000000          24.0          24.0           23.5      0.000000          23.5          23.5           80.0      0.000000          80.0          80.0           75.0      0.000000          75.0          75.0    -0.5    -5.0
```

Fusion prediction distribution

```text
   run subject_id  n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max  bias_T  bias_H
fusion        all  3           23.0      0.816497          22.0          24.0           22.2      0.816497          21.2          23.2           70.0      8.164966          60.0          80.0           66.0      8.164966          56.0          76.0    -0.8    -4.0
fusion     user01  1           22.0      0.000000          22.0          22.0           21.2      0.000000          21.2          21.2           60.0      0.000000          60.0          60.0           56.0      0.000000          56.0          56.0    -0.8    -4.0
fusion     user02  1           23.0      0.000000          23.0          23.0           22.2      0.000000          22.2          22.2           70.0      0.000000          70.0          70.0           66.0      0.000000          66.0          66.0    -0.8    -4.0
fusion     user03  1           24.0      0.000000          24.0          24.0           23.2      0.000000          23.2          23.2           80.0      0.000000          80.0          80.0           76.0      0.000000          76.0          76.0    -0.8    -4.0
```

### Naive Baseline Comparison

Naive baselines vs trained models

```text
                  baseline  MAE_T  MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean
               global_mean    2.0   20.0 2.160247 21.602469      11.0  11.881358
             global_median    2.0   20.0 2.160247 21.602469      11.0  11.881358
subject_mean_analysis_only    2.0   20.0 2.000000 20.000000      11.0  11.000000
       humidity_naive_mean    2.0   20.0 2.160247 21.602469      11.0  11.881358
```

### Optional Previous-Run Comparison

Previous/current comparison: no data

### Normalization Audit

- Raw FSR normalization: No explicit normalization or standardization. Raw FSR values are passed as float tensors in channel-first shape.
- Movement feature normalization: No train-fit scaler. Precomputed movement features are loaded as-is.
- Target normalization: Train-only standardization is enabled when target_scaler.json exists; otherwise original-unit targets are optimized directly.
- Train-only scaler fit: When enabled, target mean/std are fit on the train split only and saved to target_scaler.json.
- Inverse transform before metrics: When enabled, predictions are inverse-transformed back to original units before final metrics are computed.
- Raw run target normalization enabled: False
- Fusion run target normalization enabled: False

### Movement Feature Audit

- Row count matches meta.csv: True
- Total NaN count: 0
- Total infinite count: 0
- Nearly constant features: []
- Extremely skewed features: []

Movement feature statistics

```text
              feature  min  mean      std  max  q05  q95
            intensity 0.10  0.20 0.081650 0.30 0.10 0.30
          variability 0.20  0.30 0.081650 0.40 0.20 0.40
      event_frequency 0.10  0.20 0.081650 0.30 0.10 0.30
     direction_change 0.00  0.10 0.081650 0.20 0.00 0.20
     direction_amount 0.05  0.06 0.008165 0.07 0.05 0.07
       norm_intensity 0.10  0.20 0.081650 0.30 0.10 0.30
     norm_variability 0.20  0.30 0.081650 0.40 0.20 0.40
 norm_event_frequency 0.10  0.20 0.081650 0.30 0.10 0.30
norm_direction_change 0.00  0.10 0.081650 0.20 0.00 0.20
norm_direction_amount 0.05  0.06 0.008165 0.07 0.05 0.07
       movement_score 0.20  0.30 0.081650 0.40 0.20 0.40
        comfort_score 0.60  0.70 0.081650 0.80 0.60 0.80
```

Movement feature split/subject summary

```text
split subject_id  n  movement_score_mean  movement_score_std  comfort_score_mean  comfort_score_std
 test     user01  1                  0.4                 0.0                 0.6                0.0
 test     user02  1                  0.4                 0.0                 0.6                0.0
 test     user03  1                  0.4                 0.0                 0.6                0.0
train     user01  1                  0.2                 0.0                 0.8                0.0
train     user02  1                  0.2                 0.0                 0.8                0.0
train     user03  1                  0.2                 0.0                 0.8                0.0
  val     user01  1                  0.3                 0.0                 0.7                0.0
  val     user02  1                  0.3                 0.0                 0.7                0.0
  val     user03  1                  0.3                 0.0                 0.7                0.0
```

Movement correlation audit

```text
              feature      target  pearson_r
            intensity temperature   0.707107
            intensity    humidity   0.707107
            intensity     error_t        NaN
            intensity     error_h        NaN
          variability temperature   0.707107
          variability    humidity   0.707107
          variability     error_t        NaN
          variability     error_h        NaN
      event_frequency temperature   0.707107
      event_frequency    humidity   0.707107
      event_frequency     error_t        NaN
      event_frequency     error_h        NaN
     direction_change temperature   0.707107
     direction_change    humidity   0.707107
     direction_change     error_t        NaN
     direction_change     error_h        NaN
     direction_amount temperature   0.707107
     direction_amount    humidity   0.707107
     direction_amount     error_t        NaN
     direction_amount     error_h        NaN
       norm_intensity temperature   0.707107
       norm_intensity    humidity   0.707107
       norm_intensity     error_t        NaN
       norm_intensity     error_h        NaN
     norm_variability temperature   0.707107
     norm_variability    humidity   0.707107
     norm_variability     error_t        NaN
     norm_variability     error_h        NaN
 norm_event_frequency temperature   0.707107
 norm_event_frequency    humidity   0.707107
 norm_event_frequency     error_t        NaN
 norm_event_frequency     error_h        NaN
norm_direction_change temperature   0.707107
norm_direction_change    humidity   0.707107
norm_direction_change     error_t        NaN
norm_direction_change     error_h        NaN
norm_direction_amount temperature   0.707107
norm_direction_amount    humidity   0.707107
norm_direction_amount     error_t        NaN
norm_direction_amount     error_h        NaN
       movement_score temperature   0.707107
       movement_score    humidity   0.707107
       movement_score     error_t        NaN
       movement_score     error_h        NaN
        comfort_score temperature  -0.707107
        comfort_score    humidity  -0.707107
        comfort_score     error_t        NaN
        comfort_score     error_h        NaN
```

### Training Curve Audit

- Raw-only: {"best_epoch": 2, "train_loss_at_best": 9.0, "val_loss_at_best": 10.5, "train_loss_last": 9.0, "val_loss_last": 10.5, "epochs_ran": 2, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 1.5, "status": "mild_or_unclear", "val_MAE_T_at_best": null, "val_MAE_H_at_best": null, "val_MAE_mean_at_best": null}
- Fusion: {"best_epoch": 2, "train_loss_at_best": 9.3, "val_loss_at_best": 10.9, "train_loss_last": 9.3, "val_loss_last": 10.9, "epochs_ran": 2, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 1.5999999999999996, "status": "mild_or_unclear", "val_MAE_T_at_best": null, "val_MAE_H_at_best": null, "val_MAE_mean_at_best": null}

## Next Recommended Fix

- First test train-only target normalization for temperature/humidity and re-run `tcn_raw_w40` plus `tcn_movement_fusion_v5d_w40` before any wider sweep.
