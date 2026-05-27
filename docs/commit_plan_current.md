# Current Commit Plan

Branch: `main`

Recent history:

- `6ece511 chore(data): add placeholder directories for user02, user03`
- `30fc708 fix(data): exclude windows with unrealistic T/H values`
- `4bc895a fix(data): handle out-of-range temperature/humidity values`
- `2fb3b07 docs: mark dataset build complete in progress checklist`
- `0c9bcc9 feat(scripts): add phase-based chunked processing for large users`

Safety notes:

- Do not stage raw data, processed data, checkpoints, predictions, logs, caches, virtualenvs, or notebook checkpoints.
- `outputs/` is ignored by default. Only selected small summary/table CSV files should be force-added.
- No `best_model.pt`, `predictions_test.csv`, `.venv`, `.pytest_cache`, `__pycache__`, or raw/processed data files are planned for staging.
- No `papers/` files are currently present in the worktree scan.

## Commit 1

Message: `chore(git): ignore generated training artifacts`

Files:

- `.gitignore`

Reason:

- Ensures generated experiment outputs remain ignored by default.

## Commit 2

Message: `feat(data): enforce timestamp-aware dataset usage policy`

Files:

- `docs/data_dictionary.md`
- `docs/data_usage_decision_report.md`
- `docs/dataset_integrity_report.md`
- `docs/dataset_qa_report.md`
- `docs/evidence/excluded_files_summary.csv`
- `docs/evidence/user02_timestamp_bucket_summary.csv`
- `docs/evidence/user03_timestamp_bucket_summary.csv`
- `docs/pragmatic_sequence_experiment_policy.md`
- `docs/timestamp_issue_evidence.md`
- `docs/timestamp_reconstruction_report.md`
- `scripts/build_dataset.py`
- `scripts/check_dataset_integrity.py`
- `scripts/export_timestamp_issue_evidence.py`
- `scripts/report_dataset.py`
- `scripts/validate_timestamp_reconstruction.py`
- `src/data/dataset_policy.py`
- `src/data/labels.py`
- `src/data/loader.py`
- `src/data/preprocessing.py`
- `src/data/splits.py`
- `src/data/timestamp_reconstruction.py`
- `src/data/windowing.py`
- `tests/test_dataset_integrity.py`
- `tests/test_dataset_policy.py`
- `tests/test_labels.py`
- `tests/test_loader.py`
- `tests/test_splits.py`
- `tests/test_timestamp_issue_evidence.py`
- `tests/test_timestamp_reconstruction.py`
- `tests/test_windowing.py`

## Commit 3

Message: `feat(train): add target normalization and subject-balanced sampling`

Files:

- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_full.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced.yaml`
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_full.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_alpha025.yaml`
- `docs/baseline_replication_policy.md`
- `docs/baseline_run_diagnosis_w40.md`
- `docs/baseline_run_diagnosis_w40_subjectbalanced.md`
- `docs/baseline_run_diagnosis_w40_targetnorm.md`
- `docs/baseline_run_diagnosis_w40_targetnorm_fullbudget.md`
- `docs/baseline_training_guide.md`
- `docs/sampling_alpha_selection_report.md`
- `scripts/analyze_baseline_runs.py`
- `scripts/report_baseline_replication.py`
- `scripts/select_sampling_alpha.py`
- `scripts/train_baseline.py`
- `src/eval/metrics.py`
- `src/models/tcn.py`
- `src/training/dataset.py`
- `src/training/evaluate.py`
- `src/training/train.py`
- `tests/test_baseline_replication_report.py`
- `tests/test_baseline_run_analysis.py`
- `tests/test_sampling_alpha_selection.py`
- `tests/test_training_pipeline.py`

Note:

- This commit also includes the current training startup logging and DataLoader safety implementation because it lives in the same newly introduced training module.

## Commit 4

Message: `exp(baseline): freeze alpha05 TCN movement-fusion baseline`

Files:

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
- `configs/baseline_replication/tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt.yaml`
- `configs/baseline_replication/tcn_raw.yaml`
- `configs/baseline_replication/tcn_raw_targetnorm_subjectbalanced_sqrt.yaml`
- `docs/baseline_run_diagnosis_w40_subjectbalanced_sqrt.md`
- `docs/frozen_tcn_baseline_alpha05_summary.md`
- `docs/tcn_baseline_sweep_alpha05_results.md`
- `scripts/aggregate_tcn_baseline_sweep.py`
- `scripts/freeze_tcn_baseline_results.py`
- `scripts/run_tcn_baseline_sweep.py`
- `tests/test_frozen_baseline_package.py`
- `tests/test_tcn_sweep.py`
- `outputs/tcn_baseline_sweep_alpha05/summary.csv` (force-add)
- `outputs/tcn_baseline_sweep_alpha05/comparison.csv` (force-add)
- `outputs/tcn_baseline_sweep_alpha05/paper_table_main.csv` (force-add)
- `outputs/tcn_baseline_sweep_alpha05/paper_table_comparison.csv` (force-add)

