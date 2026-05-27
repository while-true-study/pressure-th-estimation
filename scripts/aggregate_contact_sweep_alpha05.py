from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WINDOWS = [20, 30, 40]
MOVEMENT_VERSIONS = ["v5b", "v5c", "v5d"]
REPRESENTATIVE_RUNS = {
    (20, "v5c"): PROJECT_ROOT / "outputs" / "contact_experiments_secondary" / "tcn_w20_movement_contact_v5c_w20_targetnorm",
    (30, "v5c"): PROJECT_ROOT / "outputs" / "contact_experiments_secondary" / "tcn_w30_movement_contact_v5c_w30_targetnorm",
    (40, "v5d"): PROJECT_ROOT / "outputs" / "contact_experiments_primary" / "tcn_w40_movement_contact_v5d_w40_targetnorm",
}


def main() -> None:
    result = aggregate_contact_sweep_alpha05()
    print(result["report_path"])
    print(result["summary_path"])
    print(result["comparison_path"])


def aggregate_contact_sweep_alpha05(
    movement_root: Path | None = None,
    contact_root: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Path]:
    movement_root = movement_root or (PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05")
    contact_root = contact_root or (PROJECT_ROOT / "outputs" / "contact_sweep_alpha05")
    report_path = report_path or (PROJECT_ROOT / "docs" / "contact_sweep_alpha05_results.md")
    contact_root.mkdir(parents=True, exist_ok=True)
    rows = [load_pair(window, version, movement_root, contact_root) for window in WINDOWS for version in MOVEMENT_VERSIONS]
    summary = pd.DataFrame(rows).sort_values(["window", "movement_version"]).reset_index(drop=True)
    comparison = build_comparison(summary)
    summary_path = contact_root / "summary.csv"
    comparison_path = contact_root / "comparison.csv"
    summary.to_csv(summary_path, index=False)
    comparison.to_csv(comparison_path, index=False)
    report_path.write_text("\n".join(build_report(summary, comparison)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "summary_path": summary_path, "comparison_path": comparison_path}


def load_pair(window: int, version: str, movement_root: Path, contact_root: Path) -> dict[str, Any]:
    movement_metrics, movement_dir = load_metrics(movement_root / f"tcn_movement_fusion_{version}_targetnorm_subjectbalanced_sqrt_w{window}_targetnorm")
    contact_dir = contact_root / f"tcn_w{window}_movement_contact_{version}_w{window}_targetnorm"
    source = "sweep"
    if not (contact_dir / "metrics.json").exists() and (window, version) in REPRESENTATIVE_RUNS:
        contact_dir = REPRESENTATIVE_RUNS[(window, version)]
        source = "representative"
    contact_metrics, contact_dir = load_metrics(contact_dir)
    return {
        "window": window,
        "movement_version": version,
        "movement_run_dir": str(movement_dir),
        "movement_contact_run_dir": str(contact_dir),
        "movement_contact_source": source,
        "movement_MAE_mean": movement_metrics["MAE_mean"],
        "movement_contact_MAE_mean": contact_metrics["MAE_mean"],
        "movement_macro_MAE_mean": movement_metrics["macro_MAE_mean"],
        "movement_contact_macro_MAE_mean": contact_metrics["macro_MAE_mean"],
        "movement_MAE_T": movement_metrics["MAE_T"],
        "movement_MAE_H": movement_metrics["MAE_H"],
        "movement_contact_MAE_T": contact_metrics["MAE_T"],
        "movement_contact_MAE_H": contact_metrics["MAE_H"],
    }


def load_metrics(run_dir: Path) -> tuple[dict[str, Any], Path]:
    metrics_path = run_dir / "metrics.json"
    if not metrics_path.exists():
        raise FileNotFoundError(f"Required metrics file is missing: {metrics_path}")
    return json.loads(metrics_path.read_text(encoding="utf-8")), run_dir


def build_comparison(summary: pd.DataFrame) -> pd.DataFrame:
    frame = summary.copy()
    frame["micro_improvement_pct"] = [
        improvement_pct(candidate, baseline)
        for candidate, baseline in zip(frame["movement_contact_MAE_mean"], frame["movement_MAE_mean"])
    ]
    frame["macro_improvement_pct"] = [
        improvement_pct(candidate, baseline)
        for candidate, baseline in zip(frame["movement_contact_macro_MAE_mean"], frame["movement_macro_MAE_mean"])
    ]
    frame["interpretation"] = [
        interpretation_label(micro, macro)
        for micro, macro in zip(frame["micro_improvement_pct"], frame["macro_improvement_pct"])
    ]
    return frame[
        [
            "window",
            "movement_version",
            "movement_MAE_mean",
            "movement_contact_MAE_mean",
            "micro_improvement_pct",
            "movement_macro_MAE_mean",
            "movement_contact_macro_MAE_mean",
            "macro_improvement_pct",
            "interpretation",
        ]
    ].sort_values(["window", "movement_version"]).reset_index(drop=True)


def interpretation_label(micro: float, macro: float) -> str:
    if micro > 0 and macro > 0:
        return "accuracy_and_robustness"
    if micro <= 0 and macro > 0:
        return "robustness_only"
    if micro > 0 and macro <= 0:
        return "accuracy_only"
    return "not_useful"


def contact_claim_recommendation(comparison: pd.DataFrame) -> str:
    counts = Counter(comparison["interpretation"])
    if counts["accuracy_and_robustness"] >= 3:
        return "accuracy contribution"
    if counts["accuracy_and_robustness"] + counts["robustness_only"] >= 3:
        return "robustness contribution"
    return "auxiliary only"


def improvement_pct(candidate: float, baseline: float) -> float:
    if baseline == 0:
        raise ValueError("baseline must be non-zero")
    return (baseline - candidate) / baseline * 100.0


def build_report(summary: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    trained = int(summary["movement_contact_source"].eq("sweep").sum())
    reused = int(summary["movement_contact_source"].eq("representative").sum())
    best_micro = comparison.sort_values("micro_improvement_pct", ascending=False).iloc[0]
    best_macro = comparison.sort_values("macro_improvement_pct", ascending=False).iloc[0]
    counts = comparison["interpretation"].value_counts().sort_index()
    return [
        "# Contact Sweep Alpha05 Results",
        "",
        "## Summary",
        "",
        f"- Trained jobs: {trained}",
        f"- Reused jobs: {reused}",
        f"- Best micro improvement: w{int(best_micro['window'])} {best_micro['movement_version']} ({best_micro['micro_improvement_pct']:.3f}%)",
        f"- Best macro improvement: w{int(best_macro['window'])} {best_macro['movement_version']} ({best_macro['macro_improvement_pct']:.3f}%)",
        f"- Final contact claim recommendation: {contact_claim_recommendation(comparison)}",
        "",
        "## Interpretation Counts",
        "",
        df_block(counts.rename_axis("interpretation").reset_index(name="count"), "Label counts"),
        "",
        "## Runs",
        "",
        df_block(summary, "Sweep summary"),
        "",
        "## Comparisons",
        "",
        df_block(comparison, "Movement-only vs movement+contact"),
    ]


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


if __name__ == "__main__":
    main()
