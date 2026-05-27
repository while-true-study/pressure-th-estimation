import pandas as pd

from src.data.dataset_policy import (
    AUXILIARY_ONLY,
    EXCLUDED_FROM_MAIN,
    MAIN_TIMESERIES_APPROVED,
    PRAGMATIC_SEQUENCE_ALLOWED,
    add_dataset_policy_columns,
    dataset_usage_for_row,
)


def test_user2_20251008_is_excluded_from_main() -> None:
    row = pd.Series(
        {
            "user_id": "user02",
            "source_file": "data/raw/user02/user2_20251008_log.csv",
            "reconstruction_quality": "exclude_from_main",
        }
    )
    assert dataset_usage_for_row(row) == EXCLUDED_FROM_MAIN


def test_user03_excluded_files_are_excluded_from_main() -> None:
    for name in [
        "user3_20251009_log.csv",
        "user3_20251010_log.csv",
        "user3_20251011_log.csv",
        "user3_20251012_log.csv",
    ]:
        row = pd.Series({"user_id": "user03", "source_file": f"data/raw/user03/{name}", "reconstruction_quality": "exclude_from_main"})
        assert dataset_usage_for_row(row) == EXCLUDED_FROM_MAIN


def test_user02_user03_become_pragmatic_sequence_allowed_when_not_explicitly_excluded() -> None:
    meta = add_dataset_policy_columns(
        pd.DataFrame(
            {
                "user_id": ["user02", "user03"],
                "source_file": ["data/raw/user02/user2_20251004_log.csv", "data/raw/user03/user3_20251006_log.csv"],
                "reconstruction_quality": ["unknown_requires_manual_check", "unknown_requires_manual_check"],
            }
        )
    )
    assert meta["dataset_usage"].tolist() == [PRAGMATIC_SEQUENCE_ALLOWED, PRAGMATIC_SEQUENCE_ALLOWED]
    assert meta["experiment_mode_eligible"].tolist() == ["pragmatic_sequence_loso", "pragmatic_sequence_loso"]


def test_user01_is_strict_and_pragmatic_eligible() -> None:
    meta = add_dataset_policy_columns(pd.DataFrame({"user_id": ["user01"], "source_file": ["data/raw/user01/a.txt"]}))
    assert meta.loc[0, "dataset_usage"] == MAIN_TIMESERIES_APPROVED
    assert meta.loc[0, "experiment_mode_eligible"] == "strict_main_timeseries,pragmatic_sequence_loso"


def test_user02_user03_are_not_marked_strict_main_timeseries_approved() -> None:
    meta = add_dataset_policy_columns(
        pd.DataFrame(
            {
                "user_id": ["user02", "user03"],
                "source_file": ["data/raw/user02/user2_20251004_log.csv", "data/raw/user03/user3_20251006_log.csv"],
            }
        )
    )
    assert meta["dataset_usage"].tolist() == [PRAGMATIC_SEQUENCE_ALLOWED, PRAGMATIC_SEQUENCE_ALLOWED]


def test_mrs_park_is_auxiliary_only() -> None:
    row = pd.Series({"user_id": "mrs_park", "source_file": "data/raw/mrs_park/1003_log.txt"})
    assert dataset_usage_for_row(row) == AUXILIARY_ONLY
