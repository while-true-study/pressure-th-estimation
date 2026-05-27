from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.dataset_policy import dataset_usage_for_row, exclusion_reason_for_row
from src.data.loader import _iter_user_files, _read_csv_with_fallback
from src.data.timestamp_reconstruction import analyze_timestamp_reconstruction, normalize_timestamp_strings, parse_csv_timestamps_strict

SUBJECTS = ["user02", "user03"]
REPLACEMENT_FORMAT = "YYYY-MM-DD HH:MM:SS"


def main() -> None:
    export_timestamp_issue_evidence(PROJECT_ROOT)


def export_timestamp_issue_evidence(project_root: Path) -> tuple[Path, list[Path]]:
    docs_dir = project_root / "docs"
    evidence_dir = docs_dir / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    subject_frames: dict[str, pd.DataFrame] = {}
    per_file_details: dict[str, list[dict[str, object]]] = {}
    for subject in SUBJECTS:
        rows: list[dict[str, object]] = []
        details: list[dict[str, object]] = []
        for path in _iter_user_files(project_root / "data" / "raw" / subject):
            if path.suffix.lower() != ".csv":
                continue
            summary, detail = summarize_timestamp_issue_file(path)
            rows.append(summary)
            details.append(detail)
        subject_frames[subject] = pd.DataFrame(rows)
        per_file_details[subject] = details

    user02_csv = evidence_dir / "user02_timestamp_bucket_summary.csv"
    user03_csv = evidence_dir / "user03_timestamp_bucket_summary.csv"
    excluded_csv = evidence_dir / "excluded_files_summary.csv"
    subject_frames["user02"].to_csv(user02_csv, index=False)
    subject_frames["user03"].to_csv(user03_csv, index=False)
    excluded = pd.concat(subject_frames.values(), ignore_index=True)
    excluded = excluded.loc[excluded["dataset_usage"].astype(str).eq("excluded_from_main")].copy()
    excluded.to_csv(excluded_csv, index=False)

    report_path = docs_dir / "timestamp_issue_evidence.md"
    report_path.write_text(
        build_report(project_root, subject_frames, per_file_details, [user02_csv, user03_csv, excluded_csv]).rstrip() + "\n",
        encoding="utf-8",
    )
    print(report_path)
    return report_path, [user02_csv, user03_csv, excluded_csv]


def summarize_timestamp_issue_file(path: Path) -> tuple[dict[str, object], dict[str, object]]:
    frame = _read_csv_with_fallback(path)
    raw_ts = frame.iloc[:, 0].astype("string") if not frame.empty else pd.Series([], dtype="string")
    text = normalize_timestamp_strings(raw_ts)
    parsed = parse_csv_timestamps_strict(text)
    valid_text = text.loc[parsed.notna()]
    analysis = analyze_timestamp_reconstruction(text)
    row = pd.Series(
        {
            "user_id": path.parent.name,
            "source_file": str(path),
            "log_id": path.stem,
            "reconstruction_quality": analysis["reconstruction_quality"],
        }
    )
    dataset_usage = dataset_usage_for_row(row)
    exclusion_reason = exclusion_reason_for_row(row)
    rows_per_minute = analysis["rows_per_minute"]
    summary = {
        "subject": path.parent.name,
        "file_name": path.name,
        "timestamp_format_detected": detect_timestamp_format(valid_text),
        "total_rows": int(analysis["total_rows"]),
        "unique_minute_timestamps": int(analysis["unique_minute_timestamps"]),
        "rows_per_minute_min": float(rows_per_minute["min"]),
        "rows_per_minute_median": float(rows_per_minute["median"]),
        "rows_per_minute_mean": float(rows_per_minute["mean"]),
        "rows_per_minute_max": float(rows_per_minute["max"]),
        "rows_per_minute_std": float(rows_per_minute["std"]),
        "pct_exact_30": float(rows_per_minute["pct_exact_30"]),
        "pct_29_31": float(rows_per_minute["pct_exact_29_31"]),
        "duplicate_timestamp_ratio": float(valid_text.duplicated().mean()) if len(valid_text) else 0.0,
        "reconstruction_quality": str(analysis["reconstruction_quality"]),
        "dataset_usage": dataset_usage,
        "exclusion_reason": exclusion_reason or "",
    }
    detail = {
        "file_name": path.name,
        "summary": summary,
        "problematic_timestamp_examples": invalid_timestamp_examples(text, parsed),
        "problematic_bucket_examples": abnormal_bucket_examples(valid_text),
    }
    return summary, detail


