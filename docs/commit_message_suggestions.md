# Commit Message Suggestions

Warning: do not commit raw data, processed data, model checkpoints, predictions, or large outputs unless intentionally tracked.

## Recommended Commit Order

### 1. `data(policy): document and validate baseline dataset usage`

Files:

- `docs/data_dictionary.md`
- `docs/data_usage_decision_report.md`
- `docs/dataset_integrity_report.md`
- `docs/dataset_qa_report.md`
- `scripts/build_dataset.py`
- `scripts/check_dataset_integrity.py`
- `src/data/contact_features.py`
- `src/data/dataset_policy.py`
- `src/data/labels.py`
- `src/data/loader.py`
- `src/data/movement_features.py`
- `src/data/preprocessing.py`
- `src/data/splits.py`
- `src/data/timestamp_reconstruction.py`
- `src/data/windowing.py`
- `tests/test_dataset_integrity.py`
- `tests/test_dataset_policy.py`
- `tests/test_labels.py`
- `tests/test_loader.py`
- `tests/test_splits.py`
- `tests/test_windowing.py`

Commands:

```powershell
git add docs/data_dictionary.md docs/data_usage_decision_report.md docs/dataset_integrity_report.md docs/dataset_qa_report.md scripts/build_dataset.py scripts/check_dataset_integrity.py src/data/contact_features.py src/data/dataset_policy.py src/data/labels.py src/data/loader.py src/data/movement_features.py src/data/preprocessing.py src/data/splits.py src/data/timestamp_reconstruction.py src/data/windowing.py tests/test_dataset_integrity.py tests/test_dataset_policy.py tests/test_labels.py tests/test_loader.py tests/test_splits.py tests/test_windowing.py
git commit -m "data(policy): document and validate baseline dataset usage"
```

### 2. `perf(train): add dataloader options for cuda training`

Files:

- `.gitignore`
- `configs/baseline_replication/cnn_bilstm_movement_fusion_v5a.yaml`
- `configs/baseline_replication/cnn_bilstm_movement_fusion_v5b.yaml`
- `configs/baseline_replication/cnn_bilstm_movement_fusion_v5c.yaml`
- `configs/baseline_replication/cnn_bilstm_movement_fusion_v5d.yaml`
- `configs/baseline_replication/cnn_bilstm_raw.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5a.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5b.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5c.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_full.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt.yaml`
- `configs/baseline_replication/tcn_raw.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_full.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_alpha025.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_sqrt.yaml`
- `scripts/analyze_baseline_runs.py`
- `scripts/export_timestamp_issue_evidence.py`
- `scripts/freeze_tcn_baseline_results.py`
- `scripts/report_baseline_replication.py`
- `scripts/report_dataset.py`
- `scripts/report_feature_correlation.py`
- `scripts/select_sampling_alpha.py`
- `scripts/suggest_commit_messages.py`
- `scripts/train_baseline.py`
- `scripts/validate_timestamp_reconstruction.py`
- `src/eval/metrics.py`
- `src/features/movement.py`
- `src/models/fusion.py`
- `src/models/mlp.py`
- `src/models/tcn.py`
- `src/training/dataset.py`
- `src/training/evaluate.py`
- `src/training/train.py`

Commands:

