# Paper Results Package

## Recommended Title

Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features

## Contribution Framing

1. A TCN-based fusion framework combining raw pressure sequences with movement-derived and contact-structure features.
2. Contact-structure feature design using pressure distribution entropy, center of pressure, contact area, and pressure concentration.
3. Evaluation under a timestamp-limited multi-subject pressure-sequence setting using both window-weighted micro metrics and macro-subject robustness metrics.

Do not present user-adaptive fine-tuning as a completed contribution.

## Final Experiment Policy

The main paper evidence should use only frozen and representative results:

- Frozen TCN baseline with `sampling.alpha=0.5`.
- Main movement baseline condition: nominal `w40`, movement feature version `v5d`.
- Representative contact settings: nominal `w40` with movement `v5d`, nominal `w30` with movement `v5c`, and nominal `w20` with movement `v5c`.
- No new training, CNN-BiLSTM runs, user-adaptive fine-tuning, sampler tuning, experiment-policy changes, or raw-data modification are part of the paper package.

## Dataset Handling Summary

The strict main time-series policy remains limited by timestamp availability. User01 has second-level timestamps, while User02 and User03 do not. Therefore, the submitted paper should describe the experiments as a pragmatic sequence-based evaluation over fixed-length pressure sequence windows.

Required limitation wording:

"User02 and User03 logs did not provide second-level timestamps. Therefore, their samples were treated as row-order-preserving fixed-length pressure sequences rather than strict elapsed-time windows. The reported cross-subject results should be interpreted under this pragmatic sequence-based evaluation setting."

Use `fixed-length pressure sequence windows`, `nominal w20/w30/w40 windows`, `timestamp-limited logs`, and `pragmatic sequence-based evaluation`. Avoid claiming strict real-time windows for all users.

## Movement Baseline Summary

The frozen TCN baseline used target normalization, subject-balanced sampling, and `alpha=0.5`. The main baseline condition is nominal `w40` with movement `v5d`.

Main baseline result:

- Raw TCN MAE_mean: 5.7569
- Raw + movement `v5d` MAE_mean: 5.4536
- Micro improvement: +5.27%
- Raw macro_MAE_mean: 7.1321
- Raw + movement `v5d` macro_MAE_mean: 6.3300
- Macro improvement: +11.25%

Senior baseline wording:

"The reproduced baseline follows the qualitative trend of the prior movement-fusion study, especially in the w40 v5d condition, although exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, target normalization, and subject-balanced sampling."

## Contact Representative Summary

Contact features should be framed as complementary robustness features, not as a uniformly better accuracy feature.

- Nominal `w40`, movement `v5d`: raw + movement + contact was worse than raw + movement in micro MAE (-1.60%) but better in macro MAE (+1.90%).
- Nominal `w30`, movement `v5c`: raw + movement + contact improved over raw + movement in both micro MAE (+1.93%) and macro MAE (+0.24%).
- Nominal `w20`, movement `v5c`: raw + movement + contact was slightly worse than raw + movement in micro MAE (-1.08%) but better in macro MAE (+5.19%).

Required interpretation:

"Contact-structure features did not consistently improve window-weighted micro MAE over movement-only fusion. However, they improved macro-subject MAE in the representative settings, indicating that contact features provide complementary information for subject-level robustness."

## Micro vs Macro Interpretation

Micro MAE is window-weighted and reflects aggregate prediction accuracy across all evaluated windows. Macro-subject MAE averages subject-level performance and is more appropriate for discussing robustness across subjects when subjects contribute unequal or behaviorally different sequences. The movement baseline supports a primary accuracy claim in the nominal `w40 v5d` condition. The contact results support a subject-level robustness claim, because macro-subject MAE improves in the representative contact settings even when micro MAE does not always improve.

## Safe Claims

- A TCN with raw pressure and movement-derived features improved over the raw-pressure baseline in the frozen nominal `w40 v5d` condition.
- The main movement-fusion condition reduced MAE_mean from 5.7569 to 5.4536 and macro_MAE_mean from 7.1321 to 6.3300.
- Contact-structure features provide complementary information for macro-subject robustness.
- The evaluation uses timestamp-limited multi-subject pressure logs and should be interpreted as pragmatic sequence-based evaluation.
- The reproduced movement-fusion baseline follows the qualitative trend of the prior movement-fusion study, with exact numerical matching not expected.

