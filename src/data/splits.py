from __future__ import annotations

import json
import re
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.dataset_policy import (
    MAIN_TIMESERIES_APPROVED,
    PRAGMATIC_SEQUENCE_ALLOWED,
    add_dataset_policy_columns,
    pragmatic_sequence_mask,
    strict_main_timeseries_mask,
)

MAIN_LOSO_USERS = {"user01", "user02", "user03"}
USER01_V1_PHASES = [
    "phase_1_pre_emergency",
    "phase_2_pre_surgery",
    "phase_3_post_surgery_acute",
    "phase_4_post_surgery_recov",
]
USER01_V2_PHASES = [
    "phase_5_sensor_changed",
    "phase_6_recovered",
    "phase_7_heating",
]


@dataclass(frozen=True)
class SubjectDefinition:
    subject_id: str
    user_id: str
    included_phases: list[str] | None


AUXILIARY_SUBJECTS = [
    SubjectDefinition("user01_v1", "user01", USER01_V1_PHASES),
    SubjectDefinition("user01_v2", "user01", USER01_V2_PHASES),
    SubjectDefinition("mrs_park", "mrs_park", None),
]

BASELINE_REPLICATION_RATIOS = {"train": 0.69, "val": 0.152, "test": 0.158}
BASELINE_REPLICATION_WARNING = (
    "User02/User03 use row-order-based sequence windows due to missing second-level timestamps. "
    "Window duration is not guaranteed."
)
SENIOR_PAPER_COUNTS = {
    20: {"train": 69310, "val": 15299, "test": 15831},
    30: {"train": 43316, "val": 9560, "test": 9896},
    40: {"train": 34669, "val": 7651, "test": 7924},
}


def assign_subject(window_meta_row: pd.Series) -> str | None:
    """window meta row가 속한 main LOSO subject_id를 반환한다."""
    user_id = window_meta_row.get("user_id")
    if user_id in MAIN_LOSO_USERS:
        return str(user_id)
    return None


def assign_aux_subject(window_meta_row: pd.Series) -> str | None:
    """window meta row가 속한 auxiliary subject_id를 반환한다."""
    user_id = window_meta_row.get("user_id")
    phase = window_meta_row.get("phase")
    for subject in AUXILIARY_SUBJECTS:
        if user_id != subject.user_id:
            continue
        if subject.included_phases is None or phase in subject.included_phases:
            return subject.subject_id
    return None


def add_subject_columns(meta_df: pd.DataFrame) -> pd.DataFrame:
    """meta_df에 main/auxiliary subject 컬럼을 추가한다."""
    out = meta_df.copy()
    out["subject_id"] = out.apply(assign_subject, axis=1)
    out["aux_subject_id"] = out.apply(assign_aux_subject, axis=1)
    return add_dataset_policy_columns(out)


def add_subject_id(meta_df: pd.DataFrame) -> pd.DataFrame:
    """하위 호환용 alias."""
    return add_subject_columns(meta_df)


def loso_folds(meta_df: pd.DataFrame, subject_col: str = "subject_id") -> list[dict[str, object]]:
    """subject_id 기준 LOSO fold를 생성한다."""
    folds = []
    subjects = sorted(s for s in meta_df[subject_col].dropna().unique())
    for subject in subjects:
        test_mask = meta_df[subject_col].eq(subject)
        folds.append(
            {
                "test_subject": subject,
                "train_indices": meta_df.index[~test_mask].astype(int).tolist(),
                "test_indices": meta_df.index[test_mask].astype(int).tolist(),
            }
        )
    return folds


def strict_main_timeseries_folds(meta_df: pd.DataFrame, subject_col: str = "subject_id") -> dict[str, object]:
    approved = meta_df.loc[strict_main_timeseries_mask(meta_df)].copy()
    subjects = sorted(s for s in approved[subject_col].dropna().unique())
    if len(subjects) < 2:
        message = "Main LOSO is not available because fewer than 2 approved subjects exist."
        warnings.warn(message, stacklevel=2)
        return {
            "available": False,
            "warning": message,
            "approved_subjects": subjects,
            "required_dataset_usage": MAIN_TIMESERIES_APPROVED,
            "folds": [],
        }
    return {
        "available": True,
        "approved_subjects": subjects,
        "required_dataset_usage": MAIN_TIMESERIES_APPROVED,
        "folds": loso_folds(approved, subject_col=subject_col),
    }


