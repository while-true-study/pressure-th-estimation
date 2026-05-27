# Contact Representative Summary

## Representative Settings

- `w40 + movement v5d` primary
- `w30 + movement v5c` secondary
- `w20 + movement v5c` secondary

## Summary

Representative four-condition summary

```text
 window                     condition                                                                                                                                                                                      run_dir    MAE_T     MAE_H  MAE_mean   RMSE_T    RMSE_H  RMSE_mean  macro_MAE_mean  macro_RMSE_mean movement_version
     40                           raw                 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm 1.410432 10.103420  5.756926 1.719338 12.531116   7.125227        7.132103         8.182795              v5d
     40         raw_plus_movement_v5d C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm 1.378646  9.528560  5.453603 1.687958 11.819288   6.753623        6.329976         7.592345              v5d
     40              raw_plus_contact                                    C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_primary\tcn_w40_raw_contact_w40_targetnorm 1.368324  9.729456  5.548890 1.668881 12.046089   6.857485        6.465895         7.606651              v5d
     40 raw_plus_movement_contact_v5d                           C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_primary\tcn_w40_movement_contact_v5d_w40_targetnorm 1.344175  9.737496  5.540836 1.632636 11.892266   6.762451        6.209449         7.210683              v5d
     20                           raw                 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_raw_targetnorm_subjectbalanced_sqrt_w20_targetnorm 1.365699 10.075047  5.720373 1.675524 12.481327   7.078425        7.230106         8.294217              v5c
     20              raw_plus_contact                                  C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w20_raw_contact_w20_targetnorm 1.355709  9.873395  5.614552 1.656645 12.250489   6.953567        6.210098         7.475919              v5c
     20 raw_plus_movement_contact_v5c                         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w20_movement_contact_v5c_w20_targetnorm 1.356972  9.926892  5.641932 1.654379 12.299117   6.976748        6.159186         7.359332              v5c
     20         raw_plus_movement_v5c C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w20_targetnorm 1.342967  9.820124  5.581546 1.661255 12.142027   6.901641        6.496163         7.668889              v5c
     30                           raw                 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_raw_targetnorm_subjectbalanced_sqrt_w30_targetnorm 1.387264 10.170334  5.778799 1.701590 12.583625   7.142607        7.405491         8.421567              v5c
     30              raw_plus_contact                                  C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w30_raw_contact_w30_targetnorm 1.357827  9.823635  5.590731 1.664125 12.073643   6.868884        6.485230         7.647279              v5c
     30 raw_plus_movement_contact_v5c                         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w30_movement_contact_v5c_w30_targetnorm 1.328511  9.856553  5.592532 1.644433 12.047362   6.845898        6.481742         7.585003              v5c
     30         raw_plus_movement_v5c C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w30_targetnorm 1.365520 10.039972  5.702746 1.665961 12.375407   7.020684        6.497626         7.716866              v5c
```

## Comparisons

Representative contact comparisons

```text
 window                            comparison_name    baseline_condition           candidate_condition  baseline_MAE_mean  candidate_MAE_mean  micro_improvement_pct  baseline_macro_MAE_mean  candidate_macro_MAE_mean  macro_improvement_pct       interpretation movement_version
     40                       Raw + Contact vs Raw                   raw              raw_plus_contact           5.756926            5.548890               3.613661                 7.132103                  6.465895               9.340963 accuracy_improvement              v5d
     40 Raw + Movement + Contact vs Raw + Movement raw_plus_movement_v5d raw_plus_movement_contact_v5d           5.453603            5.540836              -1.599548                 6.329976                  6.209449               1.904062  robustness_oriented              v5d
     40            Raw + Movement + Contact vs Raw                   raw raw_plus_movement_contact_v5d           5.756926            5.540836               3.753564                 7.132103                  6.209449              12.936621 accuracy_improvement              v5d
     40            Raw + Contact vs Raw + Movement raw_plus_movement_v5d              raw_plus_contact           5.453603            5.548890              -1.747231                 6.329976                  6.465895              -2.147233           not_useful              v5d
     20                       Raw + Contact vs Raw                   raw              raw_plus_contact           5.720373            5.614552               1.849897                 7.230106                  6.210098              14.107788 accuracy_improvement              v5c
     20            Raw + Contact vs Raw + Movement raw_plus_movement_v5c              raw_plus_contact           5.581546            5.614552              -0.591345                 6.496163                  6.210098               4.403601  robustness_oriented              v5c
     20            Raw + Movement + Contact vs Raw                   raw raw_plus_movement_contact_v5c           5.720373            5.641932               1.371252                 7.230106                  6.159186              14.811949 accuracy_improvement              v5c
     20 Raw + Movement + Contact vs Raw + Movement raw_plus_movement_v5c raw_plus_movement_contact_v5c           5.581546            5.641932              -1.081895                 6.496163                  6.159186               5.187319  robustness_oriented              v5c
     30                       Raw + Contact vs Raw                   raw              raw_plus_contact           5.778799            5.590731               3.254449                 7.405491                  6.485230              12.426735 accuracy_improvement              v5c
     30            Raw + Contact vs Raw + Movement raw_plus_movement_v5c              raw_plus_contact           5.702746            5.590731               1.964230                 6.497626                  6.485230               0.190780 accuracy_improvement              v5c
     30            Raw + Movement + Contact vs Raw                   raw raw_plus_movement_contact_v5c           5.778799            5.592532               3.223292                 7.405491                  6.481742              12.473842 accuracy_improvement              v5c
     30 Raw + Movement + Contact vs Raw + Movement raw_plus_movement_v5c raw_plus_movement_contact_v5c           5.702746            5.592532               1.932657                 6.497626                  6.481742               0.244468 accuracy_improvement              v5c
```

## Decision

- Proceed to a broader contact sweep: contact improves over movement-only in at least two representative settings by micro or macro MAE.
- Contact features improve subject-level robustness rather than window-weighted accuracy in at least one representative setting.
