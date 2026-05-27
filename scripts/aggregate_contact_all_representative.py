from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    result = aggregate_all_representative()
    print(result["report_path"])
    print(result["summary_path"])
    print(result["comparison_path"])


def aggregate_all_representative(
    primary_summary: Path | None = None,
    primary_comparison: Path | None = None,
    secondary_summary: Path | None = None,
    secondary_comparison: Path | None = None,
    report_path: Path | None = None,
    summary_path: Path | None = None,
    comparison_path: Path | None = None,
) -> dict[str, Path]:
    primary_summary = primary_summary or (PROJECT_ROOT / "outputs" / "contact_experiments_primary" / "contact_primary_w40_summary.csv")
    primary_comparison = primary_comparison or (PROJECT_ROOT / "outputs" / "contact_experiments_primary" / "contact_primary_w40_comparison.csv")
    secondary_summary = secondary_summary or (PROJECT_ROOT / "outputs" / "contact_experiments_secondary" / "contact_secondary_summary.csv")
    secondary_comparison = secondary_comparison or (PROJECT_ROOT / "outputs" / "contact_experiments_secondary" / "contact_secondary_comparison.csv")
    report_path = report_path or (PROJECT_ROOT / "docs" / "contact_representative_summary.md")
    summary_path = summary_path or (PROJECT_ROOT / "outputs" / "contact_representative_summary.csv")
    comparison_path = comparison_path or (PROJECT_ROOT / "outputs" / "contact_representative_comparison.csv")

    primary_s = pd.read_csv(primary_summary)
    primary_s["window"] = 40
    primary_s["movement_version"] = "v5d"
    secondary_s = pd.read_csv(secondary_summary)
    secondary_s["movement_version"] = "v5c"
    summary = pd.concat([primary_s[secondary_s.columns], secondary_s], ignore_index=True)

    primary_c = normalize_primary_comparison(pd.read_csv(primary_comparison))
    secondary_c = pd.read_csv(secondary_comparison)
    secondary_c["movement_version"] = "v5c"
    comparison = pd.concat([primary_c[secondary_c.columns], secondary_c], ignore_index=True)

    summary.to_csv(summary_path, index=False)
    comparison.to_csv(comparison_path, index=False)
    report_path.write_text("\n".join(build_report(summary, comparison)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "summary_path": summary_path, "comparison_path": comparison_path}


def normalize_primary_comparison(frame: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(
        {
            "window": 40,
            "comparison_name": frame["comparison"],
            "baseline_condition": frame["baseline"],
            "candidate_condition": frame["candidate"],
            "baseline_MAE_mean": frame["baseline_MAE_mean"],
            "candidate_MAE_mean": frame["candidate_MAE_mean"],
            "micro_improvement_pct": frame["micro_improvement_pct"],
            "baseline_macro_MAE_mean": frame["baseline_macro_MAE_mean"],
            "candidate_macro_MAE_mean": frame["candidate_macro_MAE_mean"],
            "macro_improvement_pct": frame["macro_improvement_pct"],
            "interpretation": frame["label"].map(primary_label_to_secondary),
            "movement_version": "v5d",
        }
    )
    return out


def primary_label_to_secondary(label: str) -> str:
    if label == "accuracy_and_robustness_improvement":
        return "accuracy_improvement"
    if label == "robustness_oriented_improvement":
        return "robustness_oriented"
    if label == "accuracy_oriented_improvement":
        return "micro_only"
    return "not_useful"


def should_proceed(comparison: pd.DataFrame) -> bool:
    target = comparison.loc[comparison["comparison_name"].eq("Raw + Movement + Contact vs Raw + Movement")]
    useful = target.loc[(target["micro_improvement_pct"] > 0) | (target["macro_improvement_pct"] > 0)]
    return len(useful) >= 2


def build_report(summary: pd.DataFrame, comparison: pd.DataFrame) -> list[str]:
    target = comparison.loc[comparison["comparison_name"].eq("Raw + Movement + Contact vs Raw + Movement")].copy()
    macro_only = bool((target["micro_improvement_pct"].le(0) & target["macro_improvement_pct"].gt(0)).any())
    proceed = should_proceed(comparison)
    lines = [
        "# Contact Representative Summary",
        "",
        "## Representative Settings",
        "",
        "- `w40 + movement v5d` primary",
        "- `w30 + movement v5c` secondary",
        "- `w20 + movement v5c` secondary",
        "",
        "## Summary",
        "",
        df_block(summary, "Representative four-condition summary"),
        "",
        "## Comparisons",
        "",
        df_block(comparison, "Representative contact comparisons"),
        "",
        "## Decision",
        "",
        (
            "- Proceed to a broader contact sweep: contact improves over movement-only in at least two representative settings by micro or macro MAE."
            if proceed
            else "- Do not proceed to a broader contact sweep yet: contact does not improve over movement-only in enough representative settings."
        ),
    ]
    if macro_only:
        lines.append("- Contact features improve subject-level robustness rather than window-weighted accuracy in at least one representative setting.")
    return lines


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


if __name__ == "__main__":
    main()
