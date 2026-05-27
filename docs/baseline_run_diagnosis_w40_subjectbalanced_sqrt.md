# Baseline Run Diagnosis W40

## Executive Summary

- Raw-only `MAE_mean=5.7569`, `RMSE_mean=7.1252`
- Fusion `MAE_mean=5.4536`, `RMSE_mean=6.7536`
- Raw-only macro `macro_MAE_mean=7.1321`, `macro_RMSE_mean=8.1828`
- Fusion macro `macro_MAE_mean=6.3300`, `macro_RMSE_mean=7.5923`
- `improvement_pct=5.27%` relative to raw-only on `MAE_mean`
- Baseline direction was reproduced at this stage because movement fusion is better than raw-only on `MAE_mean`.

## Main Suspected Causes

- 1. Train/test humidity distribution shift is material: mean shift=1.941, std gap=2.524.
- 2. Target normalization is now enabled, but residual humidity shift remains large across subjects.
- 3. Movement feature scaling is unchecked: near_constant=[], skewed=[].
- 5. Training dynamics suggest raw=mild_or_unclear, fusion=mild_or_unclear, so optimization and generalization should be checked before any sweep.

## Evidence Tables

### Per-Subject Metrics

Raw-only

```text
subject_id     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
    user03  1216 2.427366 16.237746 2.856111 17.384922  9.332556  10.120517 -2.348953 -16.236739 raw
    user02  1056 1.359484 11.493533 1.769318 13.063079  6.426509   7.416199 -0.733317 -11.409808 raw
    user01 42237 1.382428  9.892058 1.673923 12.349412  5.637243   7.011668 -0.079717   1.344639 raw
```

Fusion

```text
subject_id     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
    user03  1216 2.241495 14.553267 2.648133 16.030942  8.397381   9.339538 -2.149291 -14.455142 fusion
    user01 42237 1.350013  9.399482 1.646521 11.679652  5.374747   6.663087  0.095637   1.036054 fusion
    user02  1056 1.530301  8.905298 1.892463 11.656356  5.217800   6.774410 -0.832159  -7.826572 fusion
```

### Macro-Subject Metrics

Raw-only macro

```text
run  macro_MAE_T  macro_MAE_H  macro_RMSE_T  macro_RMSE_H  macro_MAE_mean  macro_RMSE_mean  subject_count
raw     1.723093    12.541112      2.099784     14.265805        7.132103         8.182795              3
```

Fusion macro

```text
   run  macro_MAE_T  macro_MAE_H  macro_RMSE_T  macro_RMSE_H  macro_MAE_mean  macro_RMSE_mean  subject_count
fusion      1.70727    10.952682      2.062372     13.122317        6.329976         7.592345              3
```

### By Source File

