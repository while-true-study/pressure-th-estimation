from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    result = aggregate_contact_secondary()
    print(result["report_path"])
    print(result["summary_path"])
    print(result["comparison_path"])


def aggregate_contact_secondary(
    output_root: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Path]:
    output_root = output_root or (PROJECT_ROOT / "outputs" / "contact_experiments_secondary")
    report_path = report_path or (PROJECT_ROOT / "docs" / "contact_secondary_results.md")
    output_root.mkdir(parents=True, exist_ok=True)
    rows = []
    for window in [30, 20]:
        rows.extend(load_window_rows(window, output_root))
    summary = pd.DataFrame(rows).sort_values(["window", "condition"]).reset_index(drop=True)
    comparison = build_secondary_comparisons(summary)
    summary_path = output_root / "contact_secondary_summary.csv"
    comparison_path = output_root / "contact_secondary_comparison.csv"
    summary.to_csv(summary_path, index=False)
    comparison.to_csv(comparison_path, index=False)
    report_path.write_text("\n".join(build_report(summary, comparison)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "summary_path": summary_path, "comparison_path": comparison_path}


def load_window_rows(window: int, output_root: Path) -> list[dict[str, Any]]:
    return [
        load_run(window, "raw", PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / f"tcn_raw_targetnorm_subjectbalanced_sqrt_w{window}_targetnorm"),
        load_run(window, "raw_plus_movement_v5c", PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / f"tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt_w{window}_targetnorm"),
        load_run(window, "raw_plus_contact", output_root / f"tcn_w{window}_raw_contact_w{window}_targetnorm"),
        load_run(window, "raw_plus_movement_contact_v5c", output_root / f"tcn_w{window}_movement_contact_v5c_w{window}_targetnorm"),
    ]


def load_run(window: int, condition: str, run_dir: Path) -> dict[str, Any]:
    metrics_path = run_dir / "metrics.json"
    if not metrics_path.exists():
        raise FileNotFoundError(f"Required metrics file is missing: {metrics_path}")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    return {
        "window": window,
        "condition": condition,
        "run_dir": str(run_dir),
        "MAE_T": metrics["MAE_T"],
        "MAE_H": metrics["MAE_H"],
        "MAE_mean": metrics["MAE_mean"],
        "RMSE_T": metrics["RMSE_T"],
        "RMSE_H": metrics["RMSE_H"],
        "RMSE_mean": metrics["RMSE_mean"],
        "macro_MAE_mean": metrics.get("macro_MAE_mean"),
        "macro_RMSE_mean": metrics.get("macro_RMSE_mean"),
    }


def build_secondary_comparisons(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    pairs = [
        ("Raw + Contact vs Raw", "raw", "raw_plus_contact"),
        ("Raw + Movement + Contact vs Raw + Movement", "raw_plus_movement_v5c", "raw_plus_movement_contact_v5c"),
        ("Raw + Movement + Contact vs Raw", "raw", "raw_plus_movement_contact_v5c"),
        ("Raw + Contact vs Raw + Movement", "raw_plus_movement_v5c", "raw_plus_contact"),
    ]
    for window, frame in summary.groupby("window"):
        indexed = frame.set_index("condition")
        for name, baseline_key, candidate_key in pairs:
            baseline = indexed.loc[baseline_key]
            candidate = indexed.loc[candidate_key]
            micro = improvement_pct(float(candidate["MAE_mean"]), float(baseline["MAE_mean"]))
            macro = improvement_pct(float(candidate["macro_MAE_mean"]), float(baseline["macro_MAE_mean"]))
            rows.append(
                {
                    "window": int(window),
                    "comparison_name": name,
                    "baseline_condition": baseline_key,
                    "candidate_condition": candidate_key,
                    "baseline_MAE_mean": baseline["MAE_mean"],
                    "candidate_MAE_mean": candidate["MAE_mean"],
                    "micro_improvement_pct": micro,
                    "baseline_macro_MAE_mean": baseline["macro_MAE_mean"],
                    "candidate_macro_MAE_mean": candidate["macro_MAE_mean"],
                    "macro_improvement_pct": macro,
                    "interpretation": interpretation_label(micro, macro),
                }
            )
    return pd.DataFrame(rows).sort_values(["window", "comparison_name"]).reset_index(drop=True)


def interpretation_label(micro: float, macro: float) -> str:
    if micro > 0 and macro > 0:
        return "accuracy_improvement"
    if micro <= 0 and macro > 0:
        return "robustness_oriented"
    if micro > 0 and macro <= 0:
        return "micro_only"
    return "not_useful"


def improvement_pct(candidate: float, baseline: float) -> float:
    if baseline == 0:
        raise ValueError("baseline must be non-zero")
    return (baseline - candidate) / baseline * 100.0


def build_report(summary: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    return [
        "# Contact Secondary Results",
        "",
        "## Summary",
        "",
        df_block(summary, "Secondary four-condition summary"),
        "",
        "## Comparisons",
        "",
        df_block(comparison, "Secondary contact comparisons"),
    ]


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


if __name__ == "__main__":
    main()
