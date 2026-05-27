from __future__ import annotations

import json
import sys
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import (
    FSR_COLUMNS,
    _iter_user_files,
    _parse_csv_timestamps,
    _parse_line,
    _read_csv_with_fallback,
    _read_text_with_fallback,
    load_csv_file,
    load_log_file,
)
from src.data.preprocessing import HUMIDITY_RANGE, TEMP_RANGE, clip_outliers

MAIN_SUBJECTS = ["user01", "user02", "user03"]
AUX_SUBJECTS = ["mrs_park"]
WINDOWS = [20, 30, 40]


def main() -> None:
    report_path = PROJECT_ROOT / "docs" / "dataset_integrity_report.md"
    sections = ["# Dataset Integrity Report", ""]
    blocking: list[str] = []
    non_blocking: list[str] = []

    sections.extend(_timestamp_section(blocking, non_blocking))
    sections.extend(_th_section(blocking, non_blocking))
    sections.extend(_pressure_section(blocking, non_blocking))
    sections.extend(_window_section(blocking, non_blocking))
    sections.extend(_split_section(blocking, non_blocking))
    sections.extend(_warning_section(blocking, non_blocking))

    report_path.write_text("\n".join(sections).rstrip() + "\n", encoding="utf-8")
    print(report_path)


def _timestamp_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## A. Timestamp Integrity", ""]
    for user_id in [*MAIN_SUBJECTS, *AUX_SUBJECTS]:
        lines.append(f"### {user_id}")
        lines.append("")
        user_path = PROJECT_ROOT / "data" / "raw" / user_id
        for file_path in _iter_user_files(user_path):
            info = inspect_raw_timestamp_file(file_path, user_id)
            lines.append(f"- `{file_path.relative_to(PROJECT_ROOT)}`: {json.dumps(info, ensure_ascii=False)}")
            if info["timestamp_precision"] == "minute-level":
                blocking.append(
                    f"{user_id} `{file_path.name}` has minute-level timestamps; synthetic 2-second expansion may distort the original time series."
                )
            if info["duplicate_ratio"] > 0.1:
                blocking.append(
                    f"{user_id} `{file_path.name}` has duplicate timestamp ratio {info['duplicate_ratio']:.3f} before duplicate handling."
                )
        lines.append("")
    return lines


def inspect_raw_timestamp_file(path: Path, user_id: str) -> dict[str, object]:
    if path.suffix.lower() == ".csv":
        raw_df = _read_csv_with_fallback(path)
        ts_raw = raw_df.iloc[:, 0].astype("string").str.strip()
        parsed = _parse_csv_timestamps(ts_raw)
        handled = load_csv_file(path, user_id=user_id, period="normal")
    else:
        text = _read_text_with_fallback(path, ("utf-8", "utf-8-sig", "cp949"))
        rows = [_parse_line(line) for line in text.splitlines()]
        rows = [row for row in rows if row]
        ts_raw = pd.Series([row[0] for row in rows], dtype="string").str.strip()
        parsed = _parse_txt_timestamp_candidates(ts_raw, path)
        handled = load_log_file(path, user_id=user_id, period=_infer_period_for_report(path, user_id))

    valid_raw = ts_raw[parsed.notna()]
    handled_ts = pd.to_datetime(handled["timestamp"], errors="coerce") if not handled.empty else pd.Series([], dtype="datetime64[ns]")
    diffs = handled_ts.sort_values().diff().dt.total_seconds().dropna() if len(handled_ts) else pd.Series([], dtype=float)
    close_to_2s = float((diffs.sub(2.0).abs() <= 0.25).mean()) if len(diffs) else 0.0

    return {
        "detected_timestamp_format": detect_timestamp_format(valid_raw),
        "timestamp_precision": classify_timestamp_precision(valid_raw),
        "duplicate_count_before": int(valid_raw.duplicated().sum()),
        "duplicate_ratio": float(valid_raw.duplicated().mean()) if len(valid_raw) else 0.0,
        "rows_before_duplicate_handling": int(len(valid_raw)),
        "rows_after_duplicate_handling": int(len(handled)),
        "duplicate_count_after": int(pd.Series(handled_ts).duplicated().sum()) if len(handled_ts) else 0,
        "median_sampling_interval_sec": float(diffs.median()) if len(diffs) else None,
        "min_sampling_interval_sec": float(diffs.min()) if len(diffs) else None,
        "max_sampling_interval_sec": float(diffs.max()) if len(diffs) else None,
        "pct_intervals_close_to_2s": close_to_2s,
        "large_time_gaps_over_60s": int((diffs > 60).sum()) if len(diffs) else 0,
    }