Raw-only

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 1.243429 34.851886 1.382820 34.959909 18.047658  18.171365 -1.068268 -34.851886 raw
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 1.305125 34.402135 1.466126 35.133904 17.853630  18.300015 -1.261527 -34.402135 raw
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 2.284482 17.721039 2.491472 18.103984 10.002761  10.297728 -2.284451  17.721039 raw
                                   data\raw\user03\user3_20251007_log.csv 1216 2.427366 16.237746 2.856111 17.384922  9.332556  10.120517 -2.348953 -16.236739 raw
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.278513 15.938897 1.595412 16.408175  8.608705   9.001793 -0.521196  15.938897 raw
                                           data\raw\user01\2026년\0111.txt 1853 2.474564 13.866756 2.830175 14.915516  8.170660   8.872845 -2.149966  13.866756 raw
                                           data\raw\user01\2026년\0112.txt 1688 1.929044 13.774792 2.247103 15.012520  7.851918   8.629812 -1.602282  13.774792 raw
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 1.116388 14.561191 1.323272 15.296256  7.838790   8.309764 -0.488662  14.561191 raw
                                           data\raw\user01\2026년\0324.txt 1567 2.282342 13.008806 2.338644 13.543585  7.645574   7.941114  2.282342 -13.008806 raw
                                           data\raw\user01\2026년\0120.txt 1667 1.581047 12.462556 1.799071 13.353803  7.021802   7.576437 -1.139050  12.462556 raw
                                           data\raw\user01\2026년\0323.txt 1802 1.796821 11.866918 1.894565 12.808989  6.831870   7.351777  1.711312 -11.866918 raw
                                   data\raw\user02\user2_20251012_log.csv 1056 1.359484 11.493533 1.769318 13.063079  6.426509   7.416199 -0.733317 -11.409808 raw
                                           data\raw\user01\2026년\0328.txt 1792 0.949802 11.086615 1.073615 11.783984  6.018208   6.428800  0.542367 -11.037265 raw
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.788495 10.072223 2.003019 10.188743  5.930359   6.095881 -1.456428  10.072223 raw
                                           data\raw\user01\2026년\0106.txt 1263 0.982338 10.595594 1.222040 11.399043  5.788966   6.310541  0.795439  10.595594 raw
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.579936  8.031637 1.884691  9.267385  4.805787   5.576038 -0.848433   7.984449 raw
                                           data\raw\user01\2026년\0325.txt 1706 1.027580  7.804192 1.217476  8.237933  4.415886   4.727704  0.762733  -7.755869 raw
                                           data\raw\user01\2026년\0305.txt 1489 0.934287  7.571027 1.148065  8.045949  4.252657   4.597007 -0.165071   7.556089 raw
                                       data\raw\user01\2025년_수술후\1229.txt 1095 1.100108  6.782051 1.407191  7.398312  3.941080   4.402752  0.725642  -5.660602 raw
                                           data\raw\user01\2026년\0303.txt 1736 1.036445  6.317557 1.252249  6.834473  3.677001   4.043361  0.728927  -6.251219 raw
                                           data\raw\user01\2026년\0115.txt 1609 1.368921  5.835558 1.583444  6.549810  3.602240   4.066627  0.990653  -4.961882 raw
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 0.981642  5.845643 1.293959  7.601104  3.413642   4.447531 -0.215192  -5.315233 raw
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 1.243301  5.025223 1.432094  6.962560  3.134262   4.197327  0.716031  -4.844600 raw
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 1.130217  4.544766 1.383734  5.504449  2.837491   3.444091  0.391034   3.337757 raw
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 1.085191  4.464510 1.348369  5.279522  2.774850   3.313945  0.118432   1.921993 raw
                                           data\raw\user01\2026년\0310.txt 1856 1.099295  4.187099 1.330923  5.410097  2.643197   3.370510  0.300893   3.813050 raw
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 1.024702  3.552610 1.244368  4.362812  2.288656   2.803590  0.667513  -0.943495 raw
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 0.889959  3.686148 1.107158  4.731112  2.288054   2.919135  0.167049  -2.222002 raw
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 1.130515  3.320582 1.387852  4.440611  2.225549   2.914232 -0.028022  -2.399511 raw
```

Fusion

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 1.081802 31.694290 1.286989 32.094361 16.388046  16.690675 -0.694984 -31.694290 fusion
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 2.147541 17.758520 2.313552 18.281150  9.953031  10.297351 -2.142753  17.758520 fusion
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 0.613583 18.077174 0.866819 21.697043  9.345378  11.281931 -0.312246 -17.307598 fusion
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.146428 16.015749 1.381042 16.931764  8.581089   9.156403 -0.330229  16.014496 fusion
                                   data\raw\user03\user3_20251007_log.csv 1216 2.241495 14.553267 2.648133 16.030942  8.397381   9.339538 -2.149291 -14.455142 fusion
                                           data\raw\user01\2026년\0324.txt 1567 2.370888 13.345450 2.456782 13.992563  7.858169   8.224673  2.370888 -13.345450 fusion
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 0.948490 14.749837 1.121794 15.816679  7.849164   8.469237 -0.295838  14.749837 fusion
                                           data\raw\user01\2026년\0323.txt 1802 1.830839 12.058456 1.955333 12.921006  6.944648   7.438169  1.765999 -12.052354 fusion
                                           data\raw\user01\2026년\0111.txt 1853 2.493990 11.278619 2.816370 13.336689  6.886305   8.076529 -2.104038  11.276909 fusion
                                           data\raw\user01\2026년\0112.txt 1688 1.866873 10.563476 2.207877 12.281236  6.215175   7.244556 -1.606438  10.554207 fusion
                                           data\raw\user01\2026년\0328.txt 1792 0.899835 11.141077 1.068147 11.725143  6.020456   6.396645  0.639538 -11.127203 fusion
                                           data\raw\user01\2026년\0106.txt 1263 1.144532 10.771731 1.387496 12.224091  5.958132   6.805794  1.027987  10.753248 fusion
                                           data\raw\user01\2026년\0120.txt 1667 1.527061  9.895517 1.738477 11.478690  5.711289   6.608584 -1.021687   9.678025 fusion
                                       data\raw\user01\2025년_수술후\1229.txt 1095 1.093747  9.440747 1.468578 10.052936  5.267247   5.760757  0.875791  -8.488376 fusion
                                   data\raw\user02\user2_20251012_log.csv 1056 1.530301  8.905298 1.892463 11.656356  5.217800   6.774410 -0.832159  -7.826572 fusion
                                           data\raw\user01\2026년\0325.txt 1706 1.275408  8.676977 1.482599  9.310147  4.976192   5.396373  0.878370  -8.614290 fusion
                                           data\raw\user01\2026년\0115.txt 1609 1.453916  8.062266 1.700455  8.923246  4.758091   5.311850  1.208698  -7.178855 fusion
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.468993  7.267152 1.734384  8.330708  4.368073   5.032546 -1.091598   7.222603 fusion
                                           data\raw\user01\2026년\0305.txt 1489 0.926991  7.573296 1.144912  8.218047  4.250144   4.681479 -0.216460   7.501941 fusion
                                           data\raw\user01\2026년\0303.txt 1736 1.210298  6.823870 1.416072  7.464287  4.017084   4.440180  0.799841  -6.667259 fusion
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 1.015598  6.465793 1.357155  7.722062  3.740695   4.539608 -0.079313  -5.468692 fusion
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 1.300492  6.071498 1.538279  7.734456  3.685995   4.636367  1.043755  -3.686559 fusion
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.445627  5.647022 1.738915  7.557236  3.546325   4.648075 -0.666407   4.992583 fusion
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 1.019757  5.052100 1.277492  7.558196  3.035928   4.417844  0.231842  -1.048538 fusion
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 1.059335  4.821798 1.329340  7.101984  2.940567   4.215662  0.514883   3.472768 fusion
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 1.135847  4.274645 1.404520  5.709737  2.705246   3.557128  0.426920   2.075343 fusion
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 0.862285  4.413485 1.043127  5.432285  2.637885   3.237706  0.355396  -1.468289 fusion
                                           data\raw\user01\2026년\0310.txt 1856 1.115239  3.907860 1.311619  5.111686  2.511549   3.211652  0.488806   3.413156 fusion
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 1.020265  3.977545 1.254546  5.730859  2.498905   3.492702  0.820832  -0.406977 fusion
```

