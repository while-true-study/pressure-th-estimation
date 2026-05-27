# Sampling Alpha Selection Report

## Selection Policy

- Selection uses validation metrics only.
- Primary criterion: lowest validation `macro_MAE_mean`.
- Constraint: validation `MAE_mean` must not degrade by more than 5% relative to `alpha0.0`.
- Test metrics are included only as exploratory post-hoc context.

## Validation Summary

Per-run validation/test summary

```text
 model     alpha                                                                                                                                                                                                             run_dir  val_MAE_mean  val_macro_MAE_mean  val_MAE_H  val_macro_MAE_H  test_MAE_mean  test_macro_MAE_mean
fusion  alpha0.0                                                              C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication\tcn_movement_fusion_v5d_w40_targetnorm      4.656282            7.668278   7.949968        13.710834       5.776012             8.663425
fusion alpha0.25 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced_alpha025\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025_w40_targetnorm      4.398278            6.953808   7.623356        12.207167       5.451807             6.974101
fusion  alpha0.5         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced_sqrt\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm      4.489983            6.855132   7.797014        12.178872       5.453603             6.329976
fusion  alpha1.0                   C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_w40_targetnorm      5.178617            6.478073   8.745591        10.984960       6.422878             6.038543
   raw  alpha0.0                                                                              C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication\tcn_raw_w40_targetnorm      4.638289            8.179801   7.972153        14.996530       5.895439             9.248060
   raw alpha0.25                 C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced_alpha025\tcn_raw_targetnorm_subjectbalanced_alpha025_w40_targetnorm      4.405087            7.953291   7.700987        14.438992       5.497939             8.066635
   raw  alpha0.5                         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced_sqrt\tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm      4.526728            7.580195   7.873578        13.649410       5.756926             7.132103
   raw  alpha1.0                                   C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\baseline_replication_subjectbalanced\tcn_raw_targetnorm_subjectbalanced_w40_targetnorm      5.174577            7.726534   8.909195        13.731343       6.568679             6.737629
```

## Validation Humidity Bias By Subject

Per-subject validation humidity bias

```text
 model     alpha subject_id  val_bias_H
fusion  alpha0.0     user01   -2.891751
fusion  alpha0.0     user02  -19.322753
fusion alpha0.25     user01   -1.693462
fusion alpha0.25     user02  -15.962776
fusion  alpha0.5     user01   -1.378682
fusion  alpha0.5     user02  -15.653618
fusion  alpha1.0     user01    2.061411
fusion  alpha1.0     user02  -12.633560
   raw  alpha0.0     user01   -2.414517
   raw  alpha0.0     user02  -22.391134
   raw alpha0.25     user01   -1.581715
   raw alpha0.25     user02  -21.201208
   raw  alpha0.5     user01   -0.985660
   raw  alpha0.5     user02  -19.295402
   raw  alpha1.0     user01    1.437915
   raw  alpha1.0     user02  -18.217003
```

## Model-Specific Recommendation

Recommended alpha by model

```text
 model selected_alpha  selected_val_MAE_mean  selected_val_macro_MAE_mean  micro_threshold                                                                                                          reason
fusion       alpha0.5               4.489983                     6.855132         4.889096 Selected by lowest validation macro_MAE_mean among candidates within +5% validation micro MAE_mean of alpha0.0.
   raw       alpha0.5               4.526728                     7.580195         4.870204 Selected by lowest validation macro_MAE_mean among candidates within +5% validation micro MAE_mean of alpha0.0.
```

## Overall Alpha Summary

Average across raw and fusion

```text
    alpha  avg_val_MAE_mean  avg_val_macro_MAE_mean  avg_test_MAE_mean
 alpha0.0          4.647286                7.924040           5.835726
alpha0.25          4.401683                7.453550           5.474873
 alpha0.5          4.508356                7.217663           5.605264
 alpha1.0          5.176597                7.102303           6.495778
```

- Overall selected alpha: `alpha0.5`
- Reason: Selected by lowest validation macro_MAE_mean among candidates within +5% validation micro MAE_mean of alpha0.0.