def detect_timestamp_format(values: pd.Series) -> str:
    if values.empty:
        return "unknown"
    sample = values.iloc[0]
    if isinstance(sample, str) and len(sample) >= 19 and sample.count(":") >= 2:
        return "YYYY-MM-DD HH:MM:SS"
    if isinstance(sample, str) and len(sample) >= 16 and sample.count(":") == 1:
        return "YYYY-MM-DD HH:MM"
    return "mixed/unknown"


def classify_timestamp_precision(values: pd.Series) -> str:
    if values.empty:
        return "unknown"
    minute = values.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}").all()
    second = values.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}:\d{2}").all()
    if minute:
        return "minute-level"
    if second:
        return "seconds-level"
    return "mixed/unknown"


def _parse_txt_timestamp_candidates(values: pd.Series, path: Path) -> pd.Series:
    clean = values.astype("string").str.strip()
    year = 2026 if "2026" in str(path) else 2025
    full_year_mask = clean.str.slice(0, 4).str.isnumeric()
    parsed = pd.Series(pd.NaT, index=clean.index, dtype="datetime64[ns]")
    if full_year_mask.any():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed.loc[full_year_mask] = pd.to_datetime(clean.loc[full_year_mask], errors="coerce")
    if (~full_year_mask).any():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed.loc[~full_year_mask] = pd.to_datetime(f"{year}-" + clean.loc[~full_year_mask], errors="coerce")
    return parsed


def _infer_period_for_report(path: Path, user_id: str) -> str:
    text = str(path)
    if user_id == "user01":
        if "수술전" in text:
            return "pre_surgery"
        if "수술후" in text:
            return "post_surgery"
        if "2026" in text:
            return "2026"
    return "normal"


def _th_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## B. Temperature/Humidity Integrity", ""]
    for user_id in [*MAIN_SUBJECTS, *AUX_SUBJECTS]:
        raw = _load_user_raw(user_id)
        cleaned = clip_outliers(raw)
        invalid_temp = int(pd.to_numeric(raw["temp"], errors="coerce").pipe(lambda s: s.lt(TEMP_RANGE[0]) | s.gt(TEMP_RANGE[1]) | s.isna()).sum())
        invalid_hum = int(pd.to_numeric(raw["humidity"], errors="coerce").pipe(lambda s: s.lt(HUMIDITY_RANGE[0]) | s.gt(HUMIDITY_RANGE[1]) | s.isna()).sum())
        interpolated_temp = int(
            (
                (
                    pd.to_numeric(raw["temp"], errors="coerce").isna()
                    | pd.to_numeric(raw["temp"], errors="coerce").lt(TEMP_RANGE[0])
                    | pd.to_numeric(raw["temp"], errors="coerce").gt(TEMP_RANGE[1])
                )
                & cleaned["temp"].notna()
            ).sum()
        )
        interpolated_hum = int(
            (
                (
                    pd.to_numeric(raw["humidity"], errors="coerce").isna()
                    | pd.to_numeric(raw["humidity"], errors="coerce").lt(HUMIDITY_RANGE[0])
                    | pd.to_numeric(raw["humidity"], errors="coerce").gt(HUMIDITY_RANGE[1])
                )
                & cleaned["humidity"].notna()
            ).sum()
        )
        dropped_windows = _sum_window_exclusions(user_id, "excluded_th_out_of_range")
        temp_stats = _series_stats(cleaned["temp"])
        hum_stats = _series_stats(cleaned["humidity"])
        lines.append(f"### {user_id}")
        lines.append("")
        lines.append(f"- Temperature stats: {json.dumps(temp_stats, ensure_ascii=False)}")
        lines.append(f"- Humidity stats: {json.dumps(hum_stats, ensure_ascii=False)}")
        lines.append(f"- Invalid T before cleaning: {invalid_temp}")
        lines.append(f"- Invalid H before cleaning: {invalid_hum}")
        lines.append(f"- Interpolated T values: {interpolated_temp}")
        lines.append(f"- Interpolated H values: {interpolated_hum}")
        lines.append(f"- Windows dropped due to invalid T/H: {dropped_windows}")
        lines.append("")
        if temp_stats["std"] < 0.5:
            blocking.append(f"{user_id} temperature variation is nearly constant (std={temp_stats['std']:.3f}).")
        if hum_stats["std"] < 1.0:
            blocking.append(f"{user_id} humidity variation is nearly constant (std={hum_stats['std']:.3f}).")
    return lines