## Commit 5

Message: `feat(contact): add contact-feature fusion training support`

Files:

- `configs/contact_experiments/tcn_w20_movement_contact_v5c.yaml`
- `configs/contact_experiments/tcn_w20_raw_contact.yaml`
- `configs/contact_experiments/tcn_w30_movement_contact_v5c.yaml`
- `configs/contact_experiments/tcn_w30_raw_contact.yaml`
- `configs/contact_experiments/tcn_w40_movement_contact_v5d.yaml`
- `configs/contact_experiments/tcn_w40_raw_contact.yaml`
- `docs/contact_feature_experiment_plan.md`
- `docs/contact_feature_readiness_report.md`
- `scripts/build_movement_features.py`
- `scripts/check_contact_feature_readiness.py`
- `src/data/contact_features.py`
- `src/data/movement_features.py`
- `src/features/movement.py`
- `src/models/fusion.py`
- `src/models/mlp.py`
- `tests/test_contact.py`
- `tests/test_movement.py`

## Commit 6

Message: `fix(runner): recover incomplete parallel contact jobs safely`

Files:

- `scripts/run_contact_secondary_parallel.py`
- `tests/test_contact_secondary.py`

Note:

- Runner tests also cover later contact sweep aggregation helpers because those are in the same existing test file.

## Commit 7

Message: `exp(contact): complete representative contact fusion evaluation`

Files:

- `docs/contact_primary_w40_results.md`
- `docs/contact_secondary_results.md`
- `docs/contact_representative_summary.md`
- `scripts/aggregate_contact_primary.py`
- `scripts/aggregate_contact_secondary.py`
- `scripts/aggregate_contact_all_representative.py`
- `tests/test_contact_primary_aggregation.py`
- `outputs/contact_experiments_primary/contact_primary_w40_summary.csv` (force-add)
- `outputs/contact_experiments_primary/contact_primary_w40_comparison.csv` (force-add)
- `outputs/contact_experiments_secondary/contact_secondary_summary.csv` (force-add)
- `outputs/contact_experiments_secondary/contact_secondary_comparison.csv` (force-add)
- `outputs/contact_representative_summary.csv` (force-add)
- `outputs/contact_representative_comparison.csv` (force-add)

## Commit 8

Message: `exp(contact): run controlled alpha05 movement-contact sweep`

Files:

- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w20_movement_contact_v5d.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w30_movement_contact_v5d.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5b.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5c.yaml`
- `configs/contact_sweep_alpha05/tcn_w40_movement_contact_v5d.yaml`
- `docs/contact_sweep_alpha05_results.md`
- `scripts/aggregate_contact_sweep_alpha05.py`
- `scripts/run_contact_sweep_alpha05.py`
- `outputs/contact_sweep_alpha05/summary.csv` (force-add)
- `outputs/contact_sweep_alpha05/comparison.csv` (force-add)

## Commit 9

Message: `docs(paper): add ICFICE paper package and claim guardrails`

Files:

- `README.md`
- `docs/feature_correlation_report.md`
- `docs/fullpaper_draft_outline.md`
- `docs/fullpaper_draft_sections.md`
- `docs/paper_claims_and_limitations.md`
- `docs/paper_results_package.md`
- `docs/submission_checklist.md`
- `scripts/report_feature_correlation.py`
- `outputs/paper_tables/table1_dataset_policy.csv` (force-add)
- `outputs/paper_tables/table2_tcn_baseline_main.csv` (force-add)
- `outputs/paper_tables/table3_contact_representative.csv` (force-add)
- `outputs/paper_tables/table4_safe_claims.csv` (force-add)

## Commit 10

Message: `docs(git): add commit planning helpers`

Files:

- `docs/commit_message_suggestions.md`
- `docs/commit_plan_current.md`
- `scripts/suggest_commit_messages.py`

## Final verification

After committing:

1. Run `python -m pytest`.
2. Check `git log --oneline -10`.
3. Check `git status --short`.
4. Push with `git push origin HEAD`, or `git push -u origin HEAD` if upstream is missing.