## Claims To Avoid

- Do not claim strict LOSO.
- Do not claim true 20/30/40-second windows for all users.
- Do not claim user-adaptive fine-tuning was performed.
- Do not claim CNN-BiLSTM results.
- Do not claim contact features always improve accuracy.
- Do not claim exact reproduction of the senior paper.
- Do not describe User02/User03 windows as validated elapsed-time windows.

## Recommended Paper Tables

- Table 1: Dataset usage and timestamp policy.
- Table 2: Frozen TCN baseline results.
- Table 3: Representative contact fusion results.
- Table 4: Limitations and safe interpretation.

## Recommended Figures

- Fig. 1: Proposed raw, movement, and contact fusion framework.
- Optional Fig. 2: Micro and macro MAE comparison for the frozen movement baseline.
- Optional Fig. 3: Representative contact fusion micro-vs-macro improvement summary.

Caption for Fig. 1: Proposed raw, movement, and contact fusion framework.

## Table Captions

- Table 1: Dataset usage and timestamp policy.
- Table 2: Frozen TCN baseline results.
- Table 3: Representative contact fusion results.
- Table 4: Limitations and safe interpretation.

## Result Paragraphs Ready To Paste

The frozen TCN baseline was evaluated under the pragmatic sequence-based policy with subject-balanced sampling and `alpha=0.5`. In the nominal `w40` setting, the raw-pressure TCN obtained an MAE_mean of 5.7569 and a macro_MAE_mean of 7.1321. Adding movement-derived features with version `v5d` reduced MAE_mean to 5.4536 and macro_MAE_mean to 6.3300, corresponding to micro and macro improvements of 5.27% and 11.25%, respectively. This condition was selected as the main baseline because it provided the strongest micro improvement while also improving macro-subject performance.

For contact-structure features, the representative experiments showed mixed micro-MAE behavior but consistent macro-subject gains. In the nominal `w40 v5d` condition, adding contact features to movement fusion changed MAE_mean from 5.4536 to 5.5408, while improving macro_MAE_mean from 6.3300 to 6.2094. In the nominal `w30 v5c` condition, contact fusion improved both MAE_mean and macro_MAE_mean relative to movement-only fusion. In the nominal `w20 v5c` condition, contact fusion slightly degraded micro MAE but improved macro_MAE_mean. These results indicate that contact-structure features are best interpreted as a subject-level robustness enhancement.

## Discussion Paragraphs Ready To Paste

The results suggest that movement-derived features are useful for improving aggregate temperature and humidity estimation from pressure sequences. The strongest frozen baseline result was obtained for the nominal `w40 v5d` configuration, where movement fusion improved both window-weighted and subject-averaged MAE. This supports the use of movement descriptors as a stable auxiliary representation for TCN-based smart bedding estimation.

Contact-structure features did not consistently improve window-weighted micro MAE over movement-only fusion. However, they improved macro-subject MAE in the representative settings, indicating that contact features provide complementary information for subject-level robustness. This pattern is plausible because contact entropy, center of pressure, contact area, and pressure concentration describe how pressure is distributed over the bedding surface, which may capture subject-specific posture and loading differences that are not fully represented by movement features alone.

## Limitation Paragraphs Ready To Paste

User02 and User03 logs did not provide second-level timestamps. Therefore, their samples were treated as row-order-preserving fixed-length pressure sequences rather than strict elapsed-time windows. The reported cross-subject results should be interpreted under this pragmatic sequence-based evaluation setting.

The reproduced baseline follows the qualitative trend of the prior movement-fusion study, especially in the w40 v5d condition, although exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, target normalization, and subject-balanced sampling.

The present results should not be interpreted as strict LOSO validation, true elapsed-time 20/30/40-second windows for every user, or evidence that contact features uniformly improve prediction accuracy. User-adaptive fine-tuning and CNN-BiLSTM experiments were not completed and are not claimed as paper evidence.

## Additional Contact Sweep Results

Broader contact sweep was still running at draft time and is not required for the main conclusion.
