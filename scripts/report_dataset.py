from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import FSR_COLUMNS, load_user_data
from src.data.preprocessing import HUMIDITY_RANGE, TEMP_RANGE, preprocess_pipeline
from src.data.splits import add_subject_columns

RAW_USERS = ["user01", "user02", "user03", "mrs_park"]
WINDOWS = [20, 30, 40]


def main() -> None:
    output_path = PROJECT_ROOT / "docs" / "dataset_qa_report.md"
    processed_root = PROJECT_ROOT / "data" / "processed"
    sections = ["# Dataset QA Report", ""]
    sections.extend(_format_csv_inspection())
    sections.extend(_format_subject_summaries())
    sections.extend(_format_split_summaries(processed_root))
    output_path.write_text("\n".join(sections).rstrip() + "\n", encoding="utf-8")
    print(output_path)


def _format_csv_inspection() -> list[str]:
    lines = [
        "## User02/User03 CSV Inspection",
        "",
        "- `user02`: comma-delimited CSV with BOM header `TS(YYYY-MM-DD HH:MM), FSR1(A0) ... FSR6(A5), Temp(℃), Hum(%), Event`.",
        "- `user03`: same column layout and delimiter as `user02`.",
        "- Encoding: most files are `utf-8-sig`; `user2_20251008_log.csv` requires `cp949` fallback.",
        "- Timestamp column stores minute-resolution strings such as `2025-10-05 0:50`.",
        "- Pressure columns are six channels (`FSR1(A0)` through `FSR6(A5)`).",
        "- Posture labels are Korean strings in `Event`; some rows include `EVENT:* posture` combinations.",
        "- NVS/system rows are mixed into at least `user03` and are skipped by invalid-timestamp filtering.",
        "",
    ]
    return lines


def _format_subject_summaries() -> list[str]:
    lines = ["## Subject Summaries", ""]
    for user_id in RAW_USERS:
        raw_dir = PROJECT_ROOT / "data" / "raw" / user_id
        if not raw_dir.exists():
            continue
        raw_files = sorted([p for p in raw_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".txt", ".csv"}])
        if not raw_files:
            continue
        raw = load_user_data(user_id)
        processed = preprocess_pipeline(raw, user_id=user_id)
        lines.extend(_subject_block(user_id, raw_files, raw, processed))
    return lines


def _subject_block(user_id: str, raw_files: list[Path], raw: pd.DataFrame, processed: pd.DataFrame) -> list[str]:
    lines = [f"### {user_id}", ""]
    lines.append(f"- Raw file count: {len(raw_files)}")
    lines.append(f"- Detected columns: {', '.join(raw.columns.astype(str))}")
    lines.append(f"- Raw rows: {len(raw)}")
    lines.append(f"- Rows after preprocessing: {len(processed)}")
    lines.append(f"- Session count: {processed['session_id'].nunique() if 'session_id' in processed.columns else 0}")
    window_counts = []
    for window_seconds in WINDOWS:
        meta_path = PROJECT_ROOT / "data" / "processed" / user_id / f"w{window_seconds}" / "meta.csv"
        count = len(pd.read_csv(meta_path, low_memory=False)) if meta_path.exists() else 0
        window_counts.append(f"w{window_seconds}={count}")
    lines.append(f"- Window counts: {', '.join(window_counts)}")
    lines.append(f"- Temperature stats: {_series_stats(processed.get('temp'))}")
    lines.append(f"- Humidity stats: {_series_stats(processed.get('humidity'))}")
    lines.append("- FSR stats:")
    for col in FSR_COLUMNS:
        if col in processed.columns:
            lines.append(f"  - {col}: {_series_stats(processed[col])}")
    label_distribution = raw["label_normalized"].astype(str).value_counts(dropna=False).to_dict() if "label_normalized" in raw.columns else {}
    lines.append(f"- Label distribution: {json.dumps(label_distribution, ensure_ascii=False)}")
    warnings = _collect_warnings(user_id, raw, processed)
    if warnings:
        lines.append(f"- Warnings: {json.dumps(warnings, ensure_ascii=False)}")
    else:
        lines.append("- Warnings: []")
    lines.append("")
    return lines


