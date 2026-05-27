# Contact Sweep Alpha05 Results

## Summary

- Trained jobs: 6
- Reused jobs: 3
- Best micro improvement: w30 v5c (1.933%)
- Best macro improvement: w40 v5b (11.077%)
- Final contact claim recommendation: accuracy contribution

## Interpretation Counts

Label counts

```text
         interpretation  count
accuracy_and_robustness      4
        robustness_only      5
```

## Runs

Sweep summary

```text
 window movement_version                                                                                                                                                                             movement_run_dir                                                                                                                                             movement_contact_run_dir movement_contact_source  movement_MAE_mean  movement_contact_MAE_mean  movement_macro_MAE_mean  movement_contact_macro_MAE_mean  movement_MAE_T  movement_MAE_H  movement_contact_MAE_T  movement_contact_MAE_H
     20              v5b C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w20_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w20_movement_contact_v5b_w20_targetnorm                   sweep           5.652266                   5.726253                 6.690748                         6.613409        1.389975        9.914557                1.350509               10.101997
     20              v5c C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w20_targetnorm C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w20_movement_contact_v5c_w20_targetnorm          representative           5.581546                   5.641932                 6.496163                         6.159186        1.342967        9.820124                1.356972                9.926892
     20              v5d C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w20_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w20_movement_contact_v5d_w20_targetnorm                   sweep           5.671934                   5.567360                 6.662939                         6.144608        1.352804        9.991064                1.349383                9.785337
     30              v5b C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w30_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w30_movement_contact_v5b_w30_targetnorm                   sweep           5.547649                   5.621130                 6.528483                         6.034390        1.351446        9.743851                1.351661                9.890598
     30              v5c C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w30_targetnorm C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_secondary\tcn_w30_movement_contact_v5c_w30_targetnorm          representative           5.702746                   5.592532                 6.497626                         6.481742        1.365520       10.039972                1.328511                9.856553
     30              v5d C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w30_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w30_movement_contact_v5d_w30_targetnorm                   sweep           5.666572                   5.566938                 6.633137                         6.298904        1.380276        9.952869                1.341886                9.791990
     40              v5b C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w40_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w40_movement_contact_v5b_w40_targetnorm                   sweep           5.638352                   5.649805                 7.047274                         6.266627        1.435035        9.841668                1.347274                9.952336
     40              v5c C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w40_targetnorm         C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_sweep_alpha05\tcn_w40_movement_contact_v5c_w40_targetnorm                   sweep           5.525229                   5.431960                 6.550430                         6.315434        1.373393        9.677066                1.352468                9.511453
     40              v5d C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\tcn_baseline_sweep_alpha05\tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm   C:\Users\User\Desktop\학술지\다채널 압력 센서 시계열 데이터 기반 자세 변화 및 이상행동 탐지 연구\smart-bedding-th\outputs\contact_experiments_primary\tcn_w40_movement_contact_v5d_w40_targetnorm          representative           5.453603                   5.540836                 6.329976                         6.209449        1.378646        9.528560                1.344175                9.737496
```

## Comparisons

Movement-only vs movement+contact

```text
 window movement_version  movement_MAE_mean  movement_contact_MAE_mean  micro_improvement_pct  movement_macro_MAE_mean  movement_contact_macro_MAE_mean  macro_improvement_pct          interpretation
     20              v5b           5.652266                   5.726253              -1.308974                 6.690748                         6.613409               1.155905         robustness_only
     20              v5c           5.581546                   5.641932              -1.081895                 6.496163                         6.159186               5.187319         robustness_only
     20              v5d           5.671934                   5.567360               1.843709                 6.662939                         6.144608               7.779320 accuracy_and_robustness
     30              v5b           5.547649                   5.621130              -1.324545                 6.528483                         6.034390               7.568256         robustness_only
     30              v5c           5.702746                   5.592532               1.932657                 6.497626                         6.481742               0.244468 accuracy_and_robustness
     30              v5d           5.666572                   5.566938               1.758279                 6.633137                         6.298904               5.038839 accuracy_and_robustness
     40              v5b           5.638352                   5.649805              -0.203132                 7.047274                         6.266627              11.077288         robustness_only
     40              v5c           5.525229                   5.431960               1.688055                 6.550430                         6.315434               3.587487 accuracy_and_robustness
     40              v5d           5.453603                   5.540836              -1.599548                 6.329976                         6.209449               1.904062         robustness_only
```
