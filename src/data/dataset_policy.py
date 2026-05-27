from __future__ import annotations

from pathlib import Path

import pandas as pd

MAIN_TIMESERIES_APPROVED = "main_timeseries_approved"
AUXILIARY_ONLY = "auxiliary_only"
EXCLUDED_FROM_MAIN = "excluded_from_main"
PENDING_MANUAL_CHECK = "pending_manual_check"
PRAGMATIC_SEQUENCE_ALLOWED = "pragmatic_sequence_allowed"

STRICT_MAIN_TIMESERIES = "strict_main_timeseries"
PRAGMATIC_SEQUENCE_LOSO = "pragmatic_sequence_loso"

EXCLUDED_FILES = {
    "user2_20251008_log.csv": "Malformed/non-minute timestamp rows remain; reconstruction is not defensible for main experiments.",
    "user3_20251009_log.csv": "Minute-bucket counts are too irregular for defensible 2-second reconstruction.",
    "user3_20251010_log.csv": "Minute-bucket counts are too irregular for defensible 2-second reconstruction.",
    "user3_20251011_log.csv": "Minute-bucket counts are too irregular for defensible 2-second reconstruction.",
    "user3_20251012_log.csv": "Minute-bucket counts are too irregular for defensible 2-second reconstruction.",
}


def dataset_usage_for_row(meta_row: pd.Series) -> str:
    user_id = str(meta_row.get("user_id", ""))
    source_name = _source_name(meta_row)

    if user_id == "user01":
        return MAIN_TIMESERIES_APPROVED
    if user_id == "mrs_park":
        return AUXILIARY_ONLY
    if source_name in EXCLUDED_FILES:
        return EXCLUDED_FROM_MAIN
    if user_id in {"user02", "user03"}:
        return PRAGMATIC_SEQUENCE_ALLOWED
    return PENDING_MANUAL_CHECK


def exclusion_reason_for_row(meta_row: pd.Series) -> str | None:
    usage = dataset_usage_for_row(meta_row)
    if usage == MAIN_TIMESERIES_APPROVED:
        return None
    user_id = str(meta_row.get("user_id", ""))
    source_name = _source_name(meta_row)
    reconstruction_quality = _normalize_value(meta_row.get("reconstruction_quality"))
    if source_name in EXCLUDED_FILES:
        return EXCLUDED_FILES[source_name]
    if user_id == "mrs_park":
        return "5-channel auxiliary/domain-shift subject; excluded from strict main time-series experiments."
    if user_id in {"user02", "user03"}:
        if usage == PRAGMATIC_SEQUENCE_ALLOWED:
            return (
                "Original second-level timestamps are unavailable. "
                f"Current reconstruction_quality={reconstruction_quality}, so this data is allowed only for pragmatic row-order sequence experiments."
            )
        return "User02/User03 require original second-level timestamp logs before main time-series approval."
    return "Dataset usage is pending policy review."


def add_dataset_policy_columns(meta_df: pd.DataFrame) -> pd.DataFrame:
    out = meta_df.copy()
    out["dataset_usage"] = out.apply(dataset_usage_for_row, axis=1)
    out["exclusion_reason"] = out.apply(exclusion_reason_for_row, axis=1)
    out["experiment_mode_eligible"] = out.apply(_experiment_mode_eligible_for_row, axis=1)
    return out


def strict_main_timeseries_mask(meta_df: pd.DataFrame) -> pd.Series:
    usage = meta_df.get("dataset_usage")
    if usage is None:
        raise KeyError("dataset_usage column is required for strict main-timeseries filtering.")
    return usage.astype(str).eq(MAIN_TIMESERIES_APPROVED)


def pragmatic_sequence_mask(meta_df: pd.DataFrame) -> pd.Series:
    usage = meta_df.get("dataset_usage")
    if usage is None:
        raise KeyError("dataset_usage column is required for pragmatic-sequence filtering.")
    usage = usage.astype(str)
    return usage.isin([MAIN_TIMESERIES_APPROVED, PRAGMATIC_SEQUENCE_ALLOWED])


def _experiment_mode_eligible_for_row(meta_row: pd.Series) -> str:
    usage = dataset_usage_for_row(meta_row)
    if usage == MAIN_TIMESERIES_APPROVED:
        return ",".join([STRICT_MAIN_TIMESERIES, PRAGMATIC_SEQUENCE_LOSO])
    if usage == PRAGMATIC_SEQUENCE_ALLOWED:
        return PRAGMATIC_SEQUENCE_LOSO
    return ""


def _source_name(meta_row: pd.Series) -> str:
    source_file = _normalize_value(meta_row.get("source_file"))
    if source_file:
        return Path(source_file).name
    log_id = _normalize_value(meta_row.get("log_id"))
    return f"{log_id}.csv" if log_id and not log_id.endswith(".csv") else log_id


def _normalize_value(value: object) -> str:
    if value is None or pd.isna(value):
        return ""
    return str(value).strip()
