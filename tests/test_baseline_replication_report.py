from pathlib import Path

from scripts.report_baseline_replication import build_report


def test_baseline_replication_report_includes_required_sections() -> None:
    payload = {
        "subjects": ["user01", "user02", "user03"],
        "excluded_files": ["user2_20251008_log.csv"],
        "warning": "User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.",
        "splits_by_window": {
            "w20": {
                "counts": {"train": 10, "val": 2, "test": 3},
                "senior_paper_counts": {"train": 69310, "val": 15299, "test": 15831},
                "subject_counts": {"train": {"user01": 4}, "val": {"user02": 1}, "test": {"user03": 1}},
                "groups": {"train": 2, "val": 1, "test": 1},
                "ratio_difference": {"train": -0.999, "val": -0.999, "test": -0.999},
            },
            "w30": {"counts": {}, "senior_paper_counts": {}, "subject_counts": {}, "groups": {}, "ratio_difference": {}},
            "w40": {"counts": {}, "senior_paper_counts": {}, "subject_counts": {}, "groups": {}, "ratio_difference": {}},
        },
    }
    lines = build_report(payload, Path("data/processed"))
    text = "\n".join(lines)
    assert "baseline_replication_split" in text
    assert "not LOSO" in text
    assert "Senior paper counts" in text
    assert "user2_20251008_log.csv" in text
