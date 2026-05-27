from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:  # pragma: no cover
    plt = None


def main() -> None:
    output_root = PROJECT_ROOT / "outputs" / "tcn_baseline_sweep_alpha05"
    result = aggregate_sweep(output_root)
    print(result["report_path"])
    print(result["summary_path"])


def aggregate_sweep(output_root: Path) -> dict[str, Path]:
    rows = []
    for run_dir in sorted(output_root.iterdir()):
        if not run_dir.is_dir():
            continue
        metrics_path = run_dir / "metrics.json"
        if not metrics_path.exists():
            continue
        rows.append(load_run_row(run_dir))
    summary = pd.DataFrame(rows).sort_values(["window", "model_type", "movement_version"]).reset_index(drop=True)
    summary_path = output_root / "summary.csv"
    summary.to_csv(summary_path, index=False)

    comparison = build_comparison_table(summary)
    comparison_path = output_root / "comparison.csv"
    comparison.to_csv(comparison_path, index=False)
    if plt is not None and not comparison.empty:
        plot_heatmap(comparison, value_col="improvement_pct", path=output_root / "improvement_heatmap_micro.png", title="Micro MAE Improvement (%)")
        plot_heatmap(comparison, value_col="macro_improvement_pct", path=output_root / "improvement_heatmap_macro.png", title="Macro MAE Improvement (%)")

    report_path = PROJECT_ROOT / "docs" / "tcn_baseline_sweep_alpha05_results.md"
    report_path.write_text("\n".join(build_report(summary, comparison)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "summary_path": summary_path}


def load_run_row(run_dir: Path) -> dict[str, Any]:
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    training_log = pd.read_csv(run_dir / "training_log.csv") if (run_dir / "training_log.csv").exists() else pd.DataFrame()
    best_epoch = None
    if not training_log.empty:
        val_col = "val_loss_normalized" if "val_loss_normalized" in training_log.columns else "val_loss"
        best_epoch = int(training_log.loc[training_log[val_col].idxmin(), "epoch"])
    model_type, movement_version = infer_model_fields(run_dir.name)
    return {
        "run_name": run_dir.name,
        "window": int(metrics["window_seconds"]),
        "model_type": model_type,
        "movement_version": movement_version,
        "MAE_T": metrics["MAE_T"],
        "MAE_H": metrics["MAE_H"],
        "RMSE_T": metrics["RMSE_T"],
        "RMSE_H": metrics["RMSE_H"],
        "MAE_mean": metrics["MAE_mean"],
        "RMSE_mean": metrics["RMSE_mean"],
        "macro_MAE_T": metrics.get("macro_MAE_T"),
        "macro_MAE_H": metrics.get("macro_MAE_H"),
        "macro_MAE_mean": metrics.get("macro_MAE_mean"),
        "macro_RMSE_mean": metrics.get("macro_RMSE_mean"),
        "best_val_loss": metrics.get("best_val_loss"),
        "best_epoch": best_epoch,
    }


def infer_model_fields(run_name: str) -> tuple[str, str]:
    if "tcn_raw" in run_name:
        return "raw", "none"
    for version in ["v5a", "v5b", "v5c", "v5d"]:
        if version in run_name:
            return "movement_fusion", version
    return "unknown", "unknown"


def build_comparison_table(summary: pd.DataFrame) -> pd.DataFrame:
    rows = []
    raw_rows = summary.loc[summary["model_type"].eq("raw")].set_index("window")
    fusion_rows = summary.loc[summary["model_type"].eq("movement_fusion")]
    for _, fusion in fusion_rows.iterrows():
        raw = raw_rows.loc[int(fusion["window"])]
        improvement = improvement_pct(float(fusion["MAE_mean"]), float(raw["MAE_mean"]))
        macro_improvement = improvement_pct(float(fusion["macro_MAE_mean"]), float(raw["macro_MAE_mean"]))
        rows.append(
            {
                "window": int(fusion["window"]),
                "movement_version": str(fusion["movement_version"]),
                "raw_MAE_mean": float(raw["MAE_mean"]),
                "fusion_MAE_mean": float(fusion["MAE_mean"]),
                "difference": float(raw["MAE_mean"] - fusion["MAE_mean"]),
                "improvement_pct": improvement,
                "raw_macro_MAE_mean": float(raw["macro_MAE_mean"]),
                "fusion_macro_MAE_mean": float(fusion["macro_MAE_mean"]),
                "macro_improvement_pct": macro_improvement,
                "label": meaningful_label(improvement, macro_improvement),
            }
        )
    return pd.DataFrame(rows).sort_values(["window", "movement_version"]).reset_index(drop=True)


def meaningful_label(improvement_pct_value: float, macro_improvement_pct_value: float) -> str:
    if improvement_pct_value >= 2.0 and macro_improvement_pct_value >= 2.0:
        return "Meaningful"
    if improvement_pct_value > 0:
        return "Inconclusive"
    return "Not meaningful"


def improvement_pct(candidate: float, baseline: float) -> float:
    if baseline == 0:
        raise ValueError("baseline must be non-zero")
    return (baseline - candidate) / baseline * 100.0


def build_report(summary: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    best_micro = comparison.sort_values("improvement_pct", ascending=False).iloc[0] if not comparison.empty else None
    best_macro = comparison.sort_values("macro_improvement_pct", ascending=False).iloc[0] if not comparison.empty else None
    lines = [
        "# TCN Baseline Sweep Alpha=0.5 Results",
        "",
        "## Summary Table",
        "",
        df_block(summary, "Per-run summary"),
        "",
        "## Fusion vs Raw Comparison",
        "",
        df_block(comparison, "Per-window fusion comparison"),
    ]
    if best_micro is not None and best_macro is not None:
        lines.extend(
            [
                "",
                "## Best Conditions",
                "",
                f"- Best micro MAE improvement: `w{int(best_micro['window'])} {best_micro['movement_version']}` at `{best_micro['improvement_pct']:.2f}%`.",
                f"- Best macro MAE improvement: `w{int(best_macro['window'])} {best_macro['movement_version']}` at `{best_macro['macro_improvement_pct']:.2f}%`.",
            ]
        )
    return lines


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


def plot_heatmap(comparison: pd.DataFrame, value_col: str, path: Path, title: str) -> None:
    versions = ["v5a", "v5b", "v5c", "v5d"]
    windows = sorted(comparison["window"].unique())
    matrix = []
    for window in windows:
        row = []
        window_df = comparison.loc[comparison["window"].eq(window)].set_index("movement_version")
        for version in versions:
            row.append(float(window_df.loc[version, value_col]) if version in window_df.index else math.nan)
        matrix.append(row)
    fig, ax = plt.subplots(figsize=(6, 3))
    im = ax.imshow(matrix, cmap="RdYlGn", aspect="auto")
    ax.set_xticks(range(len(versions)), versions)
    ax.set_yticks(range(len(windows)), [f"w{window}" for window in windows])
    ax.set_title(title)
    for i, window in enumerate(windows):
        for j, version in enumerate(versions):
            value = matrix[i][j]
            label = "NA" if math.isnan(value) else f"{value:.1f}"
            ax.text(j, i, label, ha="center", va="center", color="black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
