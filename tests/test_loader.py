from pathlib import Path

import pandas as pd
import pytest

from src.data.loader import _resolve_csv_columns, load_csv_file, load_log_file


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


def test_load_csv_file_sanity() -> None:
    path = ROOT / "data/raw/user02/user2_20251004_log.csv"
    if not path.exists():
        pytest.skip(f"raw fixture not found: {path}")

    frame = load_csv_file(path, user_id="user02", period="normal")

    assert len(frame) > 0
    assert pd.api.types.is_datetime64_any_dtype(frame["timestamp"])
    assert frame["channel_count"].eq(6).all()
    assert frame["has_fsr5"].all()
    assert {"fsr0", "fsr1", "fsr2", "fsr3", "fsr4", "fsr5"}.issubset(frame.columns)
    assert frame["timestamp_source"].eq("reconstructed_from_minute").all()
    assert frame["reconstruction_method"].eq("minute_bucket_row_order_2s").all()
    assert frame["reconstruction_quality"].notna().all()


def test_csv_header_normalization_supports_aliases() -> None:
    resolved = _resolve_csv_columns(
        pd.Index(
            [
                "TS(YYYY-MM-DD HH:MM)",
                "FSR1(A0)",
                "FSR2",
                "FSR3(A2)",
                "FSR4",
                "FSR5(A4)",
                "FSR6",
                "Temp(℃)",
                "Hum(%)",
                "Event",
            ]
        )
    )
    assert resolved["timestamp_raw"] == "TS(YYYY-MM-DD HH:MM)"
    assert resolved["fsr0"] == "FSR1(A0)"
    assert resolved["fsr1"] == "FSR2"
    assert resolved["fsr5"] == "FSR6"
    assert resolved["temp"] == "Temp(℃)"
    assert resolved["humidity"] == "Hum(%)"
    assert resolved["label_raw"] == "Event"
