# Contact Primary W40 Results

## Summary

Four-condition summary

```text
                    condition                                                                                                                                                                                      run_dir    MAE_T     MAE_H  MAE_mean   RMSE_T    RMSE_H  RMSE_mean  macro_MAE_mean  macro_RMSE_mean  bias_H_user01  bias_H_user02  bias_H_user03
                          raw                 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm 1.410432 10.103420  5.756926 1.719338 12.531116   7.125227        7.132103         8.182795       1.344639     -11.409808     -16.236739
        raw_plus_movement_v5d C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm 1.378646  9.528560  5.453603 1.687958 11.819288   6.753623        6.329976         7.592345       1.036054      -7.826572     -14.455142
             raw_plus_contact                                    C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_primary\tcn_w40_raw_contact_w40_targetnorm 1.368324  9.729456  5.548890 1.668881 12.046089   6.857485        6.465895         7.606651       1.081473      -8.767297     -14.870574
raw_plus_movement_contact_v5d                           C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_primary\tcn_w40_movement_contact_v5d_w40_targetnorm 1.344175  9.737496  5.540836 1.632636 11.892266   6.762451        6.209449         7.210683       1.723865      -8.293969     -13.743140
```

## Comparisons

Contact comparisons

```text
                                comparison              baseline                     candidate  baseline_MAE_mean  candidate_MAE_mean  micro_improvement_pct  baseline_macro_MAE_mean  candidate_macro_MAE_mean  macro_improvement_pct                               label
                      Raw + Contact vs Raw                   raw              raw_plus_contact           5.756926            5.548890               3.613661                 7.132103                  6.465895               9.340963 accuracy_and_robustness_improvement
Raw + Movement + Contact vs Raw + Movement raw_plus_movement_v5d raw_plus_movement_contact_v5d           5.453603            5.540836              -1.599548                 6.329976                  6.209449               1.904062     robustness_oriented_improvement
           Raw + Movement + Contact vs Raw                   raw raw_plus_movement_contact_v5d           5.756926            5.540836               3.753564                 7.132103                  6.209449              12.936621 accuracy_and_robustness_improvement
           Raw + Contact vs Raw + Movement raw_plus_movement_v5d              raw_plus_contact           5.453603            5.548890              -1.747231                 6.329976                  6.465895              -2.147233                          not_useful
```

## Decision

- Contact is useful in the primary setting because Raw + Movement + Contact improves over Raw + Movement in micro or macro MAE.