def pragmatic_sequence_loso_folds(meta_df: pd.DataFrame, subject_col: str = "subject_id") -> dict[str, object]:
    eligible = meta_df.loc[pragmatic_sequence_mask(meta_df)].copy()
    subjects = sorted(s for s in eligible[subject_col].dropna().unique())
    warning = (
        "User02/User03 use row-order-based sequence windows due to missing second-level timestamps. "
        "Window duration is not guaranteed."
    )
    return {
        "available": len(subjects) >= 2,
        "warning": warning,
        "required_dataset_usage": [MAIN_TIMESERIES_APPROVED, PRAGMATIC_SEQUENCE_ALLOWED],
        "subjects": subjects,
        "excluded_dataset_usage": ["excluded_from_main", "auxiliary_only", "pending_manual_check"],
        "folds": loso_folds(eligible, subject_col=subject_col) if len(subjects) >= 2 else [],
    }


def pending_loso_not_for_main_results(meta_df: pd.DataFrame, subject_col: str = "subject_id") -> dict[str, object]:
    subjects = sorted(s for s in meta_df[subject_col].dropna().unique())
    return {
        "available": len(subjects) >= 2,
        "warning": "Experimental split only. Do not use for main time-series results.",
        "subjects": subjects,
        "folds": loso_folds(meta_df, subject_col=subject_col) if len(subjects) >= 2 else [],
    }


def baseline_replication_split(meta_df: pd.DataFrame, subject_col: str = "subject_id", seed: int = 42) -> dict[str, object]:
    eligible = meta_df.loc[pragmatic_sequence_mask(meta_df)].copy()
    eligible = eligible.loc[eligible[subject_col].notna()].copy()
    if eligible.empty:
        return {
            "available": False,
            "is_loso": False,
            "warning": BASELINE_REPLICATION_WARNING,
            "subjects": [],
            "excluded_files": [],
            "ratios": BASELINE_REPLICATION_RATIOS,
            "splits_by_window": {},
        }

    eligible["baseline_group_id"] = eligible.apply(_baseline_group_id_for_row, axis=1)
    group_assignments = _assign_groups_to_splits(eligible, seed=seed)
    split_names = pd.Series(group_assignments)
    eligible["baseline_split"] = eligible["baseline_group_id"].map(split_names)
    windows = sorted(int(value) for value in eligible["window_seconds"].dropna().unique())
    splits_by_window: dict[str, object] = {}
    for window_seconds in windows:
        subset = eligible.loc[eligible["window_seconds"].astype(int).eq(window_seconds)].copy()
        splits_by_window[f"w{window_seconds}"] = _window_split_payload(subset)

    return {
        "available": True,
        "is_loso": False,
        "warning": BASELINE_REPLICATION_WARNING,
        "subjects": sorted(str(subject) for subject in eligible[subject_col].dropna().unique()),
        "excluded_files": sorted(_excluded_source_files(meta_df)),
        "ratios": BASELINE_REPLICATION_RATIOS,
        "group_column": "baseline_group_id",
        "split_column": "baseline_split",
        "splits_by_window": splits_by_window,
    }


def auxiliary_split_summary(meta_df: pd.DataFrame) -> dict[str, object]:
    """auxiliary subject 분포 요약을 반환한다."""
    out: dict[str, object] = {}
    aux = meta_df.dropna(subset=["aux_subject_id"]).copy()
    if aux.empty:
        return out
    out["subject_counts"] = aux["aux_subject_id"].value_counts().sort_index().to_dict()
    if "phase" in aux.columns:
        out["phase_counts"] = (
            aux.groupby(["aux_subject_id", "phase"]).size().rename("windows").reset_index().to_dict(orient="records")
        )
    return out


def train_val_split_within_train(
    train_indices: list[int],
    meta_df: pd.DataFrame,
    val_ratio: float = 0.2,
    group_col: str = "session_id",
    seed: int = 42,
) -> tuple[list[int], list[int]]:
    """train index 내부에서 session group 단위 train/val split을 만든다."""
    rng = np.random.default_rng(seed)
    subset = meta_df.loc[train_indices]
    groups = np.asarray(sorted(subset[group_col].dropna().unique()))
    rng.shuffle(groups)
    n_val = max(1, int(round(len(groups) * val_ratio))) if len(groups) else 0
    val_groups = set(groups[:n_val])
    val_mask = subset[group_col].isin(val_groups)
    return subset.index[~val_mask].astype(int).tolist(), subset.index[val_mask].astype(int).tolist()