def build_report(
    project_root: Path,
    subject_frames: dict[str, pd.DataFrame],
    per_file_details: dict[str, list[dict[str, object]]],
    evidence_paths: list[Path],
) -> str:
    lines = ["# Timestamp Issue Evidence", ""]
    lines.append("## Summary")
    lines.append("")
    lines.append("- User02/User03 are not approved for main time-series experiments because raw CSV timestamps do not include seconds.")
    lines.append("- Current minute-bucket row-order reconstruction does not provide defensible original timing for `w20`, `w30`, or `w40` windows.")
    lines.append(f"- Required replacement format: `{REPLACEMENT_FORMAT}`")
    lines.append("- Model training remains blocked until original second-level timestamp logs for User02/User03 are obtained.")
    lines.append("")
    lines.append("## Evidence Files")
    lines.append("")
    for path in evidence_paths:
        lines.append(f"- `{path.relative_to(project_root)}`")
    lines.append("")
    lines.append("## File-Level Evidence")
    lines.append("")
    for subject in SUBJECTS:
        lines.append(f"### {subject}")
        lines.append("")
        frame = subject_frames[subject]
        if frame.empty:
            lines.append("- No raw CSV files found.")
            lines.append("")
            continue
        for detail in per_file_details[subject]:
            summary = detail["summary"]
            lines.append(f"- `{summary['file_name']}`")
            lines.append(f"  timestamp_format_detected={summary['timestamp_format_detected']}, duplicate_timestamp_ratio={summary['duplicate_timestamp_ratio']:.3f}, reconstruction_quality={summary['reconstruction_quality']}, dataset_usage={summary['dataset_usage']}")
            lines.append(
                f"  rows_per_minute=min {summary['rows_per_minute_min']:.1f}, median {summary['rows_per_minute_median']:.1f}, "
                f"mean {summary['rows_per_minute_mean']:.3f}, max {summary['rows_per_minute_max']:.1f}, std {summary['rows_per_minute_std']:.3f}, "
                f"pct_exact_30={summary['pct_exact_30']:.3f}, pct_29_31={summary['pct_29_31']:.3f}"
            )
            if summary["exclusion_reason"]:
                lines.append(f"  exclusion_reason={summary['exclusion_reason']}")
            lines.append(f"  problematic_timestamp_examples={json.dumps(detail['problematic_timestamp_examples'], ensure_ascii=False)}")
            lines.append(f"  problematic_bucket_examples={json.dumps(detail['problematic_bucket_examples'], ensure_ascii=False)}")
        lines.append("")
    lines.append("## Decision")
    lines.append("")
    lines.append("- Current User02/User03 data cannot defensibly support `w20`, `w30`, `w40` time-series windows for strict main experiments.")
    lines.append("- Any remaining `pending_manual_check` files still require original second-level timestamp exports before approval.")
    lines.append("- Files already marked `excluded_from_main` should stay excluded even for exploratory model selection unless cleaner source logs are received.")
    lines.append("")
    lines.append("## Replacement Data Request")
    lines.append("")
    lines.append(f"- Please re-export User02/User03 logs with a timestamp column that includes seconds, for example `{REPLACEMENT_FORMAT}`.")
    lines.append("- Keep the current pressure/temperature/humidity/posture columns, but provide original sensor logging time rather than minute-only buckets.")
    return "\n".join(lines)


def invalid_timestamp_examples(text: pd.Series, parsed: pd.Series, limit: int = 5) -> list[str]:
    invalid = text.loc[parsed.isna()].astype(str)
    examples = [value for value in invalid.unique().tolist() if value][:limit]
    return examples


def abnormal_bucket_examples(valid_text: pd.Series, limit: int = 5) -> list[dict[str, object]]:
    if valid_text.empty:
        return []
    counts = valid_text.value_counts().sort_index()
    abnormal = counts[(counts < 20) | (counts > 35)]
    if abnormal.empty:
        abnormal = counts.sort_values().head(limit)
    return [
        {"minute_bucket": str(index), "row_count": int(value)}
        for index, value in abnormal.head(limit).items()
    ]


def detect_timestamp_format(values: pd.Series) -> str:
    if values.empty:
        return "unknown"
    sample = str(values.iloc[0])
    if len(sample) >= 19 and sample.count(":") >= 2:
        return "YYYY-MM-DD HH:MM:SS"
    if len(sample) >= 16 and sample.count(":") == 1:
        return "YYYY-MM-DD HH:MM"
    return "mixed/unknown"


if __name__ == "__main__":
    main()
