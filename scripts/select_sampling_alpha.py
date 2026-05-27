from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import torch
import yaml
from torch.utils.data import DataLoader

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.training.dataset import ProcessedWindowDataset
from src.training.evaluate import predict
from src.training.train import TargetScaler, build_model, resolve_device

DEFAULT_RUNS = {
    "raw": {
        "alpha0.0": PROJECT_ROOT / "outputs" / "baseline_replication" / "tcn_raw_w40_targetnorm",
        "alpha0.25": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_alpha025" / "tcn_raw_targetnorm_subjectbalanced_alpha025_w40_targetnorm",
        "alpha0.5": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_sqrt" / "tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
        "alpha1.0": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced" / "tcn_raw_targetnorm_subjectbalanced_w40_targetnorm",
    },
    "fusion": {
        "alpha0.0": PROJECT_ROOT / "outputs" / "baseline_replication" / "tcn_movement_fusion_v5d_w40_targetnorm",
        "alpha0.25": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_alpha025" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_alpha025_w40_targetnorm",
        "alpha0.5": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_sqrt" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
        "alpha1.0": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_w40_targetnorm",
    },
}


def main() -> None:
    report_path = PROJECT_ROOT / "docs" / "sampling_alpha_selection_report.md"
    result = generate_sampling_alpha_selection_report(report_path=report_path)
    print(result["report_path"])


def generate_sampling_alpha_selection_report(
    report_path: Path | None = None,
    processed_root: Path | None = None,
    split_path: Path | None = None,
) -> dict[str, Any]:
    processed_root = processed_root or (PROJECT_ROOT / "data" / "processed")
    split_path = split_path or (processed_root / "baseline_replication_splits.json")
    device = resolve_device("cuda" if torch.cuda.is_available() else "cpu")

    detail_rows: list[dict[str, Any]] = []
    bias_rows: list[dict[str, Any]] = []
    for model_name, runs in DEFAULT_RUNS.items():
        for alpha_label, run_dir in runs.items():
            result = evaluate_saved_run(run_dir, processed_root, split_path, device)
            metrics = result["val_metrics"]
            test_metrics = result["test_metrics"]
            detail_rows.append(
                {
                    "model": model_name,
                    "alpha": alpha_label,
                    "run_dir": str(run_dir),
                    "val_MAE_mean": metrics["MAE_mean"],
                    "val_macro_MAE_mean": metrics["macro_MAE_mean"],
                    "val_MAE_H": metrics["MAE_H"],
                    "val_macro_MAE_H": metrics["macro_MAE_H"],
                    "test_MAE_mean": test_metrics["MAE_mean"],
                    "test_macro_MAE_mean": test_metrics["macro_MAE_mean"],
                }
            )
            for subject_id, bias_h in result["val_bias_by_subject"].items():
                bias_rows.append({"model": model_name, "alpha": alpha_label, "subject_id": subject_id, "val_bias_H": bias_h})

    detail_df = pd.DataFrame(detail_rows).sort_values(["model", "alpha"]).reset_index(drop=True)
    bias_df = pd.DataFrame(bias_rows).sort_values(["model", "alpha", "subject_id"]).reset_index(drop=True)
    recommendation_rows = []
    for model_name in sorted(detail_df["model"].unique()):
        subset = detail_df.loc[detail_df["model"].eq(model_name)].copy()
        selected = select_alpha_by_validation(subset)
        recommendation_rows.append({"model": model_name, **selected})
    recommendation_df = pd.DataFrame(recommendation_rows)
    overall_df = build_overall_alpha_summary(detail_df)
    overall_selected = select_alpha_by_validation(overall_df.rename(columns={"avg_val_MAE_mean": "val_MAE_mean", "avg_val_macro_MAE_mean": "val_macro_MAE_mean"}))

    report_path = report_path or (PROJECT_ROOT / "docs" / "sampling_alpha_selection_report.md")
    report_path.write_text(
        "\n".join(build_report(detail_df, bias_df, recommendation_df, overall_df, overall_selected)).rstrip() + "\n",
        encoding="utf-8",
    )
    return {"report_path": report_path, "detail": detail_df, "bias": bias_df, "recommendation": recommendation_df}


