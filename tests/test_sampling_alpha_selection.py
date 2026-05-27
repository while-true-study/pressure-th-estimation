from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.select_sampling_alpha import build_overall_alpha_summary, select_alpha_by_validation


def test_alpha025_configs_exist() -> None:
    root = Path(__file__).resolve().parents[1]
    assert (root / "configs" / "baseline_replication" / "tcn_raw_targetnorm_subjectbalanced_alpha025.yaml").exists()
    assert (root / "configs" / "baseline_replication" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025.yaml").exists()


def test_selection_uses_validation_not_test_metrics() -> None:
    frame = pd.DataFrame(
        [
            {"alpha": "alpha0.0", "val_MAE_mean": 5.0, "val_macro_MAE_mean": 7.0, "test_MAE_mean": 4.0},
            {"alpha": "alpha0.25", "val_MAE_mean": 5.1, "val_macro_MAE_mean": 6.0, "test_MAE_mean": 10.0},
            {"alpha": "alpha0.5", "val_MAE_mean": 5.4, "val_macro_MAE_mean": 5.9, "test_MAE_mean": 3.0},
        ]
    )
    selected = select_alpha_by_validation(frame)
    assert selected["selected_alpha"] == "alpha0.25"


def test_selection_rule_falls_back_when_micro_degradation_too_large() -> None:
    frame = pd.DataFrame(
        [
            {"alpha": "alpha0.0", "val_MAE_mean": 5.0, "val_macro_MAE_mean": 7.0},
            {"alpha": "alpha0.25", "val_MAE_mean": 5.4, "val_macro_MAE_mean": 6.0},
            {"alpha": "alpha0.5", "val_MAE_mean": 5.6, "val_macro_MAE_mean": 5.5},
        ]
    )
    selected = select_alpha_by_validation(frame)
    assert selected["selected_alpha"] == "alpha0.0"


def test_build_overall_alpha_summary() -> None:
    detail = pd.DataFrame(
        [
            {"model": "raw", "alpha": "alpha0.0", "val_MAE_mean": 5.0, "val_macro_MAE_mean": 7.0, "test_MAE_mean": 4.0},
            {"model": "fusion", "alpha": "alpha0.0", "val_MAE_mean": 5.2, "val_macro_MAE_mean": 6.8, "test_MAE_mean": 4.1},
            {"model": "raw", "alpha": "alpha0.25", "val_MAE_mean": 5.1, "val_macro_MAE_mean": 6.5, "test_MAE_mean": 4.2},
            {"model": "fusion", "alpha": "alpha0.25", "val_MAE_mean": 5.0, "val_macro_MAE_mean": 6.2, "test_MAE_mean": 4.0},
        ]
    )
    summary = build_overall_alpha_summary(detail)
    row = summary.loc[summary["alpha"].eq("alpha0.25")].iloc[0]
    assert row["avg_val_MAE_mean"] == 5.05
    assert row["avg_val_macro_MAE_mean"] == 6.35