def _collect_warnings(user_id: str, raw: pd.DataFrame, processed: pd.DataFrame) -> list[str]:
    warnings: list[str] = []
    if user_id == "user01":
        warnings.append("user01 phase_5 onward includes known sensor replacement.")
    if "channel_count" in raw.columns and raw["channel_count"].min() < 6:
        warnings.append("Missing pressure channels detected.")
    if "temp" in raw.columns:
        temp = pd.to_numeric(raw["temp"], errors="coerce")
        if temp.lt(TEMP_RANGE[0]).any() or temp.gt(TEMP_RANGE[1]).any():
            warnings.append("Abnormal raw temperature values were clipped/interpolated.")
    if "humidity" in raw.columns:
        humidity = pd.to_numeric(raw["humidity"], errors="coerce")
        if humidity.lt(HUMIDITY_RANGE[0]).any() or humidity.gt(HUMIDITY_RANGE[1]).any():
            warnings.append("Abnormal raw humidity values were clipped/interpolated.")
    for col in FSR_COLUMNS:
        if col in processed.columns:
            series = pd.to_numeric(processed[col], errors="coerce")
            if series.notna().any() and float(series.std(ddof=0)) < 1.0:
                warnings.append(f"{col} is near-constant after preprocessing.")
    return warnings


def _format_split_summaries(processed_root: Path) -> list[str]:
    lines = ["## Split Summaries", ""]
    combined = _collect_processed_meta(processed_root)
    if combined.empty:
        lines.extend(["- No processed metadata found.", ""])
        return lines
    combined = add_subject_columns(combined)
    main_counts = combined.dropna(subset=["subject_id"])["subject_id"].value_counts().sort_index().to_dict()
    aux_counts = combined.dropna(subset=["aux_subject_id"])["aux_subject_id"].value_counts().sort_index().to_dict()
    approved_counts = combined.loc[combined["dataset_usage"].eq("main_timeseries_approved"), "subject_id"].value_counts().sort_index().to_dict()
    pragmatic_counts = (
        combined.loc[combined["dataset_usage"].isin(["main_timeseries_approved", "pragmatic_sequence_allowed"]), "subject_id"]
        .value_counts()
        .sort_index()
        .to_dict()
    )
    lines.append(f"- Strict main approved subjects: {json.dumps(approved_counts, ensure_ascii=False)}")
    lines.append(f"- Pragmatic sequence eligible subjects: {json.dumps(pragmatic_counts, ensure_ascii=False)}")
    lines.append(f"- Pending/unvalidated LOSO subjects: {json.dumps(main_counts, ensure_ascii=False)}")
    lines.append(f"- Auxiliary subjects: {json.dumps(aux_counts, ensure_ascii=False)}")
    split_path = processed_root / "loso_splits.json"
    if split_path.exists():
        payload = json.loads(split_path.read_text(encoding='utf-8'))
        strict_payload = payload.get("strict_main_timeseries", {})
        pragmatic_payload = payload.get("pragmatic_sequence_loso", {})
        pending_payload = payload.get("pending_loso_not_for_main_results", {})
        lines.append(f"- Strict main available: {strict_payload.get('available', False)}")
        if strict_payload.get("available"):
            lines.append(f"- Strict main test subjects: {json.dumps([fold['test_subject'] for fold in strict_payload.get('folds', [])], ensure_ascii=False)}")
        else:
            lines.append(f"- Strict main warning: {strict_payload.get('warning')}")
        lines.append(f"- Pragmatic sequence available: {pragmatic_payload.get('available', False)}")
        lines.append(f"- Pragmatic sequence warning: {pragmatic_payload.get('warning')}")
        lines.append(
            f"- Pragmatic sequence test subjects: {json.dumps([fold['test_subject'] for fold in pragmatic_payload.get('folds', [])], ensure_ascii=False)}"
        )
        lines.append(f"- Pending LOSO test subjects: {json.dumps([fold['test_subject'] for fold in pending_payload.get('folds', [])], ensure_ascii=False)}")
        if isinstance(payload, dict) and "auxiliary" in payload:
            lines.append(f"- Auxiliary split summary: {json.dumps(payload['auxiliary'], ensure_ascii=False)}")
    lines.append("")
    return lines


def _collect_processed_meta(processed_root: Path) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for user_id in RAW_USERS:
        for window_seconds in WINDOWS:
            meta_path = processed_root / user_id / f"w{window_seconds}" / "meta.csv"
            if not meta_path.exists():
                continue
            frame = pd.read_csv(meta_path, low_memory=False)
            frame["window_seconds"] = frame.get("window_seconds", window_seconds)
            frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def _series_stats(series: pd.Series | None) -> str:
    if series is None:
        return "n/a"
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return "n/a"
    stats = values.agg(["min", "mean", "max", "std"]).fillna(0)
    return json.dumps({key: round(float(value), 3) for key, value in stats.items()}, ensure_ascii=False)


if __name__ == "__main__":
    main()
