# Full Paper Draft Sections

## I. Introduction

Smart bedding systems provide a non-invasive sensing environment for monitoring pressure distributions during rest. In addition to posture and movement analysis, pressure sequences can provide indirect information related to the thermal and humidity state of the bedding environment. Estimating temperature and humidity from pressure data is challenging because pressure patterns are affected by body shape, posture transitions, contact area, and subject-specific loading behavior.

This paper investigates temperature and humidity estimation from multi-channel smart bedding pressure sequences using temporal convolutional networks (TCNs). The proposed framework combines raw pressure sequences with movement-derived features and contact-structure features. Movement features describe temporal variation in pressure patterns, while contact-structure features summarize pressure distribution entropy, center of pressure, contact area, and pressure concentration.

The evaluation is conducted under a timestamp-limited multi-subject pressure-sequence setting. User02 and User03 logs did not provide second-level timestamps. Therefore, their samples were treated as row-order-preserving fixed-length pressure sequences rather than strict elapsed-time windows. The reported cross-subject results should be interpreted under this pragmatic sequence-based evaluation setting.

The contributions of this paper are threefold. First, we present a TCN-based fusion framework combining raw pressure sequences with movement-derived and contact-structure features. Second, we design contact-structure features based on pressure entropy, center of pressure, contact area, and pressure concentration. Third, we evaluate the approach using both window-weighted micro metrics and macro-subject robustness metrics under timestamp-limited pressure logs.

## II. Dataset and Preprocessing

The dataset consists of smart bedding pressure logs collected from multiple users. Each sample contains multi-channel pressure information and paired temperature and humidity targets. The raw pressure inputs are processed into fixed-length pressure sequence windows. Because timestamp availability differs across users, the evaluation follows a pragmatic sequence-based policy rather than a strict elapsed-time policy for all subjects.

User01 contains second-level timestamp information and can be interpreted using actual time resolution. In contrast, User02 and User03 do not contain second-level timestamps. Their records are therefore preserved in row order and segmented into fixed-length pressure sequence windows. The labels `w20`, `w30`, and `w40` are used as nominal window identifiers in the processing pipeline and should not be interpreted as guaranteed elapsed-time windows for every user.

The data policy excludes files that were not suitable for the pragmatic sequence evaluation and treats incompatible auxiliary data separately. This prevents timestamp-limited files from being silently described as validated real-time sequences. The resulting experiments are therefore reported as pragmatic sequence-based cross-subject evaluations over timestamp-limited logs.

## III. Proposed Method

The proposed model uses a temporal convolutional network to encode raw pressure sequences. TCN layers are suitable for sequence modeling because they capture local and longer-range temporal patterns through one-dimensional temporal convolutions while preserving efficient parallel computation.

Movement-derived features are computed from temporal changes in pressure sequences. These features provide additional information about pressure variation and posture-related dynamics that may not be fully captured by raw values alone. The movement-fusion model combines the TCN pressure representation with movement features before predicting temperature and humidity.

Contact-structure features are designed to describe the spatial organization of pressure over the bedding surface. The contact feature set includes pressure distribution entropy, center of pressure, contact area, and pressure concentration. Entropy summarizes the spread of pressure values, center of pressure captures the weighted spatial location of contact, contact area reflects the extent of active pressure regions, and concentration describes how strongly pressure is localized.

The final fusion framework combines raw pressure representations, movement-derived features, and contact-structure features. The fused representation is passed to regression heads for temperature and humidity estimation. Performance is evaluated using MAE and RMSE for each target, together with averaged target metrics.

## IV. Experimental Setup

The main baseline uses the frozen TCN experiment policy with target normalization, subject-balanced sampling, and `sampling.alpha=0.5`. The main movement baseline condition is the nominal `w40` setting with movement feature version `v5d`. This condition was selected from frozen baseline results because it provided the strongest window-weighted micro MAE improvement while also improving macro-subject MAE.

Two types of aggregate metrics are reported. Micro metrics are computed over the evaluated windows and therefore reflect window-weighted prediction accuracy. Macro-subject metrics average subject-level results and are used to assess robustness across subjects. This distinction is important because timestamp-limited multi-subject logs may contain unequal numbers of windows and subject-specific pressure characteristics.

The contact-feature evaluation uses representative settings rather than a newly tuned experiment policy. The representative settings include nominal `w40` with movement `v5d`, nominal `w30` with movement `v5c`, and nominal `w20` with movement `v5c`. These results are used to assess whether contact-structure features provide complementary information to raw and movement-based pressure representations.

No CNN-BiLSTM experiment, user-adaptive fine-tuning, sampler tuning, or new training run is claimed as completed evidence in this paper. All reported main conclusions are based on already frozen and representative results.

## V. Results and Discussion

In the frozen nominal `w40 v5d` baseline, the raw-pressure TCN obtained an MAE_mean of 5.7569 and a macro_MAE_mean of 7.1321. Adding movement-derived features reduced MAE_mean to 5.4536 and macro_MAE_mean to 6.3300. This corresponds to a window-weighted micro improvement of 5.27% and a macro-subject improvement of 11.25%. These results indicate that movement-derived features provide useful complementary information for temperature and humidity estimation from pressure sequences.

The reproduced baseline follows the qualitative trend of the prior movement-fusion study, especially in the w40 v5d condition, although exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, target normalization, and subject-balanced sampling.

The representative contact-feature results show a different pattern. In the nominal `w40 v5d` setting, adding contact features to raw and movement fusion changed MAE_mean from 5.4536 to 5.5408, which is a micro-MAE degradation relative to movement-only fusion. However, macro_MAE_mean improved from 6.3300 to 6.2094. In the nominal `w30 v5c` setting, movement plus contact improved both micro and macro MAE compared with movement-only fusion. In the nominal `w20 v5c` setting, contact fusion slightly degraded micro MAE but improved macro_MAE_mean.

Contact-structure features did not consistently improve window-weighted micro MAE over movement-only fusion. However, they improved macro-subject MAE in the representative settings, indicating that contact features provide complementary information for subject-level robustness.

These findings suggest that movement-derived features are more appropriate as the primary accuracy-enhancing representation in the current frozen baseline, while contact-structure features are better framed as robustness-oriented auxiliary information. This distinction is important for timestamp-limited pressure logs because window-weighted aggregate performance and subject-level robustness may not move in the same direction.

Broader contact sweep was still running at draft time and is not required for the main conclusion.

## VI. Conclusion

This paper presented a TCN-based fusion framework for estimating temperature and humidity from smart bedding pressure sequences. The method combines raw pressure sequence encoding with movement-derived features and contact-structure features. Under the frozen pragmatic sequence-based evaluation, movement fusion improved the main nominal `w40 v5d` raw baseline in both window-weighted and macro-subject MAE.

Contact-structure features provided complementary information for macro-subject robustness but did not consistently improve window-weighted micro MAE over movement-only fusion. Therefore, contact features should be interpreted as robustness-enhancing features rather than uniformly superior accuracy features.

The main limitation is timestamp availability. User02 and User03 lack second-level timestamps, so their samples were evaluated as row-order-preserving fixed-length pressure sequences rather than strict elapsed-time windows. Future work should collect complete second-level timestamp logs for all users, validate strict time-based cross-subject evaluation, and then revisit broader model families and user-adaptive methods.