### By Reconstruction Quality

Raw-only

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
unknown_requires_manual_check  2272 1.931027 14.032689 2.412661 15.526535  7.981858   8.969598 -1.598023 -13.993236 raw
                           NA 42237 1.382428  9.892058 1.673923 12.349412  5.637243   7.011668 -0.079717   1.344639 raw
```

Fusion

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
unknown_requires_manual_check  2272 1.910940 11.928155 2.327623 14.166710  6.919548   8.247167 -1.537103 -11.374257 fusion
                           NA 42237 1.350013  9.399482 1.646521 11.679652  5.374747   6.663087  0.095637   1.036054 fusion
```

### Target Distribution By Split

Split summary

```text
split      n  T_min    T_mean    T_std  T_max  T_q0  T_q5  T_q25   T_q50  T_q75  T_q95  T_q100  H_min    H_mean     H_std  H_max  H_q0      H_q5     H_q25  H_q50  H_q75  H_q95  H_q100
train 193135   19.0 25.932593 1.805512   32.0  19.0  23.0 24.425 26.0000   27.0   29.0    32.0   15.0 27.281983 10.345518   80.0  15.0 15.000000 20.000000   26.0   32.0   45.0    80.0
  val  41744   21.0 25.503485 1.652458   30.0  21.0  23.0 24.000 25.2375   27.0   28.0    30.0   15.0 30.497631 11.170799   79.0  15.0 15.001413 23.000000   30.0   35.0   49.0    79.0
 test  44509   20.0 26.240009 1.958056   32.0  20.0  23.0 25.000 26.0000   28.0   29.0    32.0   15.0 29.222748 12.869148   78.0  15.0 15.000000 16.003737   30.0   36.0   55.0    78.0
```

