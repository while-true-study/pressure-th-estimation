from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from scripts.aggregate_tcn_baseline_sweep import aggregate_sweep, improvement_pct, meaningful_label
from scripts.run_tcn_baseline_sweep import expected_run_name, seed_from_reuse


def test_missing_configs_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    for name in [
        "tcn_raw_targetnorm_subjectbalanced_sqrt.yaml",
        "tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt.yaml",
        "tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt.yaml",
        "tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt.yaml",
        "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt.yaml",
    ]:
        assert (root / "configs" / "baseline_replication" / name).exists()


def test_improvement_pct_and_labels() -> None:
    assert round(improvement_pct(9.0, 10.0), 2) == 10.0
    assert meaningful_label(2.1, 2.2) == "Meaningful"
    assert meaningful_label(0.5, 1.5) == "Inconclusive"
    assert meaningful_label(0.0, 3.0) == "Not meaningful"


def test_expected_run_name() -> None:
    root = Path(__file__).resolve().parents[1]
    config = root / "configs" / "baseline_replication" / "tcn_raw_targetnorm_subjectbalanced_sqrt.yaml"
    assert expected_run_name(config, 40) == "tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm"


def test_completed_runs_are_seeded_from_reuse(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "metrics.json").write_text("{}", encoding="utf-8")
    from scripts import run_tcn_baseline_sweep as runner

    runner.REUSE_MAP["demo"] = source
    target = tmp_path / "target"
    assert seed_from_reuse("demo", target) is True
    assert (target / "metrics.json").exists()


def test_aggregation_works_on_toy_metrics(tmp_path: Path) -> None:
    output_root = tmp_path / "outputs"
    output_root.mkdir()
    rows = [
        ("tcn_raw_targetnorm_subjectbalanced_sqrt_w20_targetnorm", 20, 6.0, 7.0),
        ("tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt_w20_targetnorm", 20, 5.7, 6.8),
    ]
    for name, window, mae_mean, macro_mae_mean in rows:
        run_dir = output_root / name
        run_dir.mkdir()
        (run_dir / "metrics.json").write_text(
            json.dumps(
                {
                    "window_seconds": window,
                    "MAE_T": 1.0,
                    "MAE_H": 2.0,
                    "RMSE_T": 1.5,
                    "RMSE_H": 2.5,
                    "MAE_mean": mae_mean,
                    "RMSE_mean": 3.0,
                    "macro_MAE_T": 1.1,
                    "macro_MAE_H": 2.1,
                    "macro_MAE_mean": macro_mae_mean,
                    "macro_RMSE_mean": 3.1,
                    "best_val_loss": 0.5,
                }
            ),
            encoding="utf-8",
        )
        pd.DataFrame({"epoch": [1, 2], "val_loss_normalized": [0.7, 0.5]}).to_csv(run_dir / "training_log.csv", index=False)
    result = aggregate_sweep(output_root)
    summary = pd.read_csv(result["summary_path"])
    assert len(summary) == 2
    report = result["report_path"].read_text(encoding="utf-8")
    assert "Fusion vs Raw Comparison" in report
