from __future__ import annotations

import re

import numpy as np
import pandas as pd

MINUTE_TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}$")
SECOND_TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}:\d{2}$")
RECONSTRUCTION_QUALITIES = (
    "safe_reconstruct_2s",
    "usable_with_caution",
    "exclude_from_main",
    "unknown_requires_manual_check",
)


def normalize_timestamp_strings(values: pd.Series) -> pd.Series:
    text = values.astype("string").fillna("").str.strip()
    text = text.str.replace("\u3000", " ", regex=False)
    text = text.str.replace(r"\s+", " ", regex=True)
    return text


def parse_csv_timestamps_strict(values: pd.Series) -> pd.Series:
    text = normalize_timestamp_strings(values)
    out = pd.Series(pd.NaT, index=text.index, dtype="datetime64[ns]")
    minute_mask = text.str.fullmatch(MINUTE_TIMESTAMP_RE)
    second_mask = text.str.fullmatch(SECOND_TIMESTAMP_RE)
    if minute_mask.any():
        out.loc[minute_mask] = pd.to_datetime(text.loc[minute_mask], format="%Y-%m-%d %H:%M", errors="coerce")
    if second_mask.any():
        out.loc[second_mask] = pd.to_datetime(text.loc[second_mask], format="%Y-%m-%d %H:%M:%S", errors="coerce")
    return out


def reconstruct_minute_bucket_timestamps(raw_values: pd.Series, timestamps: pd.Series | None = None) -> pd.Series:
    text = normalize_timestamp_strings(raw_values)
    parsed = parse_csv_timestamps_strict(text) if timestamps is None else pd.to_datetime(timestamps, errors="coerce")
    run_id = text.ne(text.shift()).fillna(True).cumsum()
    offsets = pd.to_timedelta(text.groupby(run_id).cumcount().fillna(0).astype(int) * 2, unit="s")
    return parsed + offsets.to_numpy()


def analyze_timestamp_reconstruction(raw_values: pd.Series) -> dict[str, object]:
    text = normalize_timestamp_strings(raw_values)
    parsed = parse_csv_timestamps_strict(text)
    valid_minute_mask = text.str.fullmatch(MINUTE_TIMESTAMP_RE)
    valid_text = text.loc[valid_minute_mask]
    valid_parsed = parsed.loc[valid_minute_mask]
    value_counts = valid_text.value_counts().sort_index()

    minute_transitions = int(valid_text.ne(valid_text.shift()).fillna(True).sum() - (0 if valid_text.empty else 1))
    unique_minutes = int(value_counts.size)
    monotonic = bool(valid_parsed.is_monotonic_increasing) if not valid_parsed.empty else False
    revisit_count = _count_revisited_minute_buckets(valid_text)
    stable_file_order = bool(monotonic and revisit_count == 0)
    unique_minute_series = valid_parsed.loc[valid_text.ne(valid_text.shift()).fillna(True)]
    minute_diffs = unique_minute_series.diff().dt.total_seconds().dropna() / 60.0
    abnormal_gaps = int(((minute_diffs <= 0) | (minute_diffs > 1)).sum()) if len(minute_diffs) else 0

    reconstructed = reconstruct_minute_bucket_timestamps(valid_text, valid_parsed) if not valid_text.empty else valid_parsed
    reconstruction_duplicate_count = int(pd.Series(reconstructed).duplicated().sum()) if len(reconstructed) else 0

    rows_per_minute = _rows_per_minute_stats(value_counts)
    plausible = _is_plausible_reconstruction(
        total_rows=len(text),
        valid_rows=len(valid_text),
        monotonic=monotonic,
        stable_file_order=stable_file_order,
        abnormal_gaps=abnormal_gaps,
        rows_per_minute=rows_per_minute,
        reconstruction_duplicate_count=reconstruction_duplicate_count,
    )
    quality = classify_reconstruction_quality(
        total_rows=len(text),
        valid_rows=len(valid_text),
        monotonic=monotonic,
        stable_file_order=stable_file_order,
        abnormal_gaps=abnormal_gaps,
        rows_per_minute=rows_per_minute,
        reconstruction_duplicate_count=reconstruction_duplicate_count,
    )
    return {
        "total_rows": int(len(text)),
        "valid_minute_rows": int(len(valid_text)),
        "invalid_or_nonminute_rows": int(len(text) - len(valid_text)),
        "unique_minute_timestamps": unique_minutes,
        "rows_per_minute": rows_per_minute,
        "row_order_monotonic": monotonic,
        "file_order_appears_stable": stable_file_order,
        "minute_bucket_revisit_count": revisit_count,
        "minute_transitions": minute_transitions,
        "abnormal_minute_gaps": abnormal_gaps,
        "reconstruction_duplicate_count": reconstruction_duplicate_count,
        "synthetic_2s_reconstruction_plausible": plausible,
        "reconstruction_quality": quality,
    }


