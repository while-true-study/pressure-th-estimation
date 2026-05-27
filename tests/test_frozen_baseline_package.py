from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from scripts.check_contact_feature_readiness import check_contact_feature_readiness
from scripts.freeze_tcn_baseline_results import freeze_results


def test_frozen_baseline_summary_generation(tmp_path: Path) -> None:
    out_dir = tmp_path / "outputs"
    out_dir.mkdir()
    summary = pd.DataFrame(
        [
            {"window": 20, "model_type": "raw", "movement_version": "none", "MAE_T": 1.0, "MAE_H": 2.0, "MAE_mean": 1.5, "RMSE_T": 1.1, "RMSE_H": 2.1, "RMSE_mean": 1.6, "macro_MAE_mean": 1.8},
            {"window": 20, "model_type": "movement_fusion", "movement_version": "v5c", "MAE_T": 0.9, "MAE_H": 1.8, "MAE_mean": 1.35, "RMSE_T": 1.0, "RMSE_H": 2.0, "RMSE_mean": 1.5, "macro_MAE_mean": 1.6},
            {"window": 30, "model_type": "raw", "movement_version": "none", "MAE_T": 1.0, "MAE_H": 2.0, "MAE_mean": 1.5, "RMSE_T": 1.1, "RMSE_H": 2.1, "RMSE_mean": 1.6, "macro_MAE_mean": 1.8},
            {"window": 30, "model_type": "movement_fusion", "movement_version": "v5b", "MAE_T": 0.9, "MAE_H": 1.7, "MAE_mean": 1.3, "RMSE_T": 1.0, "RMSE_H": 1.9, "RMSE_mean": 1.45, "macro_MAE_mean": 1.5},
            {"window": 30, "model_type": "movement_fusion", "movement_version": "v5c", "MAE_T": 0.95, "MAE_H": 1.8, "MAE_mean": 1.375, "RMSE_T": 1.05, "RMSE_H": 1.95, "RMSE_mean": 1.5, "macro_MAE_mean": 1.4},
            {"window": 40, "model_type": "raw", "movement_version": "none", "MAE_T": 1.0, "MAE_H": 2.0, "MAE_mean": 1.5, "RMSE_T": 1.1, "RMSE_H": 2.1, "RMSE_mean": 1.6, "macro_MAE_mean": 1.8},
            {"window": 40, "model_type": "movement_fusion", "movement_version": "v5c", "MAE_T": 0.8, "MAE_H": 1.7, "MAE_mean": 1.25, "RMSE_T": 0.9, "RMSE_H": 1.9, "RMSE_mean": 1.4, "macro_MAE_mean": 1.55},
            {"window": 40, "model_type": "movement_fusion", "movement_version": "v5d", "MAE_T": 0.7, "MAE_H": 1.6, "MAE_mean": 1.15, "RMSE_T": 0.8, "RMSE_H": 1.8, "RMSE_mean": 1.3, "macro_MAE_mean": 1.45},
        ]
    )
    comparison = pd.DataFrame(
        [
            {"window": 20, "movement_version": "v5c", "raw_MAE_mean": 1.5, "fusion_MAE_mean": 1.35, "improvement_pct": 10.0, "raw_macro_MAE_mean": 1.8, "fusion_macro_MAE_mean": 1.6, "macro_improvement_pct": 11.1, "label": "Meaningful"},
            {"window": 30, "movement_version": "v5b", "raw_MAE_mean": 1.5, "fusion_MAE_mean": 1.3, "improvement_pct": 13.3, "raw_macro_MAE_mean": 1.8, "fusion_macro_MAE_mean": 1.5, "macro_improvement_pct": 16.7, "label": "Meaningful"},
            {"window": 30, "movement_version": "v5c", "raw_MAE_mean": 1.5, "fusion_MAE_mean": 1.375, "improvement_pct": 8.3, "raw_macro_MAE_mean": 1.8, "fusion_macro_MAE_mean": 1.4, "macro_improvement_pct": 22.2, "label": "Meaningful"},
            {"window": 40, "movement_version": "v5c", "raw_MAE_mean": 1.5, "fusion_MAE_mean": 1.25, "improvement_pct": 16.7, "raw_macro_MAE_mean": 1.8, "fusion_macro_MAE_mean": 1.55, "macro_improvement_pct": 13.9, "label": "Meaningful"},
            {"window": 40, "movement_version": "v5d", "raw_MAE_mean": 1.5, "fusion_MAE_mean": 1.15, "improvement_pct": 23.3, "raw_macro_MAE_mean": 1.8, "fusion_macro_MAE_mean": 1.45, "macro_improvement_pct": 19.4, "label": "Meaningful"},
        ]
    )
    summary_csv = tmp_path / "summary.csv"
    comparison_csv = tmp_path / "comparison.csv"
    summary.to_csv(summary_csv, index=False)
    comparison.to_csv(comparison_csv, index=False)
    result = freeze_results(
        summary_csv=summary_csv,
        comparison_csv=comparison_csv,
        report_path=tmp_path / "report.md",
        paper_main_csv=tmp_path / "paper_main.csv",
        paper_comparison_csv=tmp_path / "paper_comparison.csv",
    )
    assert result["summary_report"].exists()
    assert result["paper_main_csv"].exists()
    assert result["paper_comparison_csv"].exists()
    text = result["summary_report"].read_text(encoding="utf-8")
    assert "w40 v5d" in text


def test_contact_readiness_checker_detects_missing_invalid(tmp_path: Path) -> None:
    processed_root = tmp_path / "data" / "processed"
    for subject in ["user01", "user02", "user03"]:
        for window in [20, 30, 40]:
            out = processed_root / subject / f"w{window}"
            out.mkdir(parents=True, exist_ok=True)
            meta = pd.DataFrame({"window_id": ["a", "b"]})
            meta.to_csv(out / "meta.csv", index=False)
            if subject == "user02" and window == 30:
                continue
            features = pd.DataFrame(
                {
                    "window_id": ["a", "b"],
                    "normalized_entropy_mean": [0.1, 0.2],
                    "cop_x_mean": [0.0, 0.1],
                    "contact_ratio_mean": [0.3, 0.4],
                    "top1_ratio_mean": [0.5, 0.6],
                    "top2_ratio_mean": [0.7, 0.8],
                }
            )
            if subject == "user03" and window == 40:
                features.loc[0, "cop_x_mean"] = float("nan")
            features.to_csv(out / "contact_features.csv", index=False)
    result = check_contact_feature_readiness(processed_root=processed_root, report_path=tmp_path / "readiness.md")
    assert result["report_path"].exists()
    text = result["report_path"].read_text(encoding="utf-8")
    assert "missing contact_features.csv" in text
    assert "NaN/inf detected" in text


def test_contact_config_files_exist_and_use_alpha05() -> None:
    root = Path(__file__).resolve().parents[1] / "configs" / "contact_experiments"
    names = [
        "tcn_w40_raw_contact.yaml",
        "tcn_w40_movement_contact_v5d.yaml",
        "tcn_w30_raw_contact.yaml",
        "tcn_w30_movement_contact_v5c.yaml",
        "tcn_w20_raw_contact.yaml",
        "tcn_w20_movement_contact_v5c.yaml",
    ]
    for name in names:
        text = (root / name).read_text(encoding="utf-8")
        assert "alpha: 0.5" in text
