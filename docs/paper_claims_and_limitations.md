# Paper Claims And Limitations

## Safe Core Claim

Under a pragmatic sequence-based evaluation with timestamp-limited multi-subject pressure logs, TCN movement fusion improved the frozen raw-pressure baseline in the main nominal `w40 v5d` condition. The raw baseline reached MAE_mean 5.7569 and macro_MAE_mean 7.1321, while movement fusion reached MAE_mean 5.4536 and macro_MAE_mean 6.3300.

## Safe Contact Claim

Contact-structure features did not consistently improve window-weighted micro MAE over movement-only fusion. However, they improved macro-subject MAE in the representative settings, indicating that contact features provide complementary information for subject-level robustness.

## Safe Baseline-Reproduction Claim

The reproduced baseline follows the qualitative trend of the prior movement-fusion study, especially in the w40 v5d condition, although exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, target normalization, and subject-balanced sampling.

## Required Dataset Limitation

User02 and User03 logs did not provide second-level timestamps. Therefore, their samples were treated as row-order-preserving fixed-length pressure sequences rather than strict elapsed-time windows. The reported cross-subject results should be interpreted under this pragmatic sequence-based evaluation setting.

## Acceptable Terms

- fixed-length pressure sequence windows
- nominal w20/w30/w40 windows
- timestamp-limited logs
- pragmatic sequence-based evaluation
- macro-subject robustness
- movement-derived features
- contact-structure features

## Avoided Claims

- strict LOSO
- true 20/30/40-second windows for all users
- user-adaptive fine-tuning was performed
- CNN-BiLSTM was evaluated
- contact always improves accuracy
- exact reproduction of the senior paper
- User02/User03 had validated second-level elapsed-time windows

## Evidence Sources

- `docs/frozen_tcn_baseline_alpha05_summary.md`
- `outputs/tcn_baseline_sweep_alpha05/paper_table_main.csv`
- `outputs/tcn_baseline_sweep_alpha05/paper_table_comparison.csv`
- `docs/contact_primary_w40_results.md`
- `docs/contact_secondary_results.md`
- `docs/contact_representative_summary.md`
- `outputs/contact_representative_summary.csv`
- `outputs/contact_representative_comparison.csv`
- `docs/data_usage_decision_report.md`
- `docs/pragmatic_sequence_experiment_policy.md`
- `docs/timestamp_issue_evidence.md`
- `docs/dataset_qa_report.md`
- `docs/contact_feature_experiment_plan.md`
- `docs/contact_feature_readiness_report.md`
