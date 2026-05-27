# Baseline Run Diagnosis W40

## Executive Summary

- Raw-only `MAE_mean=5.8955`, `RMSE_mean=7.2973`
- Fusion `MAE_mean=5.7759`, `RMSE_mean=7.0119`
- `improvement_pct=2.03%` relative to raw-only on `MAE_mean`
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
    user03  1216 3.325213 22.519265 3.540503 23.150931 12.922239  13.345717 -3.325213 -22.519265 raw
    user02  1056 1.590380 16.842642 2.019696 18.587486  9.216511  10.303591 -1.324647 -16.842434 raw
    user01 42237 1.425999  9.794378 1.748189 12.153167  5.610188   6.950678 -0.114355  -0.288594 raw
```

Fusion

```text
subject_id     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
    user03  1216 3.164331 20.944806 3.461539 21.649968 12.054569  12.555754 -3.164331 -20.944806 fusion
    user02  1056 1.651129 15.158138 2.016928 17.143888  8.404634   9.580408 -0.917459 -15.021318 fusion
    user01 42237 1.483579  9.575332 1.807867 11.602778  5.529455   6.705322 -0.090272  -0.871254 fusion
```

### By Source File

Raw-only

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 1.806764 39.833225 1.950038 39.917910 20.819994  20.933974 -1.754630 -39.833225 raw
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 1.507263 37.753629 1.670168 38.196100 19.630446  19.933134 -1.471285 -37.753629 raw
                                   data\raw\user03\user3_20251007_log.csv 1216 3.325213 22.519265 3.540503 23.150931 12.922239  13.345717 -3.325213 -22.519265 raw
                                   data\raw\user02\user2_20251012_log.csv 1056 1.590380 16.842642 2.019696 18.587486  9.216511  10.303591 -1.324647 -16.842434 raw
                                           data\raw\user01\2026년\0324.txt 1567 2.849858 13.457806 2.898404 14.066342  8.153832   8.482373  2.849858 -13.457806 raw
                                           data\raw\user01\2026년\0112.txt 1688 1.727482 14.476030 2.023297 15.281287  8.101756   8.652292 -1.485665  14.476030 raw
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 2.984339 12.990315 3.074122 13.089423  7.987327   8.081773 -2.984339  12.990315 raw
                                           data\raw\user01\2026년\0111.txt 1853 2.387100 13.477058 2.690547 13.949106  7.932079   8.319827 -1.985822  13.477058 raw
                                           data\raw\user01\2026년\0323.txt 1802 2.286493 12.567134 2.397357 13.482184  7.426814   7.939771  2.247415 -12.558795 raw
                                           data\raw\user01\2026년\0120.txt 1667 1.383661 12.850985 1.561208 13.473577  7.117323   7.517393 -0.973504  12.850985 raw
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.349961 12.546571 1.672476 12.692079  6.948266   7.182278 -1.090068  12.546571 raw
                                           data\raw\user01\2026년\0328.txt 1792 1.300961 11.637540 1.448307 12.333165  6.469251   6.890736  1.133659 -11.611447 raw
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 1.132604 11.410938 1.370034 11.657229  6.271771   6.513631 -0.958272  11.410938 raw
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.454470 10.946178 1.676228 10.950686  6.200324   6.313457 -1.079918  10.946178 raw
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 1.185534  9.315062 1.413663  9.777754  5.250298   5.595709 -0.787583  -9.216462 raw
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.506946  8.401954 1.758883  9.119566  4.954450   5.439225 -0.796738   8.401954 raw
                                           data\raw\user01\2026년\0325.txt 1706 1.416646  8.417686 1.595805  8.855452  4.917166   5.225629  1.261724  -8.368693 raw
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 0.775946  8.193267 1.078345  8.708581  4.484607   4.893463  0.251244  -8.193267 raw
                                           data\raw\user01\2026년\0303.txt 1736 1.405745  6.866834 1.577711  7.313481  4.136289   4.445596  1.222824  -6.864893 raw
                                           data\raw\user01\2026년\0106.txt 1263 0.646121  7.409217 0.782348  7.637628  4.027669   4.209988  0.255163   7.409217 raw
                                           data\raw\user01\2026년\0305.txt 1489 0.906095  6.887817 1.177116  7.301461  3.896956   4.239289  0.335224   6.770225 raw
                                       data\raw\user01\2025년_수술후\1229.txt 1095 1.051878  6.011983 1.416069  6.394881  3.531930   3.905475  0.919895  -5.416860 raw
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 0.934224  5.765530 1.235094  6.568172  3.349877   3.901633 -0.414452  -5.675520 raw
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 0.780705  5.508806 1.023876  6.016703  3.144755   3.520290 -0.424698  -5.373412 raw
                                           data\raw\user01\2026년\0115.txt 1609 1.467264  4.478354 1.693539  5.091075  2.972809   3.392307  1.249971  -3.953412 raw
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 0.691970  4.945387 0.889168  5.403269  2.818678   3.146219  0.072458  -4.712325 raw
                                           data\raw\user01\2026년\0310.txt 1856 1.352064  3.705590 1.531998  4.958295  2.528827   3.245146  0.843954   3.038996 raw
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 0.917914  2.764363 1.317685  3.180746  1.841138   2.249216 -0.338079  -1.038090 raw
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 0.865602  2.045755 1.179438  2.517106  1.455678   1.848272 -0.259883  -0.471788 raw
```