```powershell
git add .gitignore configs/baseline_replication/cnn_bilstm_movement_fusion_v5a.yaml configs/baseline_replication/cnn_bilstm_movement_fusion_v5b.yaml configs/baseline_replication/cnn_bilstm_movement_fusion_v5c.yaml configs/baseline_replication/cnn_bilstm_movement_fusion_v5d.yaml configs/baseline_replication/cnn_bilstm_raw.yaml configs/baseline_replication/tcn_movement_fusion_v5a.yaml configs/baseline_replication/tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt.yaml configs/baseline_replication/tcn_movement_fusion_v5b.yaml configs/baseline_replication/tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt.yaml configs/baseline_replication/tcn_movement_fusion_v5c.yaml configs/baseline_replication/tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt.yaml configs/baseline_replication/tcn_movement_fusion_v5d.yaml configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm.yaml configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_full.yaml configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced.yaml configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025.yaml configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt.yaml configs/baseline_replication/tcn_raw.yaml configs/baseline_replication/tcn_raw_targetnorm.yaml configs/baseline_replication/tcn_raw_targetnorm_full.yaml configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced.yaml configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_alpha025.yaml configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_sqrt.yaml scripts/analyze_baseline_runs.py scripts/export_timestamp_issue_evidence.py scripts/freeze_tcn_baseline_results.py scripts/report_baseline_replication.py scripts/report_dataset.py scripts/report_feature_correlation.py scripts/select_sampling_alpha.py scripts/suggest_commit_messages.py scripts/train_baseline.py scripts/validate_timestamp_reconstruction.py src/eval/metrics.py src/features/movement.py src/models/fusion.py src/models/mlp.py src/models/tcn.py src/training/dataset.py src/training/evaluate.py src/training/train.py
git commit -m "perf(train): add dataloader options for cuda training"
```

### 3. `exp(baseline): record alpha05 TCN baseline results`

Files:

- `docs/baseline_replication_policy.md`
- `docs/baseline_run_diagnosis_w40.md`
- `docs/baseline_run_diagnosis_w40_subjectbalanced.md`
- `docs/baseline_run_diagnosis_w40_subjectbalanced_sqrt.md`
- `docs/baseline_run_diagnosis_w40_targetnorm.md`
- `docs/baseline_run_diagnosis_w40_targetnorm_fullbudget.md`
- `docs/baseline_training_guide.md`
- `docs/tcn_baseline_sweep_alpha05_results.md`
- `scripts/aggregate_tcn_baseline_sweep.py`
- `scripts/run_tcn_baseline_sweep.py`

Commands:

```powershell
git add docs/baseline_replication_policy.md docs/baseline_run_diagnosis_w40.md docs/baseline_run_diagnosis_w40_subjectbalanced.md docs/baseline_run_diagnosis_w40_subjectbalanced_sqrt.md docs/baseline_run_diagnosis_w40_targetnorm.md docs/baseline_run_diagnosis_w40_targetnorm_fullbudget.md docs/baseline_training_guide.md docs/tcn_baseline_sweep_alpha05_results.md scripts/aggregate_tcn_baseline_sweep.py scripts/run_tcn_baseline_sweep.py
git commit -m "exp(baseline): record alpha05 TCN baseline results"
```

### 4. `feat(contact): support contact feature fusion inputs`

Files:

- `scripts/build_movement_features.py`
- `scripts/check_contact_feature_readiness.py`

Commands:

```powershell
git add scripts/build_movement_features.py scripts/check_contact_feature_readiness.py
git commit -m "feat(contact): support contact feature fusion inputs"
```

### 5. `exp(contact): add alpha05 movement-contact sweep runner`

Files:

- `configs/contact_experiments/tcn_w20_movement_contact_v5c.yaml`
- `configs/contact_experiments/tcn_w20_raw_contact.yaml`
- `configs/contact_experiments/tcn_w30_movement_contact_v5c.yaml`
- `configs/contact_experiments/tcn_w30_raw_contact.yaml`
- `configs/contact_experiments/tcn_w40_movement_contact_v5d.yaml`
- `configs/contact_experiments/tcn_w40_raw_contact.yaml`
- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5d.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5d.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5d.yaml`
- `docs/contact_feature_experiment_plan.md`
- `docs/contact_feature_readiness_report.md`
- `docs/contact_primary_w40_results.md`
- `docs/contact_representative_summary.md`
- `docs/contact_secondary_results.md`
- `docs/contact_sweep_alpha05_results.md`
- `scripts/aggregate_contact_all_representative.py`
- `scripts/aggregate_contact_primary.py`
- `scripts/aggregate_contact_secondary.py`
- `scripts/aggregate_contact_sweep_alpha05.py`
- `scripts/run_contact_sweep_alpha05.py`

Commands:

```powershell
git add configs/contact_experiments/tcn_w20_movement_contact_v5c.yaml configs/contact_experiments/tcn_w20_raw_contact.yaml configs/contact_experiments/tcn_w30_movement_contact_v5c.yaml configs/contact_experiments/tcn_w30_raw_contact.yaml configs/contact_experiments/tcn_w40_movement_contact_v5d.yaml configs/contact_experiments/tcn_w40_raw_contact.yaml configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5b.yaml configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5c.yaml configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5d.yaml configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5b.yaml configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5c.yaml configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5d.yaml configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5b.yaml configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5c.yaml configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5d.yaml docs/contact_feature_experiment_plan.md docs/contact_feature_readiness_report.md docs/contact_primary_w40_results.md docs/contact_representative_summary.md docs/contact_secondary_results.md docs/contact_sweep_alpha05_results.md scripts/aggregate_contact_all_representative.py scripts/aggregate_contact_primary.py scripts/aggregate_contact_secondary.py scripts/aggregate_contact_sweep_alpha05.py scripts/run_contact_sweep_alpha05.py
git commit -m "exp(contact): add alpha05 movement-contact sweep runner"
```

### 6. `fix(runner): recover incomplete parallel contact jobs safely`

Files:

- `scripts/run_contact_secondary_parallel.py`

Commands:

```powershell
git add scripts/run_contact_secondary_parallel.py
git commit -m "fix(runner): recover incomplete parallel contact jobs safely"
```

### 7. `docs(results): summarize contact robustness findings`

Files:

- `README.md`
- `docs/commit_message_suggestions.md`
- `docs/evidence/excluded_files_summary.csv`
- `docs/evidence/user02_timestamp_bucket_summary.csv`
- `docs/evidence/user03_timestamp_bucket_summary.csv`
- `docs/feature_correlation_report.md`
- `docs/frozen_tcn_baseline_alpha05_summary.md`
- `docs/fullpaper_draft_outline.md`
- `docs/fullpaper_draft_sections.md`
- `docs/paper_claims_and_limitations.md`
- `docs/paper_results_package.md`
- `docs/pragmatic_sequence_experiment_policy.md`
- `docs/sampling_alpha_selection_report.md`
- `docs/submission_checklist.md`
- `docs/timestamp_issue_evidence.md`
- `docs/timestamp_reconstruction_report.md`

Commands:

```powershell
git add README.md docs/commit_message_suggestions.md docs/evidence/excluded_files_summary.csv docs/evidence/user02_timestamp_bucket_summary.csv docs/evidence/user03_timestamp_bucket_summary.csv docs/feature_correlation_report.md docs/frozen_tcn_baseline_alpha05_summary.md docs/fullpaper_draft_outline.md docs/fullpaper_draft_sections.md docs/paper_claims_and_limitations.md docs/paper_results_package.md docs/pragmatic_sequence_experiment_policy.md docs/sampling_alpha_selection_report.md docs/submission_checklist.md docs/timestamp_issue_evidence.md docs/timestamp_reconstruction_report.md
git commit -m "docs(results): summarize contact robustness findings"
```

### 8. `test(contact): cover contact sweep runners and aggregation`

Files:

- `tests/test_baseline_replication_report.py`
- `tests/test_baseline_run_analysis.py`
- `tests/test_contact_primary_aggregation.py`
- `tests/test_contact_secondary.py`
- `tests/test_frozen_baseline_package.py`
- `tests/test_movement.py`
- `tests/test_sampling_alpha_selection.py`
- `tests/test_tcn_sweep.py`
- `tests/test_timestamp_issue_evidence.py`
- `tests/test_timestamp_reconstruction.py`
- `tests/test_training_pipeline.py`

Commands:

```powershell
git add tests/test_baseline_replication_report.py tests/test_baseline_run_analysis.py tests/test_contact_primary_aggregation.py tests/test_contact_secondary.py tests/test_frozen_baseline_package.py tests/test_movement.py tests/test_sampling_alpha_selection.py tests/test_tcn_sweep.py tests/test_timestamp_issue_evidence.py tests/test_timestamp_reconstruction.py tests/test_training_pipeline.py
git commit -m "test(contact): cover contact sweep runners and aggregation"
```