def _pressure_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## C. Pressure-Channel Integrity", ""]
    subject_means: dict[str, dict[str, float]] = {}
    for user_id in [*MAIN_SUBJECTS, *AUX_SUBJECTS]:
        raw = _load_user_raw(user_id)
        lines.append(f"### {user_id}")
        lines.append("")
        subject_means[user_id] = {}
        for col in FSR_COLUMNS:
            if col not in raw.columns or raw[col].isna().all():
                lines.append(f"- {col}: missing")
                non_blocking.append(f"{user_id} {col} is missing.")
                continue
            stats = _series_stats(raw[col])
            subject_means[user_id][col] = stats["mean"]
            zero_ratio = float((pd.to_numeric(raw[col], errors="coerce").fillna(0).eq(0)).mean())
            lines.append(f"- {col}: {json.dumps(stats, ensure_ascii=False)}, zero_ratio={zero_ratio:.3f}")
            if stats["std"] < 1.0:
                blocking.append(f"{user_id} {col} is near-constant (std={stats['std']:.3f}).")
            if zero_ratio > 0.98:
                blocking.append(f"{user_id} {col} is zero-dominant (ratio={zero_ratio:.3f}).")
        lines.append("")
    lines.append("### Subject-Level Pressure Scale Comparison")
    lines.append("")
    lines.append(f"- Mean FSR scale by subject: {json.dumps(subject_means, ensure_ascii=False)}")
    lines.append("")
    return lines


def _window_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## D. Window Integrity", ""]
    for user_id in MAIN_SUBJECTS:
        counts: list[int] = []
        lines.append(f"### {user_id}")
        lines.append("")
        for window_seconds in WINDOWS:
            meta = _load_meta(user_id, window_seconds)
            counts.append(len(meta))
            label_distribution = meta["label_mode"].astype(str).value_counts(dropna=False).to_dict() if "label_mode" in meta.columns else {}
            th_summary = {
                "temp_mean": round(float(meta["temperature"].mean()), 3) if "temperature" in meta.columns else None,
                "humidity_mean": round(float(meta["humidity"].mean()), 3) if "humidity" in meta.columns else None,
            }
            # existing meta currently stores environmental means in arrays, not columns; keep placeholder if absent
            lines.append(
                f"- w{window_seconds}: rows={len(meta)}, empty_ratio={_summary_series(meta.get('empty_ratio'))}, "
                f"label_consistency={_summary_series(meta.get('label_consistency'))}, labels={json.dumps(label_distribution, ensure_ascii=False)}, "
                f"th_summary={json.dumps(th_summary, ensure_ascii=False)}"
            )
        if not (counts[0] > counts[1] > counts[2]):
            blocking.append(f"{user_id} window counts do not satisfy w20 > w30 > w40.")
        lines.append("")
    return lines


