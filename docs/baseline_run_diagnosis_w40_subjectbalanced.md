# Baseline Run Diagnosis W40

## Executive Summary

- Raw-only `MAE_mean=6.5687`, `RMSE_mean=8.0511`
- Fusion `MAE_mean=6.4229`, `RMSE_mean=7.9804`
- `improvement_pct=2.22%` relative to raw-only on `MAE_mean`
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
    user03  1216 2.134668 13.730217 2.505232 14.868897  7.932442   8.687065 -2.024564 -13.683776 raw
    user01 42237 1.459274 11.641493 1.758213 14.366008  6.550383   8.062111  0.408462   4.117547 raw
    user02  1056 1.219250 10.240873 1.622126 11.694897  5.730062   6.658511 -0.445626  -9.914635 raw
```

Fusion

```text
subject_id     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
    user03  1216 1.937238 12.413634 2.351223 13.991140  7.175436   8.171181 -1.818585 -12.323329 fusion
    user01 42237 1.530400 11.368640 1.861268 14.194418  6.449520   8.027843  0.705324   4.531583 fusion
    user02  1056 1.320240  7.661105 1.611776  9.141931  4.490673   5.376853 -0.013982  -6.262429 fusion
```

### By Source File

Raw-only

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 1.384448 33.549403 1.631815 34.610303 17.466925  18.121059 -1.241685 -33.549403 raw
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 1.097635 33.314235 1.197013 33.580118 17.205935  17.388566 -0.866324 -33.314235 raw
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 1.822092 22.424905 2.062361 22.954959 12.123499  12.508660 -1.731900  22.424905 raw
                                           data\raw\user01\2026년\0111.txt 1853 1.819074 19.540659 2.171068 20.553654 10.679867  11.362361 -1.336220  19.540659 raw
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.226453 19.492589 1.506026 20.459778 10.359521  10.982902 -0.221936  19.492589 raw
                                           data\raw\user01\2026년\0112.txt 1688 1.524597 19.136243 1.840127 20.479375 10.330420  11.159751 -0.909782  19.127673 raw
                                           data\raw\user01\2026년\0120.txt 1667 1.359116 17.874159 1.633322 19.167563  9.616637  10.400442 -0.405554  17.852150 raw
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 1.097033 17.543489 1.308743 18.669216  9.320261   9.988980 -0.232394  17.543489 raw
                                   data\raw\user03\user3_20251007_log.csv 1216 2.134668 13.730217 2.505232 14.868897  7.932442   8.687065 -2.024564 -13.683776 raw
                                           data\raw\user01\2026년\0324.txt 1567 2.922223 12.183432 2.976956 12.982237  7.552827   7.979597  2.922223 -12.176018 raw
                                           data\raw\user01\2026년\0106.txt 1263 1.292143 13.548426 1.604069 14.787581  7.420284   8.195825  1.043792  13.548426 raw
                                           data\raw\user01\2026년\0323.txt 1802 2.311835 11.827388 2.414159 12.846734  7.069612   7.630446  2.290131 -11.497936 raw
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.506914 11.571953 1.885950 13.170883  6.539433   7.528417 -0.226271  11.552226 raw
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.256022 11.420516 1.503467 11.547230  6.338269   6.525348 -0.814744  11.420516 raw
                                           data\raw\user01\2026년\0328.txt 1792 1.297249 10.812627 1.457969 11.666565  6.054938   6.562267  1.102503 -10.740216 raw
                                   data\raw\user02\user2_20251012_log.csv 1056 1.219250 10.240873 1.622126 11.694897  5.730062   6.658511 -0.445626  -9.914635 raw
                                           data\raw\user01\2026년\0325.txt 1706 1.471842  7.940413 1.676435  8.459395  4.706127   5.067915  1.325280  -7.587678 raw
                                           data\raw\user01\2026년\0305.txt 1489 0.946078  8.214116 1.255153  9.195916  4.580097   5.225534  0.375445   8.189056 raw
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 1.300424  7.537592 1.578367  9.113246  4.419008   5.345807  0.624083   6.597751 raw
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 1.195881  6.869932 1.476882  7.939603  4.032906   4.708243  0.422520   5.097211 raw
                                           data\raw\user01\2026년\0303.txt 1736 1.508170  6.243116 1.719830  6.804607  3.875643   4.262218  1.365858  -5.540998 raw
                                       data\raw\user01\2025년_수술후\1229.txt 1095 1.562566  6.049069 1.978886  6.767869  3.805818   4.373378  1.451105  -0.473342 raw
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 1.532854  5.876322 1.795417  7.134653  3.704588   4.465035  1.089893  -1.128498 raw
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 1.282255  6.105518 1.559656  6.735749  3.693886   4.147703  1.032221   2.644697 raw
                                           data\raw\user01\2026년\0115.txt 1609 1.710648  4.742775 2.039919  5.977594  3.226711   4.008756  1.464686  -1.595899 raw
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 1.044502  5.283179 1.380637  6.726675  3.163841   4.053656  0.215210  -1.535386 raw
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 1.000714  5.311763 1.275995  6.141997  3.156238   3.708996  0.391966   1.636112 raw
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 1.146409  4.687081 1.456348  5.606901  2.916745   3.531624  0.395658   1.279783 raw
                                           data\raw\user01\2026년\0310.txt 1856 1.332513  4.055729 1.510099  5.610360  2.694121   3.560229  0.861883   3.811321 raw
```

