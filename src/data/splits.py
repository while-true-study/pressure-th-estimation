from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class SubjectDefinition:
    subject_id: str
    user_id: str
    included_phases: list[str] | None


SUBJECTS = [
    SubjectDefinition(
        "user01_v1",
        "user01",
        [
            "phase_1_pre_emergency",
            "phase_2_pre_surgery",
            "phase_3_post_surgery_acute",
            "phase_4_post_surgery_recov",
        ],
    ),
    SubjectDefinition("user01_v2", "user01", ["phase_5_sensor_changed", "phase_6_recovered", "phase_7_heating"]),
    SubjectDefinition("mrs_park", "mrs_park", None),
]


def assign_subject(window_meta_row: pd.Series) -> str | None:
    """window meta row가 속한 LOSO subject_id를 반환한다."""
    user_id = window_meta_row.get("user_id")
    phase = window_meta_row.get("phase")
    for subject in SUBJECTS:
        if user_id != subject.user_id:
            continue
        if subject.included_phases is None or phase in subject.included_phases:
            return subject.subject_id
    return None


def add_subject_id(meta_df: pd.DataFrame) -> pd.DataFrame:
    """meta_df에 subject_id 컬럼을 추가한다."""
    out = meta_df.copy()
    out["subject_id"] = out.apply(assign_subject, axis=1)
    return out


def loso_folds(meta_df: pd.DataFrame) -> list[dict[str, object]]:
    """subject_id 기준 LOSO fold를 생성한다."""
    folds = []
    subjects = sorted(s for s in meta_df["subject_id"].dropna().unique())
    for subject in subjects:
        test_mask = meta_df["subject_id"].eq(subject)
        folds.append(
            {
                "test_subject": subject,
                "train_indices": meta_df.index[~test_mask].astype(int).tolist(),
                "test_indices": meta_df.index[test_mask].astype(int).tolist(),
            }
        )
    return folds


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


def save_splits(folds: list[dict[str, object]], output_path: str | Path) -> None:
    """LOSO split JSON을 저장한다."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(folds, indent=2), encoding="utf-8")