def _split_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## E. Split Integrity", ""]
    split_path = PROJECT_ROOT / "data" / "processed" / "loso_splits.json"
    payload = json.loads(split_path.read_text(encoding="utf-8"))
    strict_payload = payload.get("strict_main_timeseries", {})
    pending_payload = payload.get("pending_loso_not_for_main_results", {})
    if strict_payload.get("available"):
        strict_folds = strict_payload.get("folds", [])
        strict_subjects = [fold["test_subject"] for fold in strict_folds]
        lines.append(f"- Strict main approved subjects: {json.dumps(strict_subjects, ensure_ascii=False)}")
        for fold in strict_folds:
            lines.append(
                f"- Strict fold `{fold['test_subject']}`: train_windows={len(fold['train_indices'])}, test_windows={len(fold['test_indices'])}"
            )
    else:
        lines.append(f"- Strict main timeseries: unavailable ({strict_payload.get('warning', 'n/a')})")
    pending_folds = pending_payload.get("folds", [])
    pending_subjects = [fold["test_subject"] for fold in pending_folds]
    lines.append(f"- Pending/unvalidated LOSO subjects: {json.dumps(pending_subjects, ensure_ascii=False)}")
    for fold in pending_folds:
        lines.append(
            f"- Pending fold `{fold['test_subject']}`: train_windows={len(fold['train_indices'])}, test_windows={len(fold['test_indices'])}"
        )
    lines.append(f"- Auxiliary summary: {json.dumps(payload.get('auxiliary', {}), ensure_ascii=False)}")
    lines.append("")

    if strict_payload.get("available"):
        blocking.append("Strict main timeseries should not be available until at least two approved subjects exist.")
    if set(pending_subjects) != {"user01", "user02", "user03"}:
        blocking.append(f"Pending LOSO subjects are incorrect: {pending_subjects}")

    # processed meta schema must also agree
    for user_id in MAIN_SUBJECTS:
        meta = _load_meta(user_id, 20)
        if user_id == "user01" and "aux_subject_id" not in meta.columns:
            blocking.append("user01 processed metadata is stale: aux_subject_id column missing.")
        if meta["subject_id"].astype(str).str.contains("user01_v1|user01_v2|mrs_park", na=False).any():
            blocking.append(f"{user_id} processed metadata still uses auxiliary IDs in main subject_id.")
    return lines


def _warning_section(blocking: list[str], non_blocking: list[str]) -> list[str]:
    lines = ["## F. Final Warning Section", ""]
    blocking_unique = list(dict.fromkeys(blocking))
    non_blocking.extend(
        [
            "user01 sensor replacement across phase_5+ is expected and remains auxiliary-only for hardware-shift analysis.",
            "mrs_park remains a 5-channel auxiliary/domain-shift subject and is excluded from main 6-channel LOSO.",
        ]
    )
    non_blocking_unique = list(dict.fromkeys(non_blocking))
    lines.append("### Blocking Issues")
    lines.append("")
    if blocking_unique:
        for item in blocking_unique:
            lines.append(f"- {item}")
    else:
        lines.append("- None.")
    lines.append("")
    lines.append("### Non-Blocking Issues")
    lines.append("")
    for item in non_blocking_unique:
        lines.append(f"- {item}")
    lines.append("")
    return lines


def _load_user_raw(user_id: str) -> pd.DataFrame:
    from src.data.loader import load_user_data

    return load_user_data(user_id)


def _load_meta(user_id: str, window_seconds: int) -> pd.DataFrame:
    return pd.read_csv(PROJECT_ROOT / "data" / "processed" / user_id / f"w{window_seconds}" / "meta.csv", low_memory=False)


def _sum_window_exclusions(user_id: str, col: str) -> int:
    total = 0
    for window_seconds in WINDOWS:
        meta = _load_meta(user_id, window_seconds)
        if col in meta.columns and not meta.empty:
            total += int(pd.to_numeric(meta[col], errors="coerce").fillna(0).iloc[0])
    return total


def _series_stats(series: pd.Series) -> dict[str, float]:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return {"min": float("nan"), "mean": float("nan"), "max": float("nan"), "std": float("nan"), "range": float("nan")}
    return {
        "min": round(float(values.min()), 3),
        "mean": round(float(values.mean()), 3),
        "max": round(float(values.max()), 3),
        "std": round(float(values.std(ddof=0)), 3),
        "range": round(float(values.max() - values.min()), 3),
    }


def _summary_series(series: pd.Series | None) -> dict[str, float] | str:
    if series is None or len(series) == 0:
        return "n/a"
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return "n/a"
    return {
        "min": round(float(values.min()), 3),
        "median": round(float(values.median()), 3),
        "mean": round(float(values.mean()), 3),
        "max": round(float(values.max()), 3),
    }


if __name__ == "__main__":
    main()
