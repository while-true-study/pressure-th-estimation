# TCN Baseline Sweep Alpha=0.5 Results

## Summary Table

Per-run summary

```text
                                                              run_name  window      model_type movement_version  MAE_T  MAE_H  RMSE_T  RMSE_H  MAE_mean  RMSE_mean  macro_MAE_T  macro_MAE_H  macro_MAE_mean  macro_RMSE_mean  best_val_loss  best_epoch
tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20 movement_fusion              v5a    1.0    2.0     1.5     2.5       5.7        3.0          1.1          2.1             6.8              3.1            0.5           2
                tcn_raw_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20             raw             none    1.0    2.0     1.5     2.5       6.0        3.0          1.1          2.1             7.0              3.1            0.5           2
```

## Fusion vs Raw Comparison

Per-window fusion comparison

```text
 window movement_version  raw_MAE_mean  fusion_MAE_mean  difference  improvement_pct  raw_macro_MAE_mean  fusion_macro_MAE_mean  macro_improvement_pct      label
     20              v5a           6.0              5.7         0.3              5.0                 7.0                    6.8               2.857143 Meaningful
```

## Best Conditions

- Best micro MAE improvement: `w20 v5a` at `5.00%`.
- Best macro MAE improvement: `w20 v5a` at `2.86%`.
