from pathlib import Path

import pandas as pd
import pytest

from src.data.loader import load_log_file


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("path", "user_id", "period", "channel_count"),
    [
        (
            ROOT / "data/raw/user01/2025년_수술전/demo_user01_20250825T222151_20250826T042430.txt",
            "user01",
            "pre_surgery",
            6,
        ),
        (ROOT / "data/raw/user01/2025년_수술후/1105_log.txt", "user01", "post_surgery", 6),
        (ROOT / "data/raw/user01/2026년/0101.txt", "user01", "2026", 6),
        (ROOT / "data/raw/mrs_park/1003_log.txt", "mrs_park", "normal", 5),
    ],
)
def test_load_log_file_sanity(
    path: Path, user_id: str, period: str, channel_count: int
) -> None:
    if not path.exists():
        pytest.skip(f"raw fixture not found: {path}")

    frame = load_log_file(path, user_id=user_id, period=period)

    assert len(frame) > 0
    assert pd.api.types.is_datetime64_any_dtype(frame["timestamp"])
    assert {"fsr0", "fsr1", "fsr2", "fsr3", "fsr4", "fsr5"}.issubset(frame.columns)
    assert {"temp", "humidity", "label_raw", "label_normalized", "event"}.issubset(
        frame.columns
    )
    assert frame["user_id"].eq(user_id).all()
    assert frame["period"].eq(period).all()
    assert frame["channel_count"].eq(channel_count).all()
    if channel_count == 5:
        assert frame["fsr5"].isna().all()