Fusion

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 1.075380 31.123063 1.276769 33.160403 16.099222  17.218586 -0.708161 -31.123063 fusion
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 0.923722 30.662357 1.076106 30.963484 15.793039  16.019795 -0.177638 -30.662357 fusion
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 1.769425 22.212632 1.995124 22.715107 11.991029  12.355115 -1.763308  22.209234 fusion
                                           data\raw\user01\2026년\0111.txt 1853 1.772258 19.940508 2.067384 21.243466 10.856383  11.655425 -0.983565  19.940508 fusion
                                           data\raw\user01\2026년\0112.txt 1688 1.273613 20.164226 1.527619 21.865971 10.718920  11.696795 -0.546483  20.063043 fusion
                                           data\raw\user01\2026년\0120.txt 1667 1.018941 19.711237 1.373608 20.836195 10.365089  11.104901 -0.003184  19.670263 fusion
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.274585 18.432371 1.529933 19.546292  9.853478  10.538113 -0.008027  18.430475 fusion
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 0.966410 16.536482 1.153873 17.729269  8.751446   9.441571 -0.041282  16.530665 fusion
                                           data\raw\user01\2026년\0106.txt 1263 1.263831 13.300000 1.498047 14.664107  7.281916   8.081077  1.164482  13.292742 fusion
                                   data\raw\user03\user3_20251007_log.csv 1216 1.937238 12.413634 2.351223 13.991140  7.175436   8.171181 -1.818585 -12.323329 fusion
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.391113 12.736559 1.758377 14.477748  7.063836   8.118063  0.060671  12.648831 fusion
                                           data\raw\user01\2026년\0324.txt 1567 3.397434 10.388592 3.446778 11.260268  6.893013   7.353523  3.397434 -10.336878 fusion
                                           data\raw\user01\2026년\0323.txt 1802 2.776471  9.703861 2.901542 11.029558  6.240166   6.965550  2.776238  -9.410864 fusion
                                           data\raw\user01\2026년\0305.txt 1489 1.039178 10.104306 1.467173 10.735480  5.571742   6.101327  0.873282  10.104306 fusion
                                           data\raw\user01\2026년\0328.txt 1792 1.652311  9.245996 1.870316 10.104608  5.449154   5.987462  1.604272  -9.087605 fusion
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.385782  9.328290 1.677416  9.894225  5.357036   5.785820 -0.865143   9.328039 fusion
                                   data\raw\user02\user2_20251012_log.csv 1056 1.320240  7.661105 1.611776  9.141931  4.490673   5.376853 -0.013982  -6.262429 fusion
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 1.266694  7.256176 1.585471  8.830966  4.261435   5.208219  0.813691   5.680974 fusion
                                       data\raw\user01\2025년_수술후\1229.txt 1095 1.786761  6.695076 2.079120  7.867164  4.240919   4.973142  1.769424   0.467894 fusion
                                           data\raw\user01\2026년\0115.txt 1609 2.018139  6.269015 2.330694  7.493252  4.143577   4.911973  1.909233  -0.463530 fusion
                                           data\raw\user01\2026년\0325.txt 1706 1.800566  6.425627 2.037168  7.022126  4.113097   4.529647  1.775170  -5.787265 fusion
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 1.168994  6.680373 1.466993  8.094688  3.924684   4.780841  0.629469   4.092969 fusion
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 1.549490  5.952003 1.849530  7.464490  3.750746   4.657010  1.284374  -2.623538 fusion
                                           data\raw\user01\2026년\0310.txt 1856 1.604730  5.477020 1.841179  6.859264  3.540875   4.350221  1.313326   5.153483 fusion
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 1.242903  5.487087 1.498776  6.304683  3.364995   3.901729  1.083066   1.642016 fusion
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 1.003542  5.488381 1.241879  6.667323  3.245961   3.954601  0.612388   0.774795 fusion
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 0.955211  5.515654 1.266018  7.136338  3.235432   4.201178  0.137453  -2.575116 fusion
                                           data\raw\user01\2026년\0303.txt 1736 1.879099  4.442188 2.079777  5.042871  3.160643   3.561324  1.808618  -3.458831 fusion
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 1.171173  4.686224 1.488633  5.746321  2.928699   3.617477  0.619192   1.288202 fusion
```

### By Reconstruction Quality

Raw-only

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
unknown_requires_manual_check  2272 1.709192 12.108409 2.140579 13.486888  6.908801   7.813734 -1.290692 -11.931922 raw
                           NA 42237 1.459274 11.641493 1.758213 14.366008  6.550383   8.062111  0.408462   4.117547 raw
```

Fusion

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T    bias_H    run
                           NA 42237 1.530400 11.368640 1.861268 14.194418  6.449520   8.027843  0.705324  4.531583 fusion