Subject x split summary

```text
split      n  T_min    T_mean    T_std  T_max  T_q0  T_q5  T_q25  T_q50  T_q75  T_q95  T_q100  H_min    H_mean     H_std  H_max  H_q0      H_q5     H_q25  H_q50  H_q75   H_q95  H_q100 subject_id
train 185637   19.0 25.843222 1.750360   31.0  19.0  23.0   24.0   26.0 27.000   29.0    31.0   15.0 26.337969  9.299015  80.00  15.0 15.000000 20.000000 25.525 32.000 39.0000   80.00     user01
train   4755   24.0 27.420988 1.673313   32.0  24.0  25.0   26.0   27.0 29.000   30.0    32.0   38.0 52.041015  8.128726  70.65  38.0 41.000000 45.000000 51.100 56.750 68.0000   70.65     user02
train   2743   28.0 29.400802 0.959273   31.0  28.0  28.0   29.0   29.0 30.000   31.0    31.0   43.0 48.249807  2.589941  57.00  43.0 45.000000 46.000000 48.000 50.000 54.0000   57.00     user03
  val  40699   21.0 25.511288 1.670480   30.0  21.0  23.0   24.0   26.0 27.000   28.0    30.0   15.0 29.732899 10.194871  79.00  15.0 15.001413 23.000000 29.000 34.000 47.0000   79.00     user01
  val   1045   25.0 25.199617 0.550984   28.0  25.0  25.0   25.0   25.0 25.000   26.6    28.0   44.0 60.281196  5.199540  67.55  44.0 48.400000 57.000000 63.000 64.000 65.0000   67.55     user02
 test  42237   20.0 26.100554 1.876796   30.0  20.0  23.0   25.0   26.0 28.000   29.0    30.0   15.0 27.936969 11.894892  78.00  15.0 15.000000 16.003737 30.000 35.000 43.2525   78.00     user01
 test   1056   25.0 27.823295 1.481057   31.0  25.0  26.0   27.0   28.0 29.000   30.0    31.0   45.0 53.214347  3.646362  63.00  45.0 47.987500 50.000000 54.000 56.000 58.0000   63.00     user02
 test   1216   28.0 29.708923 1.093894   32.0  28.0  28.0   29.0   30.0 30.925   31.0    32.0   46.0 53.048684  3.309421  58.00  46.0 47.000000 51.000000 53.000 55.125 58.0000   58.00     user03
```

### Prediction Bias

Raw-only prediction distribution

```text
run subject_id     n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max    bias_T     bias_H
raw        all 44509      26.240009      1.958056          20.0          32.0      26.082788      0.941305     24.192711     29.564613      29.222748     12.869148          15.0          78.0      29.784452      4.901042     18.920815     57.197411 -0.157221   0.561704
raw     user01 42237      26.100554      1.876796          20.0          30.0      26.020837      0.905650     24.192711     29.388502      27.936969     11.894892          15.0          78.0      29.281608      4.285317     18.920815     57.197411 -0.079717   1.344639
raw     user02  1056      27.823295      1.481057          25.0          31.0      27.089979      0.626272     25.088739     28.692671      53.214347      3.646362          45.0          63.0      41.804538      5.186974     25.226704     55.655251 -0.733317 -11.409808
raw     user03  1216      29.708923      1.093894          28.0          32.0      27.359970      0.978166     24.868607     29.564613      53.048684      3.309421          46.0          58.0      36.811945      5.860227     25.093754     50.175613 -2.348953 -16.236739
```