Fusion

```text
                                                              source_file    n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
data\raw\user01\2025년_수술전\demo_user01_20250831T211500_20250901T015416.txt  626 1.445540 37.677204 1.639614 37.842333 19.561372  19.740974 -1.327320 -37.677204 fusion
data\raw\user01\2025년_수술전\demo_user01_20250826T211016_20250827T015655.txt  781 1.275929 33.154427 1.455703 33.653787 17.215178  17.554745 -1.188194 -33.154427 fusion
                                   data\raw\user03\user3_20251007_log.csv 1216 3.164331 20.944806 3.461539 21.649968 12.054569  12.555754 -3.164331 -20.944806 fusion
                                           data\raw\user01\2026년\0324.txt 1567 2.973807 13.889335 3.011443 14.452108  8.431571   8.731776  2.973807 -13.889335 fusion
                                   data\raw\user02\user2_20251012_log.csv 1056 1.651129 15.158138 2.016928 17.143888  8.404634   9.580408 -0.917459 -15.021318 fusion
                                   data\raw\user01\2025년_수술후\1117_log.txt 1745 2.867724 12.925543 2.976808 13.140422  7.896634   8.058615 -2.867724  12.925543 fusion
                                           data\raw\user01\2026년\0323.txt 1802 2.441657 12.879090 2.548651 13.828306  7.660373   8.188479  2.416406 -12.878424 fusion
                                           data\raw\user01\2026년\0111.txt 1853 2.602558 11.603459 2.892353 11.770559  7.103009   7.331456 -2.205957  11.603459 fusion
                                           data\raw\user01\2026년\0112.txt 1688 1.891890 11.905050 2.208349 12.270118  6.898470   7.239233 -1.640443  11.900064 fusion
                                           data\raw\user01\2026년\0120.txt 1667 1.520065 12.080373 1.729756 12.648091  6.800219   7.188923 -1.096636  12.072108 fusion
                                           data\raw\user01\2026년\0328.txt 1792 1.398786 12.175549 1.558572 12.792771  6.787167   7.175671  1.269024 -12.174388 fusion
                                   data\raw\user01\2025년_수술후\1204_log.txt 1818 1.390113 11.765281 1.694412 12.049969  6.577697   6.872190 -1.039989  11.765281 fusion
                                   data\raw\user01\2025년_수술후\1202_log.txt 1763 1.139387 10.705251 1.381651 11.095614  5.922319   6.238632 -0.912319  10.705251 fusion
                                       data\raw\user01\2025년_수술후\1226.txt 1836 1.661296  9.645254 1.878294 10.074768  5.653275   5.976531 -1.366702   9.645254 fusion
                                   data\raw\user01\2025년_수술후\1123_log.txt  926 1.246353  9.767350 1.492775 10.438395  5.506851   5.965585 -0.846823  -9.548066 fusion
                                           data\raw\user01\2026년\0325.txt 1706 1.480887  9.069103 1.662604  9.490954  5.274995   5.576779  1.383672  -9.063555 fusion
                                   data\raw\user01\2025년_수술후\1207_log.txt 1823 0.897101  8.315515 1.173583  9.105514  4.606308   5.139548  0.345203  -8.165663 fusion
                                       data\raw\user01\2025년_수술후\1231.txt 1713 1.529469  7.423645 1.774135  8.156494  4.476557   4.965314 -0.862563   7.289255 fusion
                                           data\raw\user01\2026년\0303.txt 1736 1.504281  7.233887 1.683980  7.733040  4.369084   4.708510  1.359868  -7.219071 fusion
                                       data\raw\user01\2025년_수술후\1229.txt 1095 0.966011  6.963059 1.307481  7.367386  3.964535   4.337434  0.720941  -6.867239 fusion
                                           data\raw\user01\2026년\0106.txt 1263 0.728846  7.012879 0.908969  7.504300  3.870863   4.206635  0.277514   6.998130 fusion
                                   data\raw\user01\2025년_수술후\1130_log.txt 1837 0.982260  6.674688 1.243486  7.559011  3.828474   4.401249 -0.400177  -5.680325 fusion
                                           data\raw\user01\2026년\0305.txt 1489 0.965696  6.285621 1.299596  6.687257  3.625659   3.993426  0.469484   6.174048 fusion
                                           data\raw\user01\2026년\0115.txt 1609 1.424514  5.664147 1.646486  6.306943  3.544331   3.976715  1.182390  -5.280424 fusion
                                   data\raw\user01\2025년_수술후\1111_log.txt 1828 0.801401  5.904382 1.027938  6.573553  3.352891   3.800746 -0.411155  -5.677713 fusion
                                   data\raw\user01\2025년_수술후\1122_log.txt  943 0.717588  5.260451 0.909786  5.896925  2.989019   3.403355  0.064710  -4.903132 fusion
                                           data\raw\user01\2026년\0310.txt 1856 1.441402  3.469517 1.643673  4.660448  2.455459   3.152061  0.970545   2.728739 fusion
                                   data\raw\user01\2025년_수술후\1215_log.txt 1672 0.945048  3.712230 1.277058  4.281273  2.328639   2.779166 -0.267473  -2.026090 fusion
                                   data\raw\user01\2025년_수술후\1212_log.txt 1803 0.885607  2.958717 1.178052  3.446257  1.922162   2.312154 -0.223919  -0.993118 fusion
```

