import pandas as pd

from src.data.splits import add_subject_id, assign_subject, loso_folds, train_val_split_within_train


def test_assign_subject() -> None:
    assert assign_subject(pd.Series({"user_id": "user01", "phase": "phase_4_post_surgery_recov"})) == "user01_v1"
    assert assign_subject(pd.Series({"user_id": "user01", "phase": "phase_5_sensor_changed"})) == "user01_v2"
    assert assign_subject(pd.Series({"user_id": "mrs_park", "phase": None})) == "mrs_park"
    assert assign_subject(pd.Series({"user_id": "unknown", "phase": None})) is None


def test_loso_folds_no_subject_leakage() -> None:
    meta = add_subject_id(
        pd.DataFrame(
            {
                "user_id": ["user01", "user01", "mrs_park"],
                "phase": ["phase_4_post_surgery_recov", "phase_5_sensor_changed", None],
                "session_id": ["a", "b", "c"],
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


def test_train_val_split_within_train_group_exclusive() -> None:
    meta = pd.DataFrame({"session_id": ["a", "a", "b", "b", "c", "c"]})
    train_idx, val_idx = train_val_split_within_train(list(range(6)), meta, val_ratio=0.34, seed=1)
    train_sessions = set(meta.loc[train_idx, "session_id"])
    val_sessions = set(meta.loc[val_idx, "session_id"])
    assert train_sessions.isdisjoint(val_sessions)
    assert train_idx
    assert val_idx