Fusion prediction distribution

```text
   run subject_id     n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max    bias_T     bias_H
fusion        all 44509      26.240009      1.958056          20.0          32.0      26.252301      0.942433     23.051130     31.171585      29.222748     12.869148          15.0          78.0      29.625307      7.412097      8.991447     74.435577  0.012292   0.402559
fusion     user01 42237      26.100554      1.876796          20.0          30.0      26.196191      0.914097     23.051130     31.171585      27.936969     11.894892          15.0          78.0      28.973023      6.760812      8.991447     74.435577  0.095637   1.036054
fusion     user02  1056      27.823295      1.481057          25.0          31.0      26.991136      0.656069     24.954966     28.941208      53.214347      3.646362          45.0          63.0      45.387775      8.584906     23.064987     73.631546 -0.832159  -7.826572
fusion     user03  1216      29.708923      1.093894          28.0          32.0      27.559632      0.905772     25.000860     30.527367      53.048684      3.309421          46.0          58.0      38.593542      6.949366     14.750138     59.530739 -2.149291 -14.455142
```

### Naive Baseline Comparison

Naive baselines vs trained models

```text
                  baseline    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean
               global_mean 1.586346 10.404066 1.982041 13.014666  5.995206   7.498354
             global_median 1.563434 10.594129 1.972710 13.266540  6.078782   7.619625
subject_mean_analysis_only 1.519999  9.388024 1.869912 11.746014  5.454011   6.807963
       humidity_naive_mean 1.586346 10.404066 1.982041 13.014666  5.995206   7.498354
```

### Optional Previous-Run Comparison

Previous/current comparison

```text
      label    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean macro_MAE_mean macro_RMSE_mean
   prev_raw 1.481786 10.309250 1.827404 12.767138  5.895518   7.297271           None            None
prev_fusion 1.533473 10.018404 1.877610 12.146246  5.775939   7.011928           None            None
```

### Normalization Audit

- Raw FSR normalization: No explicit normalization or standardization. Raw FSR values are passed as float tensors in channel-first shape.
- Movement feature normalization: No train-fit scaler. Precomputed movement features are loaded as-is.
- Target normalization: Train-only standardization is enabled when target_scaler.json exists; otherwise original-unit targets are optimized directly.
- Train-only scaler fit: When enabled, target mean/std are fit on the train split only and saved to target_scaler.json.
- Inverse transform before metrics: When enabled, predictions are inverse-transformed back to original units before final metrics are computed.
- Raw run target normalization enabled: True
- Fusion run target normalization enabled: True

### Movement Feature Audit

- Row count matches meta.csv: True
- Total NaN count: 0
- Total infinite count: 0
- Nearly constant features: []
- Extremely skewed features: []

Movement feature statistics

```text
              feature      min       mean        std         max          q05        q95
            intensity 0.000000 148.339537 149.044337 2498.842105 6.421053e+00 425.210526
          variability 0.000000 105.182923 172.045292 5229.500000 2.000000e+00 353.500000
      event_frequency 0.000000   0.143303   0.114332    0.473684 0.000000e+00   0.368421
     direction_change 0.000000   0.029579   0.059635    0.605263 0.000000e+00   0.157895
     direction_amount 0.000000   0.012055   0.014940    0.392218 3.096938e-16   0.038639
       norm_intensity 0.000000   0.041116   0.048365    0.999897 1.388847e-03   0.116127
     norm_variability 0.000000   0.027980   0.043315    0.761594 3.677372e-04   0.094665
 norm_event_frequency 0.000000   0.143303   0.114332    0.473684 0.000000e+00   0.368421
norm_direction_change 0.000000   0.029579   0.059635    0.605263 0.000000e+00   0.157895
norm_direction_amount 0.000000   0.012047   0.014899    0.373270 3.096938e-16   0.038620
       movement_score 0.000000   0.047386   0.033814    0.606991 4.781704e-03   0.105913
        comfort_score 0.164474   0.256264   0.076992    0.999983 1.720690e-01   0.391001
```

