from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

MAIN_ROWS = [
    (20, "raw", "none"),
    (20, "movement_fusion", "v5c"),
    (30, "raw", "none"),
    (30, "movement_fusion", "v5b"),
    (30, "movement_fusion", "v5c"),
    (40, "raw", "none"),
    (40, "movement_fusion", "v5c"),
    (40, "movement_fusion", "v5d"),
]


def main() -> None:
    result = freeze_results()
    print(result["summary_report"])
    print(result["paper_main_csv"])
    print(result["paper_comparison_csv"])


def freeze_results(
    summary_csv: Path | None = None,
    comparison_csv: Path | None = None,
    report_path: Path | None = None,
    paper_main_csv: Path | None = None,
    paper_comparison_csv: Path | None = None,
) -> dict[str, Path]:
    summary_csv = summary_csv or (PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "summary.csv")
    comparison_csv = comparison_csv or (PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "comparison.csv")
    report_path = report_path or (PROJECT_ROOT / "docs" / "frozen_tcn_baseline_alpha05_summary.md")
    paper_main_csv = paper_main_csv or (PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "paper_table_main.csv")
    paper_comparison_csv = paper_comparison_csv or (PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05" / "paper_table_comparison.csv")

    summary = pd.read_csv(summary_csv)
    comparison = pd.read_csv(comparison_csv)

    main_table = build_paper_main_table(summary)
    comparison_table = build_paper_comparison_table(comparison)
    main_table.to_csv(paper_main_csv, index=False)
    comparison_table.to_csv(paper_comparison_csv, index=False)

    best_micro = comparison.sort_values("improvement_pct", ascending=False).iloc[0]
    best_macro = comparison.sort_values("macro_improvement_pct", ascending=False).iloc[0]
    report_path.write_text(
        "\n".join(build_report(summary, comparison, best_micro, best_macro)).rstrip() + "\n",
        encoding="utf-8",
    )
    return {
        "summary_report": report_path,
        "paper_main_csv": paper_main_csv,
        "paper_comparison_csv": paper_comparison_csv,
    }


def build_paper_main_table(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for window, model_type, version in MAIN_ROWS:
        mask = summary["window"].eq(window) & summary["model_type"].eq(model_type) & summary["movement_version"].eq(version)
        row = summary.loc[mask].iloc[0]
        rows.append(
            {
                "window": int(row["window"]),
                "model": "raw" if row["model_type"] == "raw" else "raw_plus_movement",
                "version": row["movement_version"],
                "MAE_T": row["MAE_T"],
                "MAE_H": row["MAE_H"],
                "MAE_mean": row["MAE_mean"],
                "RMSE_T": row["RMSE_T"],
                "RMSE_H": row["RMSE_H"],
                "RMSE_mean": row["RMSE_mean"],
                "macro_MAE_mean": row["macro_MAE_mean"],
            }
        )
    return pd.DataFrame(rows)


def build_paper_comparison_table(comparison: pd.DataFrame) -> pd.DataFrame:
    frame = comparison.copy()
    frame["meaningful"] = frame["label"]
    cols = [
        "window",
        "movement_version",
        "raw_MAE_mean",
        "fusion_MAE_mean",
        "improvement_pct",
        "raw_macro_MAE_mean",
        "fusion_macro_MAE_mean",
        "macro_improvement_pct",
        "meaningful",
    ]
    out = frame[cols].copy()
    out = out.rename(columns={"movement_version": "version"})
    return out


def build_report(
    summary: pd.DataFrame,
    comparison: pd.DataFrame,
    best_micro: pd.Series,
    best_macro: pd.Series,
) -> list[str]:
    lines = [
        "# Frozen TCN Baseline Alpha=0.5 Summary",
        "",
        "## Fixed Policy",
        "",
        "- `experiment_mode=baseline_replication_split`",
        "- `target_normalization=true`",
        "- `sampling.strategy=subject_balanced`",
        "- `sampling.alpha=0.5`",
        "- `model.family=tcn`",
        "",
        "## Timestamp Limitation",
        "",
        "- `user02/user03` are row-order-based fixed-length sequence windows, not defensible real-time wall-clock windows.",
        "- This baseline should be described as sequence-window replication under the pragmatic baseline policy.",
        "",
        "## Alpha Selection Reason",
        "",
        "- `alpha=0.5` was fixed by validation, not by repeated test tuning.",
        "- It provided the best validation macro robustness among candidates that stayed within the allowed validation micro degradation threshold.",
        "",
        "## Raw vs Movement Fusion",
        "",
        df_block(comparison, "Fusion vs raw comparison"),
        "",
        "## Per-Run Metrics",
        "",
        df_block(summary, "Micro and macro summary"),
        "",
        "## Selected Conditions",
        "",
        f"- Best micro condition: `w{int(best_micro['window'])} {best_micro['movement_version']}` with `improvement_pct={best_micro['improvement_pct']:.2f}%` and `macro_improvement_pct={best_micro['macro_improvement_pct']:.2f}%`.",
        f"- Best macro condition: `w{int(best_macro['window'])} {best_macro['movement_version']}` with `macro_improvement_pct={best_macro['macro_improvement_pct']:.2f}%` and `improvement_pct={best_macro['improvement_pct']:.2f}%`.",
        "- `w40 v5d` is selected as the main baseline condition because it gives the strongest micro MAE improvement while still improving macro-subject MAE.",
        "- `w30 v5c` is retained as a macro-robust secondary condition because its macro improvement is strongest while micro performance remains positive.",
        "",
        "## Frozen Interpretation",
        "",
        "- This baseline reproduces the qualitative trend of the senior movement-fusion study, but exact numerical matching is not expected due to differences in preprocessing, timestamp policy, file exclusion, sampling policy, and target normalization.",
    ]
    return lines


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


if __name__ == "__main__":
    main()