unknown_requires_manual_check  2272 1.650464 10.204712 2.041132 11.983878  5.927588   7.012505 -0.979826 -9.506291 fusion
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
raw        all 44509      26.240009      1.958056          20.0          32.0      26.561735      0.985654     24.066990     31.269897      29.222748     12.869148          15.0          78.0      32.521036      6.551736     11.710136     63.421082  0.321727   3.298288
raw     user01 42237      26.100554      1.876796          20.0          30.0      26.509015      0.963775     24.066990     31.269897      27.936969     11.894892          15.0          78.0      32.054515      6.267518     11.710136     63.421082  0.408462   4.117547
raw     user02  1056      27.823295      1.481057          25.0          31.0      27.377669      0.765420     24.848349     29.054379      53.214347      3.646362          45.0          63.0      43.299712      5.542673     28.453598     59.732887 -0.445626  -9.914635
raw     user03  1216      29.708923      1.093894          28.0          32.0      27.684359      0.923553     25.098392     29.884949      53.048684      3.309421          46.0          58.0      39.364908      4.978554     26.906719     53.884224 -2.024564 -13.683776
```

Fusion prediction distribution

```text
   run subject_id     n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max    bias_T     bias_H
fusion        all 44509      26.240009      1.958056          20.0          32.0      26.859312      0.820340     23.494772     30.854088      29.222748     12.869148          15.0          78.0      33.037756      6.987884      4.991577     62.373581  0.619304   3.815008
fusion     user01 42237      26.100554      1.876796          20.0          30.0      26.805878      0.789927     23.494772     30.854088      27.936969     11.894892          15.0          78.0      32.468552      6.535676      4.991577     62.373581  0.705324   4.531583
fusion     user02  1056      27.823295      1.481057          25.0          31.0      27.809313      0.694058     25.235609     29.341585      53.214347      3.646362          45.0          63.0      46.951918      5.273681     32.968254     60.340942 -0.013982  -6.262429
fusion     user03  1216      29.708923      1.093894          28.0          32.0      27.890337      0.770810     25.831718     29.448597      53.048684      3.309421          46.0          58.0      40.725355      6.404534     19.100883     54.834114 -1.818585 -12.323329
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
            intensity     error_t  -0.065019
            intensity     error_h   0.134321
          variability temperature   0.013835
          variability    humidity  -0.107554
          variability     error_t  -0.047442
          variability     error_h   0.106923
      event_frequency temperature   0.020351
      event_frequency    humidity  -0.029101
      event_frequency     error_t  -0.000084
      event_frequency     error_h   0.054766
     direction_change temperature  -0.037309
     direction_change    humidity   0.030417
     direction_change     error_t   0.049170
     direction_change     error_h   0.067082
     direction_amount temperature  -0.209496
     direction_amount    humidity  -0.080237
     direction_amount     error_t   0.083277
     direction_amount     error_h  -0.079849
       norm_intensity temperature  -0.143069
       norm_intensity    humidity  -0.072913
       norm_intensity     error_t   0.072188
       norm_intensity     error_h   0.009190
     norm_variability temperature  -0.091663
     norm_variability    humidity  -0.064794
     norm_variability     error_t   0.046929
     norm_variability     error_h   0.033666
 norm_event_frequency temperature   0.020351
 norm_event_frequency    humidity  -0.029101
 norm_event_frequency     error_t  -0.000084
 norm_event_frequency     error_h   0.054766
norm_direction_change temperature  -0.037309
norm_direction_change    humidity   0.030417
norm_direction_change     error_t   0.049170
norm_direction_change     error_h   0.067082
norm_direction_amount temperature  -0.209884
norm_direction_amount    humidity  -0.080455
norm_direction_amount     error_t   0.083402
norm_direction_amount     error_h  -0.079977
       movement_score temperature  -0.097495
       movement_score    humidity  -0.056427
       movement_score     error_t   0.061220
       movement_score     error_h   0.055993
        comfort_score temperature  -0.088757
        comfort_score    humidity  -0.047799
        comfort_score     error_t   0.055323
        comfort_score     error_h   0.053627
```

### Training Curve Audit

- Raw-only: {"best_epoch": 5, "train_loss_at_best": 0.8680200631255346, "val_loss_at_best": 1.093368393119152, "train_loss_last": 0.6967219207460517, "val_loss_last": 1.2034969577883805, "epochs_ran": 15, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 0.22534832999361742, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.4399593621663729, "val_MAE_H_at_best": 8.90919503431386, "val_MAE_mean_at_best": 5.174577198240117}
- Fusion: {"best_epoch": 4, "train_loss_at_best": 1.0272456003340664, "val_loss_at_best": 1.1869113298087586, "train_loss_last": 0.8280719116823563, "val_loss_last": 1.2549040414756392, "epochs_ran": 14, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 0.15966572947469215, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.6116438438811034, "val_MAE_H_at_best": 8.745590750332214, "val_MAE_mean_at_best": 5.178617297106658}

## Next Recommended Fix

- First test train-only target normalization for temperature/humidity and re-run `tcn_raw_w40` plus `tcn_movement_fusion_v5d_w40` before any wider sweep.