Movement feature split/subject summary

```text
split subject_id      n  movement_score_mean  movement_score_std  comfort_score_mean  comfort_score_std
 test     user01  42237             0.046020            0.034696            0.253772           0.078597
 test     user02   1056             0.054170            0.029487            0.269898           0.065716
 test     user03   1216             0.032149            0.032457            0.225934           0.071337
train     user01 185637             0.047747            0.033669            0.256898           0.076894
train     user02   4755             0.055942            0.029637            0.273700           0.067381
train     user03   2743             0.038387            0.034542            0.238673           0.077888
  val     user01  40699             0.046725            0.033736            0.254975           0.076536
  val     user02   1045             0.059902            0.031313            0.282783           0.072536
```

Movement correlation audit

```text
              feature      target  pearson_r
            intensity temperature   0.008454
            intensity    humidity  -0.155841
            intensity     error_t  -0.112841
            intensity     error_h   0.105153
          variability temperature   0.013835
          variability    humidity  -0.107554
          variability     error_t  -0.080061
          variability     error_h   0.084700
      event_frequency temperature   0.020351
      event_frequency    humidity  -0.029101
      event_frequency     error_t  -0.007328
      event_frequency     error_h   0.049865
     direction_change temperature  -0.037309
     direction_change    humidity   0.030417
     direction_change     error_t   0.001598
     direction_change     error_h   0.027868
     direction_amount temperature  -0.209496
     direction_amount    humidity  -0.080237
     direction_amount     error_t   0.066226
     direction_amount     error_h  -0.054604
       norm_intensity temperature  -0.143069
       norm_intensity    humidity  -0.072913
       norm_intensity     error_t   0.040092
       norm_intensity     error_h  -0.007630
     norm_variability temperature  -0.091663
     norm_variability    humidity  -0.064794
     norm_variability     error_t   0.017654
     norm_variability     error_h   0.014826
 norm_event_frequency temperature   0.020351
 norm_event_frequency    humidity  -0.029101
 norm_event_frequency     error_t  -0.007328
 norm_event_frequency     error_h   0.049865
norm_direction_change temperature  -0.037309
norm_direction_change    humidity   0.030417
norm_direction_change     error_t   0.001598
norm_direction_change     error_h   0.027868
norm_direction_amount temperature  -0.209884
norm_direction_amount    humidity  -0.080455
norm_direction_amount     error_t   0.066303
norm_direction_amount     error_h  -0.054664
       movement_score temperature  -0.097495
       movement_score    humidity  -0.056427
       movement_score     error_t   0.021484
       movement_score     error_h   0.031947
        comfort_score temperature  -0.088757
        comfort_score    humidity  -0.047799
        comfort_score     error_t   0.016524
        comfort_score     error_h   0.026501
```

### Training Curve Audit

- Raw-only: {"best_epoch": 17, "train_loss_at_best": 0.9142085077746814, "val_loss_at_best": 0.8668271002427834, "train_loss_last": 0.8560928216833152, "val_loss_last": 0.8910397962644333, "epochs_ran": 27, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": -0.04738140753189801, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.1798778748594514, "val_MAE_H_at_best": 7.873578082331756, "val_MAE_mean_at_best": 4.526727978595604}
- Fusion: {"best_epoch": 34, "train_loss_at_best": 0.7831363410349713, "val_loss_at_best": 0.8556541028182681, "train_loss_last": 0.7322460077456291, "val_loss_last": 0.9141227664743982, "epochs_ran": 44, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 0.07251776178329683, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.182952057086174, "val_MAE_H_at_best": 7.797014180386647, "val_MAE_mean_at_best": 4.4899831187364105}

## Next Recommended Fix

- First test train-only target normalization for temperature/humidity and re-run `tcn_raw_w40` plus `tcn_movement_fusion_v5d_w40` before any wider sweep.
