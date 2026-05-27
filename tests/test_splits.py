import pandas as pd
import pytest

from src.data.splits import (
    add_subject_columns,
    add_subject_id,
    assign_aux_subject,
    assign_subject,
    baseline_replication_split,
    loso_folds,
    pending_loso_not_for_main_results,
    pragmatic_sequence_loso_folds,
    strict_main_timeseries_folds,
    train_val_split_within_train,
)


def test_assign_subject() -> None:
    assert assign_subject(pd.Series({"user_id": "user01", "phase": "phase_4_post_surgery_recov"})) == "user01"
    assert assign_subject(pd.Series({"user_id": "user02", "phase": None})) == "user02"
    assert assign_subject(pd.Series({"user_id": "user03", "phase": None})) == "user03"
    assert assign_subject(pd.Series({"user_id": "mrs_park", "phase": None})) is None
    assert assign_subject(pd.Series({"user_id": "unknown", "phase": None})) is None


def test_loso_folds_no_subject_leakage() -> None:
    meta = add_subject_id(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03", "mrs_park"],
                "phase": ["phase_4_post_surgery_recov", None, None, None],
                "session_id": ["a", "b", "c", "d"],
            }
        )
    )
    folds = loso_folds(meta)
    assert len(folds) == 3
    for fold in folds:
        train_subjects = set(meta.loc[fold["train_indices"], "subject_id"])
        test_subjects = set(meta.loc[fold["test_indices"], "subject_id"])
        assert fold["test_subject"] in test_subjects
        assert fold["test_subject"] not in train_subjects


def test_auxiliary_subject_assignment() -> None:
    assert assign_aux_subject(pd.Series({"user_id": "user01", "phase": "phase_4_post_surgery_recov"})) == "user01_v1"
    assert assign_aux_subject(pd.Series({"user_id": "user01", "phase": "phase_5_sensor_changed"})) == "user01_v2"
    assert assign_aux_subject(pd.Series({"user_id": "mrs_park", "phase": None})) == "mrs_park"
    assert assign_aux_subject(pd.Series({"user_id": "user02", "phase": None})) is None


def test_add_subject_columns_keeps_mrs_park_out_of_main_loso() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03", "mrs_park"],
                "phase": ["phase_5_sensor_changed", None, None, None],
            }
        )
    )
    assert meta.loc[0, "subject_id"] == "user01"
    assert meta.loc[0, "aux_subject_id"] == "user01_v2"
    assert pd.isna(meta.loc[3, "subject_id"])
    assert meta.loc[3, "aux_subject_id"] == "mrs_park"
    assert meta.loc[3, "dataset_usage"] == "auxiliary_only"


def test_strict_main_timeseries_unavailable_with_only_user01_approved() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03"],
                "phase": ["phase_4_post_surgery_recov", None, None],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user02/user2_20251004_log.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                ],
                "reconstruction_quality": [pd.NA, "unknown_requires_manual_check", "unknown_requires_manual_check"],
            }
        )
    )
    with pytest.warns(UserWarning, match="Main LOSO is not available because fewer than 2 approved subjects exist."):
        payload = strict_main_timeseries_folds(meta)
    assert payload["available"] is False
    assert payload["approved_subjects"] == ["user01"]


def test_pending_loso_keeps_experimental_subjects_out_of_main_name() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03"],
                "phase": ["phase_4_post_surgery_recov", None, None],
                "session_id": ["a", "b", "c"],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user02/user2_20251004_log.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                ],
                "reconstruction_quality": [pd.NA, "unknown_requires_manual_check", "unknown_requires_manual_check"],
            }
        )
    )
    payload = pending_loso_not_for_main_results(meta)
    assert payload["available"] is True
    assert {fold["test_subject"] for fold in payload["folds"]} == {"user01", "user02", "user03"}


def test_pragmatic_sequence_loso_contains_user01_user02_user03() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03"],
                "phase": ["phase_4_post_surgery_recov", None, None],
                "session_id": ["a", "b", "c"],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user02/user2_20251004_log.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                ],
                "reconstruction_quality": [pd.NA, "unknown_requires_manual_check", "unknown_requires_manual_check"],
            }
        )
    )
    payload = pragmatic_sequence_loso_folds(meta)
    assert payload["available"] is True
    assert payload["subjects"] == ["user01", "user02", "user03"]
    assert {fold["test_subject"] for fold in payload["folds"]} == {"user01", "user02", "user03"}


