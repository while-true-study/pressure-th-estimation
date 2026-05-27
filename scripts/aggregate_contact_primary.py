from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RUNS = {
    "raw": PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
    "raw_plus_movement_v5d": PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
    "raw_plus_contact": PROJECT_ROOT / "outputs" / "contact_experiments_primary" / "tcn_w40_raw_contact_w40_targetnorm",
    "raw_plus_movement_contact_v5d": PROJECT_ROOT / "outputs" / "contact_experiments_primary" / "tcn_w40_movement_contact_v5d_w40_targetnorm",
}


def main() -> None:
    result = aggregate_contact_primary()
    print(result["report_path"])
    print(result["summary_path"])
    print(result["comparison_path"])


def aggregate_contact_primary(
    output_root: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Path]:
    output_root = output_root or (PROJECT_ROOT / "outputs" / "contact_experiments_primary")
    output_root.mkdir(parents=True, exist_ok=True)
    report_path = report_path or (PROJECT_ROOT / "docs" / "contact_primary_w40_results.md")
    rows = [load_run(label, path) for label, path in RUNS.items()]
    summary = pd.DataFrame(rows)
    comparison = build_comparisons(summary)
    summary_path = output_root / "contact_primary_w40_summary.csv"
    comparison_path = output_root / "contact_primary_w40_comparison.csv"
    summary.to_csv(summary_path, index=False)
    comparison.to_csv(comparison_path, index=False)
    report_path.write_text("\n".join(build_report(summary, comparison)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "summary_path": summary_path, "comparison_path": comparison_path}


def load_run(label: str, run_dir: Path) -> dict[str, Any]:
    require_file(run_dir / "metrics.json")
    require_file(run_dir / "predictions_test.csv")
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    pred = pd.read_csv(run_dir / "predictions_test.csv", low_memory=False)
    bias = (
        pred.assign(error_h=lambda df: df["y_pred_H"] - df["y_true_H"])
        .groupby("subject_id", dropna=False)["error_h"]
        .mean()
        .to_dict()
    )
    return {
        "condition": label,
        "run_dir": str(run_dir),
        "MAE_T": metrics["MAE_T"],
        "MAE_H": metrics["MAE_H"],
        "MAE_mean": metrics["MAE_mean"],
        "RMSE_T": metrics["RMSE_T"],
        "RMSE_H": metrics["RMSE_H"],
        "RMSE_mean": metrics["RMSE_mean"],
        "macro_MAE_mean": metrics.get("macro_MAE_mean"),
        "macro_RMSE_mean": metrics.get("macro_RMSE_mean"),
        "bias_H_user01": bias.get("user01"),
        "bias_H_user02": bias.get("user02"),
        "bias_H_user03": bias.get("user03"),
    }


def build_comparisons(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    pairs = [
        ("raw_plus_contact", "raw", "Raw + Contact vs Raw"),
        ("raw_plus_movement_contact_v5d", "raw_plus_movement_v5d", "Raw + Movement + Contact vs Raw + Movement"),
        ("raw_plus_movement_contact_v5d", "raw", "Raw + Movement + Contact vs Raw"),
        ("raw_plus_contact", "raw_plus_movement_v5d", "Raw + Contact vs Raw + Movement"),
    ]
    indexed = summary.set_index("condition")
    for candidate_key, baseline_key, label in pairs:
        candidate = indexed.loc[candidate_key]
        baseline = indexed.loc[baseline_key]
        micro = improvement_pct(float(candidate["MAE_mean"]), float(baseline["MAE_mean"]))
        macro = improvement_pct(float(candidate["macro_MAE_mean"]), float(baseline["macro_MAE_mean"]))
        rows.append(
            {
                "comparison": label,
                "baseline": baseline_key,
                "candidate": candidate_key,
                "baseline_MAE_mean": baseline["MAE_mean"],
                "candidate_MAE_mean": candidate["MAE_mean"],
                "micro_improvement_pct": micro,
                "baseline_macro_MAE_mean": baseline["macro_MAE_mean"],
                "candidate_macro_MAE_mean": candidate["macro_MAE_mean"],
                "macro_improvement_pct": macro,
                "label": contact_label(micro, macro),
            }
        )
    return pd.DataFrame(rows)


def contact_label(micro_improvement: float, macro_improvement: float) -> str:
    if micro_improvement > 0 and macro_improvement > 0:
        return "accuracy_and_robustness_improvement"
    if micro_improvement > 0:
        return "accuracy_oriented_improvement"
    if macro_improvement > 0:
        return "robustness_oriented_improvement"
    return "not_useful"


def improvement_pct(candidate: float, baseline: float) -> float:
    if baseline == 0:
        raise ValueError("baseline must be non-zero")
    return (baseline - candidate) / baseline * 100.0


def build_report(summary: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    key = comparison.loc[comparison["comparison"].eq("Raw + Movement + Contact vs Raw + Movement")].iloc[0]
    proceed = bool(key["micro_improvement_pct"] > 0 or key["macro_improvement_pct"] > 0)
    lines = [
        "# Contact Primary W40 Results",
        "",
        "## Summary",
        "",
        df_block(summary, "Four-condition summary"),
        "",
        "## Comparisons",
        "",
        df_block(comparison, "Contact comparisons"),
        "",
        "## Decision",
        "",
        (
            "- Contact is useful in the primary setting because Raw + Movement + Contact improves over Raw + Movement in micro or macro MAE."
            if proceed
            else "- Contact worsens both micro and macro against Raw + Movement in the primary setting. Do not proceed to the contact sweep yet."
        ),
    ]
    return lines


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


def require_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required file is missing: {path}")


if __name__ == "__main__":
    main()
