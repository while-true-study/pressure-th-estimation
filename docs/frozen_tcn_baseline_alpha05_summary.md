# Frozen TCN Baseline Alpha=0.5 Summary

## Fixed Policy

- `experiment_mode=baseline_replication_split`
- `target_normalization=true`
- `sampling.strategy=subject_balanced`
- `sampling.alpha=0.5`
- `model.family=tcn`

## Timestamp Limitation

- `user02/user03` are row-order-based fixed-length sequence windows, not defensible real-time wall-clock windows.
- This baseline should be described as sequence-window replication under the pragmatic baseline policy.

## Alpha Selection Reason

- `alpha=0.5` was fixed by validation, not by repeated test tuning.
- It provided the best validation macro robustness among candidates that stayed within the allowed validation micro degradation threshold.

## Raw vs Movement Fusion

Fusion vs raw comparison

```text
 window movement_version  raw_MAE_mean  fusion_MAE_mean  difference  improvement_pct  raw_macro_MAE_mean  fusion_macro_MAE_mean  macro_improvement_pct          label
     20              v5a      5.720373         5.720110    0.000262         0.004587            7.230106               6.719434               7.063128   Inconclusive
     20              v5b      5.720373         5.652266    0.068107         1.190599            7.230106               6.690748               7.459891   Inconclusive
     20              v5c      5.720373         5.581546    0.138827         2.426890            7.230106               6.496163              10.151206     Meaningful
     20              v5d      5.720373         5.671934    0.048439         0.846775            7.230106               6.662939               7.844513   Inconclusive
     30              v5a      5.778799         5.685598    0.093202         1.612821            7.405491               6.787282               8.347971   Inconclusive
     30              v5b      5.778799         5.547649    0.231151         3.999977            7.405491               6.528483              11.842673     Meaningful
     30              v5c      5.778799         5.702746    0.076053         1.316070            7.405491               6.497626              12.259344   Inconclusive
     30              v5d      5.778799         5.666572    0.112227         1.942045            7.405491               6.633137              10.429467   Inconclusive
     40              v5a      5.756926         5.775730   -0.018804        -0.326634            7.132103               6.444907               9.635241 Not meaningful
     40              v5b      5.756926         5.638352    0.118574         2.059680            7.132103               7.047274               1.189397   Inconclusive
     40              v5c      5.756926         5.525229    0.231697         4.024659            7.132103               6.550430               8.155697     Meaningful
     40              v5d      5.756926         5.453603    0.303323         5.268834            7.132103               6.329976              11.246703     Meaningful
```

## Per-Run Metrics

Micro and macro summary

```text
                                                              run_name  window      model_type movement_version    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean  macro_MAE_T  macro_MAE_H  macro_MAE_mean  macro_RMSE_mean  best_val_loss  best_epoch
tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20 movement_fusion              v5a 1.363474 10.076746 1.678327 12.334203  5.720110   7.006265     1.764335    11.674534        6.719434         7.978654       0.876406          10
tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20 movement_fusion              v5b 1.389975  9.914557 1.694823 12.248608  5.652266   6.971715     1.686316    11.695180        6.690748         7.884983       0.893892          24
tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20 movement_fusion              v5c 1.342967  9.820124 1.661255 12.142027  5.581546   6.901641     1.623675    11.368651        6.496163         7.668889       0.882568          11
tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20 movement_fusion              v5d 1.352804  9.991064 1.653670 12.269647  5.671934   6.961659     1.609965    11.715913        6.662939         7.921566       0.880783          15
                tcn_raw_targetnorm_subjectbalanced_sqrt_w20_targetnorm      20             raw             none 1.365699 10.075047 1.675524 12.481327  5.720373   7.078425     1.706806    12.753406        7.230106         8.294217       0.882656          17
tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt_w30_targetnorm      30 movement_fusion              v5a 1.359493 10.011702 1.677315 12.215303  5.685598   6.946309     1.714681    11.859884        6.787282         7.872098       0.873933          11
tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w30_targetnorm      30 movement_fusion              v5b 1.351446  9.743851 1.664334 11.986393  5.547649   6.825363     1.688030    11.368935        6.528483         7.751257       0.879149          18
tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w30_targetnorm      30 movement_fusion              v5c 1.365520 10.039972 1.665961 12.375407  5.702746   7.020684     1.631205    11.364047        6.497626         7.716866       0.900151          13
tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w30_targetnorm      30 movement_fusion              v5d 1.380276  9.952869 1.696165 12.133954  5.666572   6.915059     1.709562    11.556713        6.633137         7.702439       0.879820          18
                tcn_raw_targetnorm_subjectbalanced_sqrt_w30_targetnorm      30             raw             none 1.387264 10.170334 1.701590 12.583625  5.778799   7.142607     1.731698    13.079284        7.405491         8.421567       0.873041          14
tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt_w40_targetnorm      40 movement_fusion              v5a 1.438301 10.113159 1.759127 12.310977  5.775730   7.035052     1.770566    11.119248        6.444907         7.586342       0.916909          12
tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt_w40_targetnorm      40 movement_fusion              v5b 1.435035  9.841668 1.741772 11.893492  5.638352   6.817632     1.776352    12.318195        7.047274         8.053781       0.902733          21
tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w40_targetnorm      40 movement_fusion              v5c 1.373393  9.677066 1.686842 11.932446  5.525229   6.809644     1.721480    11.379380        6.550430         7.814943       0.869303          33
tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm      40 movement_fusion              v5d 1.378646  9.528560 1.687958 11.819288  5.453603   6.753623     1.707270    10.952682        6.329976         7.592345       0.855654          34
                tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm      40             raw             none 1.410432 10.103420 1.719338 12.531116  5.756926   7.125227     1.723093    12.541112        7.132103         8.182795       0.866827          17
```

## Selected Conditions

- Best micro condition: `w40 v5d` with `improvement_pct=5.27%` and `macro_improvement_pct=11.25%`.
- Best macro condition: `w30 v5c` with `macro_improvement_pct=12.26%` and `improvement_pct=1.32%`.
- `w40 v5d` is selected as the main baseline condition because it gives the strongest micro MAE improvement while still improving macro-subject MAE.
- `w30 v5c` is retained as a macro-robust secondary condition because its macro improvement is strongest while micro performance remains positive.

## Frozen Interpretation

- This baseline reproduces the qualitative trend of the senior movement-fusion study, but exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, sampling policy, and target normalization.
