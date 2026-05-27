from pathlib import Path

import pandas as pd

from scripts.check_dataset_integrity import classify_timestamp_precision, inspect_raw_timestamp_file


def test_classify_timestamp_precision_minute_level() -> None:
    values = pd.Series(["2025-10-05 00:50", "2025-10-05 00:51"], dtype="string")
    assert classify_timestamp_precision(values) == "minute-level"


def test_dataset_integrity_detects_duplicate_timestamps(tmp_path: Path) -> None:
    path = tmp_path / "dup.csv"
    path.write_text(
        "\n".join(
            [
                "TS(YYYY-MM-DD HH:MM),FSR1(A0),FSR2(A1),FSR3(A2),FSR4(A3),FSR5(A4),FSR6(A5),Temp(℃),Hum(%),Event",
                "2025-10-05 00:50,1,1,1,1,1,1,25,60,자리비움",
                "2025-10-05 00:50,1,1,1,1,1,1,25,60,자리비움",
                "2025-10-05 00:51,1,1,1,1,1,1,25,60,좌로이동",
            ]
        ),
        encoding="utf-8-sig",
    )
    info = inspect_raw_timestamp_file(path, user_id="user02")
    assert info["timestamp_precision"] == "minute-level"
    assert info["duplicate_count_before"] == 1
    assert info["rows_before_duplicate_handling"] == 3
    assert info["rows_after_duplicate_handling"] == 3