### By Reconstruction Quality

Raw-only

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H run
unknown_requires_manual_check  2272 2.518882 19.880834 2.933413 21.152703 11.199858  12.043058 -2.395372 -19.880738 raw
                           NA 42237 1.425999  9.794378 1.748189 12.153167  5.610188   6.950678 -0.114355  -0.288594 raw
```

Fusion

```text
       reconstruction_quality     n    MAE_T     MAE_H   RMSE_T    RMSE_H  MAE_mean  RMSE_mean    bias_T     bias_H    run
unknown_requires_manual_check  2272 2.461012 18.255228 2.881631 19.684314 10.358120  11.282973 -2.120010 -18.191635 fusion
                           NA 42237 1.483579  9.575332 1.807867 11.602778  5.529455   6.705322 -0.090272  -0.871254 fusion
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
raw        all 44509      26.240009      1.958056          20.0          32.0      26.009217      0.358795     24.766661     27.503231      29.222748     12.869148          15.0          78.0      27.934057      2.996489     19.927803     45.275726 -0.230792  -1.288691
raw     user01 42237      26.100554      1.876796          20.0          30.0      25.986199      0.341875     24.766661     27.503231      27.936969     11.894892          15.0          78.0      27.648375      2.413113     19.927803     45.275726 -0.114355  -0.288594
raw     user02  1056      27.823295      1.481057          25.0          31.0      26.498649      0.482533     25.381586     27.056221      53.214347      3.646362          45.0          63.0      36.371912      6.275778     26.990118     45.109520 -1.324647 -16.842434
raw     user03  1216      29.708923      1.093894          28.0          32.0      26.383709      0.288885     25.440731     27.055092      53.048684      3.309421          46.0          58.0      30.529419      4.559522     25.912489     45.076904 -3.325213 -22.519265
```

Fusion prediction distribution

```text
   run subject_id     n  y_true_T_mean  y_true_T_std  y_true_T_min  y_true_T_max  y_pred_T_mean  y_pred_T_std  y_pred_T_min  y_pred_T_max  y_true_H_mean  y_true_H_std  y_true_H_min  y_true_H_max  y_pred_H_mean  y_pred_H_std  y_pred_H_min  y_pred_H_max    bias_T     bias_H