def save_splits(folds: object, output_path: str | Path) -> None:
    """LOSO split JSON을 저장한다."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(folds, indent=2), encoding="utf-8")


def _assign_groups_to_splits(meta_df: pd.DataFrame, seed: int) -> dict[str, str]:
    rng = np.random.default_rng(seed)
    assignments: dict[str, str] = {}
    split_order = list(BASELINE_REPLICATION_RATIOS)
    for _, subject_df in meta_df.groupby("subject_id", sort=True):
        group_counts = subject_df.groupby("baseline_group_id").size().rename("count").reset_index()
        group_counts["rand"] = rng.random(len(group_counts))
        group_counts = group_counts.sort_values(["count", "rand"], ascending=[False, True]).reset_index(drop=True)
        total = int(group_counts["count"].sum())
        targets = {name: ratio * total for name, ratio in BASELINE_REPLICATION_RATIOS.items()}
        assigned_counts = {name: 0 for name in BASELINE_REPLICATION_RATIOS}
        for row in group_counts.itertuples(index=False):
            deficits = {name: targets[name] - assigned_counts[name] for name in split_order}
            chosen = max(split_order, key=lambda name: (deficits[name], -assigned_counts[name]))
            assignments[str(row.baseline_group_id)] = chosen
            assigned_counts[chosen] += int(row.count)
    return assignments


def _window_split_payload(meta_df: pd.DataFrame) -> dict[str, object]:
    payload: dict[str, object] = {"counts": {}, "subject_counts": {}, "groups": {}}
    for split_name in BASELINE_REPLICATION_RATIOS:
        split_mask = meta_df["baseline_split"].eq(split_name)
        subset = meta_df.loc[split_mask]
        payload[f"{split_name}_indices"] = subset.index.astype(int).tolist()
        payload["counts"][split_name] = int(len(subset))
        payload["groups"][split_name] = int(subset["baseline_group_id"].nunique())
        payload["subject_counts"][split_name] = (
            subset["subject_id"].value_counts().sort_index().astype(int).to_dict()
            if "subject_id" in subset.columns
            else {}
        )
    senior = SENIOR_PAPER_COUNTS.get(int(meta_df["window_seconds"].iloc[0])) if not meta_df.empty else None
    if senior is not None:
        payload["senior_paper_counts"] = senior
        payload["ratio_difference"] = {
            split_name: _safe_ratio_difference(payload["counts"][split_name], senior[split_name]) for split_name in senior
        }
    return payload


def _safe_ratio_difference(current: int, baseline: int) -> float | None:
    if baseline == 0:
        return None
    return float((current - baseline) / baseline)


def _baseline_group_id_for_row(meta_row: pd.Series) -> str:
    source_name = _normalize_group_name(_source_name_from_row(meta_row))
    if source_name:
        return f"{meta_row.get('user_id', 'unknown')}::{source_name}"
    session_id = str(meta_row.get("session_id", "")).strip()
    if session_id:
        return f"{meta_row.get('user_id', 'unknown')}::{session_id}"
    return f"{meta_row.get('user_id', 'unknown')}::{meta_row.name}"


def _source_name_from_row(meta_row: pd.Series) -> str:
    source_file = str(meta_row.get("source_file", "")).strip()
    if source_file:
        return Path(source_file).name
    log_id = str(meta_row.get("log_id", "")).strip()
    return log_id


def _normalize_group_name(name: str) -> str:
    stem = Path(name).stem if name else ""
    return re.sub(r"_(raw|aug1|aug2)$", "", stem, flags=re.IGNORECASE)


def _excluded_source_files(meta_df: pd.DataFrame) -> set[str]:
    excluded = meta_df.loc[meta_df.get("dataset_usage", pd.Series(index=meta_df.index)).astype(str).eq("excluded_from_main")]
    return {Path(str(path)).name for path in excluded.get("source_file", pd.Series(dtype="object")).dropna().astype(str)}