def test_pragmatic_sequence_loso_excludes_explicitly_excluded_files_and_mrs_park() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03", "user03", "mrs_park"],
                "phase": ["phase_4_post_surgery_recov", None, None, None, None],
                "session_id": ["a", "b", "c", "d", "e"],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user02/user2_20251008_log.csv",
                    "data/raw/user03/user3_20251009_log.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                    "data/raw/mrs_park/1003_log.txt",
                ],
                "reconstruction_quality": [
                    pd.NA,
                    "exclude_from_main",
                    "exclude_from_main",
                    "unknown_requires_manual_check",
                    pd.NA,
                ],
            }
        )
    )
    payload = pragmatic_sequence_loso_folds(meta)
    assert payload["subjects"] == ["user01", "user03"]
    assert {fold["test_subject"] for fold in payload["folds"]} == {"user01", "user03"}


def test_pragmatic_sequence_warning_mentions_timestamp_limitation() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02"],
                "phase": ["phase_4_post_surgery_recov", None],
                "session_id": ["a", "b"],
                "source_file": ["data/raw/user01/a.txt", "data/raw/user02/user2_20251004_log.csv"],
                "reconstruction_quality": [pd.NA, "unknown_requires_manual_check"],
            }
        )
    )
    payload = pragmatic_sequence_loso_folds(meta)
    assert "row-order-based sequence windows" in payload["warning"]
    assert "Window duration is not guaranteed" in payload["warning"]


def test_baseline_replication_split_exists_and_is_not_loso() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user01", "user02", "user02", "user03", "user03"],
                "phase": ["phase_4_post_surgery_recov", "phase_4_post_surgery_recov", None, None, None, None],
                "session_id": ["u1a", "u1b", "u2a", "u2b", "u3a", "u3b"],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user01/b.txt",
                    "data/raw/user02/user2_20251004_log.csv",
                    "data/raw/user02/user2_20251005_log.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                    "data/raw/user03/user3_20251007_log.csv",
                ],
                "reconstruction_quality": [pd.NA, pd.NA, "unknown_requires_manual_check", "unknown_requires_manual_check", "unknown_requires_manual_check", "unknown_requires_manual_check"],
                "window_seconds": [20, 20, 20, 30, 20, 30],
            }
        )
    )
    payload = baseline_replication_split(meta)
    assert payload["available"] is True
    assert payload["is_loso"] is False
    assert payload["subjects"] == ["user01", "user02", "user03"]


def test_baseline_replication_split_excludes_explicitly_excluded_files_and_mrs_park() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user01", "user02", "user03", "mrs_park"],
                "phase": ["phase_4_post_surgery_recov", None, None, None],
                "session_id": ["u1", "u2", "u3", "m1"],
                "source_file": [
                    "data/raw/user01/a.txt",
                    "data/raw/user02/user2_20251008_log.csv",
                    "data/raw/user03/user3_20251009_log.csv",
                    "data/raw/mrs_park/1003_log.txt",
                ],
                "reconstruction_quality": [pd.NA, "exclude_from_main", "exclude_from_main", pd.NA],
                "window_seconds": [20, 20, 20, 20],
            }
        )
    )
    payload = baseline_replication_split(meta)
    assert payload["subjects"] == ["user01"]
    assert "user2_20251008_log.csv" in payload["excluded_files"]
    assert "user3_20251009_log.csv" in payload["excluded_files"]


def test_baseline_replication_keeps_same_group_in_single_split() -> None:
    meta = add_subject_columns(
        pd.DataFrame(
            {
                "user_id": ["user02", "user02", "user02", "user03"],
                "phase": [None, None, None, None],
                "session_id": ["s1", "s2", "s3", "s4"],
                "source_file": [
                    "data/raw/user02/user2_20251004_raw.csv",
                    "data/raw/user02/user2_20251004_aug1.csv",
                    "data/raw/user02/user2_20251004_aug2.csv",
                    "data/raw/user03/user3_20251006_log.csv",
                ],
                "reconstruction_quality": [
                    "unknown_requires_manual_check",
                    "unknown_requires_manual_check",
                    "unknown_requires_manual_check",
                    "unknown_requires_manual_check",
                ],
                "window_seconds": [20, 20, 20, 20],
            }
        )
    )
    payload = baseline_replication_split(meta)
    block = payload["splits_by_window"]["w20"]
    split_membership = {}
    for split_name in ["train", "val", "test"]:
        for idx in block[f"{split_name}_indices"]:
            split_membership[idx] = split_name
    source_splits = {split_membership[idx] for idx in [0, 1, 2] if idx in split_membership}
    assert len(source_splits) == 1


def test_train_val_split_within_train_group_exclusive() -> None:
    meta = pd.DataFrame({"session_id": ["a", "a", "b", "b", "c", "c"]})
    train_idx, val_idx = train_val_split_within_train(list(range(6)), meta, val_ratio=0.34, seed=1)
    train_sessions = set(meta.loc[train_idx, "session_id"])
    val_sessions = set(meta.loc[val_idx, "session_id"])
    assert train_sessions.isdisjoint(val_sessions)
    assert train_idx
    assert val_idx