fusion        all 44509      26.240009      1.958056          20.0          32.0      26.046127      0.459682      24.63846     28.360506      29.222748     12.869148          15.0          78.0      27.467361      3.681572     10.640724     51.819626 -0.193882  -1.755388
fusion     user01 42237      26.100554      1.876796          20.0          30.0      26.010282      0.416619      24.63846     28.213642      27.936969     11.894892          15.0          78.0      27.065715      2.901004     10.640724     46.928467 -0.090272  -0.871254
fusion     user02  1056      27.823295      1.481057          25.0          31.0      26.905836      0.752119      25.67457     28.360506      53.214347      3.646362          45.0          63.0      38.193029      7.499460     26.095385     51.819626 -0.917459 -15.021318
fusion     user03  1216      29.708923      1.093894          28.0          32.0      26.544591      0.528546      25.74510     28.207718      53.048684      3.309421          46.0          58.0      32.103878      5.286726     24.612774     49.828613 -3.164331 -20.944806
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
            intensity     error_t  -0.038732
            intensity     error_h   0.171347
          variability temperature   0.013835
          variability    humidity  -0.107554
          variability     error_t  -0.032122
          variability     error_h   0.129125
      event_frequency temperature   0.020351
      event_frequency    humidity  -0.029101
      event_frequency     error_t   0.009976
      event_frequency     error_h   0.071192
     direction_change temperature  -0.037309
     direction_change    humidity   0.030417
     direction_change     error_t   0.065882
     direction_change     error_h   0.080978
     direction_amount temperature  -0.209496
     direction_amount    humidity  -0.080237
     direction_amount     error_t   0.184003
     direction_amount     error_h   0.002450
       norm_intensity temperature  -0.143069
       norm_intensity    humidity  -0.072913
       norm_intensity     error_t   0.124024
       norm_intensity     error_h   0.036993
     norm_variability temperature  -0.091663
     norm_variability    humidity  -0.064794
     norm_variability     error_t   0.077315
     norm_variability     error_h   0.047999
 norm_event_frequency temperature   0.020351
 norm_event_frequency    humidity  -0.029101
 norm_event_frequency     error_t   0.009976
 norm_event_frequency     error_h   0.071192
norm_direction_change temperature  -0.037309
norm_direction_change    humidity   0.030417
norm_direction_change     error_t   0.065882
norm_direction_change     error_h   0.080978
norm_direction_amount temperature  -0.209884
norm_direction_amount    humidity  -0.080455
norm_direction_amount     error_t   0.184334
norm_direction_amount     error_h   0.002514
       movement_score temperature  -0.097495
       movement_score    humidity  -0.056427
       movement_score     error_t   0.107211
       movement_score     error_h   0.089956
        comfort_score temperature  -0.088757
        comfort_score    humidity  -0.047799
        comfort_score     error_t   0.095618
        comfort_score     error_h   0.080928
```

### Training Curve Audit

- Raw-only: {"best_epoch": 3, "train_loss_at_best": 0.934254241542311, "val_loss_at_best": 0.9724055695370204, "train_loss_last": 0.934254241542311, "val_loss_last": 0.9724055695370204, "epochs_ran": 3, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 0.03815132799470944, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.304415426111715, "val_MAE_H_at_best": 7.972338491264729, "val_MAE_mean_at_best": 4.638376958688222}
- Fusion: {"best_epoch": 3, "train_loss_at_best": 0.9137428881316784, "val_loss_at_best": 0.9878378473222256, "train_loss_last": 0.9137428881316784, "val_loss_last": 0.9878378473222256, "epochs_ran": 3, "early_stopping_triggered": true, "val_loss_plateaued": false, "train_val_gap_at_best": 0.0740949591905472, "status": "mild_or_unclear", "val_MAE_T_at_best": 1.3625329002743711, "val_MAE_H_at_best": 7.949939486920125, "val_MAE_mean_at_best": 4.656236193597248}

## Next Recommended Fix

- First test train-only target normalization for temperature/humidity and re-run `tcn_raw_w40` plus `tcn_movement_fusion_v5d_w40` before any wider sweep.