def evaluate_saved_run(
    run_dir: Path,
    processed_root: Path,
    split_path: Path,
    device: torch.device,
) -> dict[str, Any]:
    _require_file(run_dir / "best_model.pt")
    _require_file(run_dir / "config_snapshot.yaml")
    _require_file(run_dir / "metrics.json")
    config = yaml.safe_load((run_dir / "config_snapshot.yaml").read_text(encoding="utf-8"))
    metrics_payload = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    window_seconds = int(metrics_payload["window_seconds"])
    feature_type = str(config["feature_type"])
    movement_version = config.get("movement_version")

    val_ds = ProcessedWindowDataset.from_split(
        processed_root=processed_root,
        split_path=split_path,
        split_name="val",
        window_seconds=window_seconds,
        feature_type=feature_type,
        movement_version=movement_version,
        include_metadata=True,
    )
    test_ds = ProcessedWindowDataset.from_split(
        processed_root=processed_root,
        split_path=split_path,
        split_name="test",
        window_seconds=window_seconds,
        feature_type=feature_type,
        movement_version=movement_version,
        include_metadata=True,
    )
    model = build_model(config, val_ds).to(device)
    state = torch.load(run_dir / "best_model.pt", map_location=device)
    model.load_state_dict(state)
    scaler = None
    scaler_path = run_dir / "target_scaler.json"
    if scaler_path.exists():
        scaler = TargetScaler.from_dict(json.loads(scaler_path.read_text(encoding="utf-8")))

    val_result = predict(model, DataLoader(val_ds, batch_size=256, shuffle=False), device, feature_type, target_scaler=scaler)
    test_result = predict(model, DataLoader(test_ds, batch_size=256, shuffle=False), device, feature_type, target_scaler=scaler)
    val_pred = pd.DataFrame(val_result["predictions"])
    bias = (
        val_pred.assign(error_h=lambda df: df["y_pred_H"] - df["y_true_H"])
        .groupby("subject_id", dropna=False)["error_h"]
        .mean()
        .to_dict()
    )
    return {
        "val_metrics": val_result["metrics"],
        "test_metrics": test_result["metrics"],
        "val_bias_by_subject": {str(key): float(value) for key, value in bias.items()},
    }


def select_alpha_by_validation(frame: pd.DataFrame) -> dict[str, Any]:
    baseline = frame.loc[frame["alpha"].eq("alpha0.0")].iloc[0]
    threshold = float(baseline["val_MAE_mean"]) * 1.05
    eligible = frame.loc[frame["val_MAE_mean"].le(threshold)].copy()
    if eligible.empty:
        chosen = baseline
        reason = "No candidate stayed within +5% validation micro MAE_mean of alpha0.0."
    else:
        chosen = eligible.sort_values(["val_macro_MAE_mean", "val_MAE_mean", "alpha"]).iloc[0]
        reason = "Selected by lowest validation macro_MAE_mean among candidates within +5% validation micro MAE_mean of alpha0.0."
    return {
        "selected_alpha": str(chosen["alpha"]),
        "selected_val_MAE_mean": float(chosen["val_MAE_mean"]),
        "selected_val_macro_MAE_mean": float(chosen["val_macro_MAE_mean"]),
        "micro_threshold": threshold,
        "reason": reason,
    }


def build_overall_alpha_summary(detail_df: pd.DataFrame) -> pd.DataFrame:
    return (
        detail_df.groupby("alpha", as_index=False)
        .agg(
            avg_val_MAE_mean=("val_MAE_mean", "mean"),
            avg_val_macro_MAE_mean=("val_macro_MAE_mean", "mean"),
            avg_test_MAE_mean=("test_MAE_mean", "mean"),
        )
        .sort_values("alpha")
        .reset_index(drop=True)
    )


def build_report(
    detail_df: pd.DataFrame,
    bias_df: pd.DataFrame,
    recommendation_df: pd.DataFrame,
    overall_df: pd.DataFrame,
    overall_selected: dict[str, Any],
) -> list[str]:
    lines = [
        "# Sampling Alpha Selection Report",
        "",
        "## Selection Policy",
        "",
        "- Selection uses validation metrics only.",
        "- Primary criterion: lowest validation `macro_MAE_mean`.",
        "- Constraint: validation `MAE_mean` must not degrade by more than 5% relative to `alpha0.0`.",
        "- Test metrics are included only as exploratory post-hoc context.",
        "",
        "## Validation Summary",
        "",
        _df_block(detail_df, "Per-run validation/test summary"),
        "",
        "## Validation Humidity Bias By Subject",
        "",
        _df_block(bias_df, "Per-subject validation humidity bias"),
        "",
        "## Model-Specific Recommendation",
        "",
        _df_block(recommendation_df, "Recommended alpha by model"),
        "",
        "## Overall Alpha Summary",
        "",
        _df_block(overall_df, "Average across raw and fusion"),
        "",
        f"- Overall selected alpha: `{overall_selected['selected_alpha']}`",
        f"- Reason: {overall_selected['reason']}",
    ]
    return lines


def _df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


def _require_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required file is missing: {path}")


if __name__ == "__main__":
    main()