def classify_reconstruction_quality(
    *,
    total_rows: int,
    valid_rows: int,
    monotonic: bool,
    stable_file_order: bool,
    abnormal_gaps: int,
    rows_per_minute: dict[str, float],
    reconstruction_duplicate_count: int,
) -> str:
    if total_rows <= 0 or valid_rows <= 0:
        return "unknown_requires_manual_check"
    valid_ratio = valid_rows / max(total_rows, 1)
    pct_29_31 = float(rows_per_minute["pct_exact_29_31"])
    pct_lt20 = float(rows_per_minute["pct_lt_20"])
    pct_gt35 = float(rows_per_minute["pct_gt_35"])
    median_rows = float(rows_per_minute["median"])

    if (
        not monotonic
        or not stable_file_order
        or valid_ratio < 0.95
        or reconstruction_duplicate_count > 0
        or pct_lt20 > 0.30
        or pct_gt35 > 0.10
        or median_rows < 20
        or median_rows > 35
    ):
        return "exclude_from_main"

    if pct_29_31 >= 0.80 and pct_lt20 <= 0.05 and pct_gt35 == 0.0 and abnormal_gaps <= 1:
        return "safe_reconstruct_2s"

    if pct_29_31 >= 0.40 and pct_lt20 <= 0.15 and pct_gt35 <= 0.05 and abnormal_gaps <= 3:
        return "usable_with_caution"

    return "unknown_requires_manual_check"


def infer_timestamp_metadata(raw_values: pd.Series) -> dict[str, str | None]:
    analysis = analyze_timestamp_reconstruction(raw_values)
    valid_rows = int(analysis["valid_minute_rows"])
    invalid_rows = int(analysis["invalid_or_nonminute_rows"])
    if valid_rows > 0 and (valid_rows + invalid_rows) > 0:
        return {
            "timestamp_source": "reconstructed_from_minute",
            "reconstruction_method": "minute_bucket_row_order_2s",
            "reconstruction_quality": str(analysis["reconstruction_quality"]),
        }
    return {
        "timestamp_source": "unknown",
        "reconstruction_method": "none",
        "reconstruction_quality": "unknown_requires_manual_check",
    }


def _rows_per_minute_stats(value_counts: pd.Series) -> dict[str, float]:
    if value_counts.empty:
        return {
            "min": 0.0,
            "median": 0.0,
            "mean": 0.0,
            "max": 0.0,
            "std": 0.0,
            "pct_exact_30": 0.0,
            "pct_exact_29_31": 0.0,
            "pct_lt_20": 0.0,
            "pct_gt_35": 0.0,
        }
    return {
        "min": float(value_counts.min()),
        "median": float(value_counts.median()),
        "mean": float(value_counts.mean()),
        "max": float(value_counts.max()),
        "std": float(value_counts.std(ddof=0)),
        "pct_exact_30": float(value_counts.eq(30).mean()),
        "pct_exact_29_31": float(value_counts.between(29, 31).mean()),
        "pct_lt_20": float(value_counts.lt(20).mean()),
        "pct_gt_35": float(value_counts.gt(35).mean()),
    }


def _count_revisited_minute_buckets(values: pd.Series) -> int:
    if values.empty:
        return 0
    run_values = values.loc[values.ne(values.shift()).fillna(True)]
    seen: set[str] = set()
    revisits = 0
    for value in run_values.astype(str):
        if value in seen:
            revisits += 1
        seen.add(value)
    return revisits


def _is_plausible_reconstruction(
    *,
    total_rows: int,
    valid_rows: int,
    monotonic: bool,
    stable_file_order: bool,
    abnormal_gaps: int,
    rows_per_minute: dict[str, float],
    reconstruction_duplicate_count: int,
) -> bool:
    quality = classify_reconstruction_quality(
        total_rows=total_rows,
        valid_rows=valid_rows,
        monotonic=monotonic,
        stable_file_order=stable_file_order,
        abnormal_gaps=abnormal_gaps,
        rows_per_minute=rows_per_minute,
        reconstruction_duplicate_count=reconstruction_duplicate_count,
    )
    return quality in {"safe_reconstruct_2s", "usable_with_caution"}
