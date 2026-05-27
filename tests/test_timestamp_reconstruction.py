from pathlib import Path

import pandas as pd

from src.data.loader import load_csv_file
from src.data.preprocessing import preprocess_pipeline
from src.data.timestamp_reconstruction import analyze_timestamp_reconstruction
from src.data.windowing import WindowingConfig, extract_windows


def _minute_series(start: str, rows: int) -> list[str]:
    return [start] * rows


def test_exact_30_rows_per_minute_is_safe() -> None:
    values = pd.Series(_minute_series("2025-10-05 00:00", 30) + _minute_series("2025-10-05 00:01", 30), dtype="string")
    analysis = analyze_timestamp_reconstruction(values)
    assert analysis["reconstruction_quality"] == "safe_reconstruct_2s"
    assert analysis["synthetic_2s_reconstruction_plausible"] is True


def test_irregular_bucket_sizes_are_not_safe() -> None:
    values = pd.Series(
        _minute_series("2025-10-05 00:00", 12)
        + _minute_series("2025-10-05 00:01", 41)
        + _minute_series("2025-10-05 00:02", 18),
        dtype="string",
    )
    analysis = analyze_timestamp_reconstruction(values)
    assert analysis["reconstruction_quality"] != "safe_reconstruct_2s"


def test_non_monotonic_minute_timestamps_are_detected() -> None:
    values = pd.Series(
        _minute_series("2025-10-05 00:00", 30)
        + _minute_series("2025-10-05 00:02", 30)
        + _minute_series("2025-10-05 00:01", 30),
        dtype="string",
    )
    analysis = analyze_timestamp_reconstruction(values)
    assert analysis["row_order_monotonic"] is False
    assert analysis["file_order_appears_stable"] is False


def test_duplicate_after_reconstruction_is_flagged() -> None:
    values = pd.Series(
        _minute_series("2025-10-05 00:00", 31) + _minute_series("2025-10-05 00:01", 30),
        dtype="string",
    )
    analysis = analyze_timestamp_reconstruction(values)
    assert analysis["reconstruction_duplicate_count"] > 0
    assert analysis["reconstruction_quality"] == "exclude_from_main"


def test_metadata_fields_are_propagated_for_reconstructed_timestamps(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    rows = ["TS(YYYY-MM-DD HH:MM),FSR1(A0),FSR2(A1),FSR3(A2),FSR4(A3),FSR5(A4),FSR6(A5),Temp(℃),Hum(%),Event"]
    for minute in ["2025-10-05 00:00", "2025-10-05 00:01"]:
        for _ in range(30):
            rows.append(f"{minute},10,20,30,40,50,60,25,60,자리비움")
    path.write_text("\n".join(rows) + "\n", encoding="utf-8-sig")

    raw = load_csv_file(path, user_id="user02", period="normal")
    processed = preprocess_pipeline(raw, user_id="user02")
    windows = extract_windows(processed, WindowingConfig(window_seconds=20), user_id="user02")

    assert raw["timestamp_source"].eq("reconstructed_from_minute").all()
    assert raw["reconstruction_quality"].eq("safe_reconstruct_2s").all()
    assert windows
    assert windows[0]["timestamp_source"] == "reconstructed_from_minute"
    assert windows[0]["reconstruction_quality"] == "safe_reconstruct_2s"
