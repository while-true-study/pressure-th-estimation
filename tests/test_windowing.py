import pandas as pd

from src.data.preprocessing import mark_empty
from src.data.windowing import WindowingConfig, extract_windows, filter_windows, windows_to_arrays


def _frame(n: int = 30) -> pd.DataFrame:
    df = pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01", periods=n, freq="2s"),
            "session_id": ["s0"] * n,
            "user_id": ["u"] * n,
            "period": ["p"] * n,
            "phase": ["phase"] * n,
            "label_normalized": ["MOVE_LEFT"] * n,
            "temp": [25.0] * n,
            "humidity": [50.0] * n,
            **{f"fsr{i}": [200.0] * n for i in range(6)},
        }
    )
    return mark_empty(df)


def test_windowing_config_stride_default() -> None:
    cfg = WindowingConfig(window_seconds=20)
    assert cfg.stride_seconds == 10
    assert cfg.window_length == 10
    assert cfg.stride_length == 5


def test_extract_windows_count() -> None:
    cfg = WindowingConfig(window_seconds=20, dt=2.0)
    windows = extract_windows(_frame(30), cfg, user_id="u")
    assert len(windows) == 5
    assert windows[0]["pressure"].shape == (10, 6)
    assert windows[0]["label_mode"] == "MOVE_LEFT"


def test_filter_windows() -> None:
    cfg = WindowingConfig(window_seconds=20)
    windows = [
        {"empty_ratio": 0.6, "label_consistency": 1.0},
        {"empty_ratio": 0.0, "label_consistency": 0.7},
        {"empty_ratio": 0.0, "label_consistency": 0.9},
    ]
    kept, excluded = filter_windows(windows, cfg)
    assert len(kept) == 1
    assert excluded == {"empty_ratio_high": 1, "label_inconsistent": 1, "th_out_of_range": 0}


def test_filter_windows_excludes_th_out_of_range() -> None:
    cfg = WindowingConfig(window_seconds=20)
    windows = [
        {"empty_ratio": 0.0, "label_consistency": 1.0, "th_out_of_range": True},
        {"empty_ratio": 0.0, "label_consistency": 1.0, "th_out_of_range": False},
    ]
    kept, excluded = filter_windows(windows, cfg)
    assert len(kept) == 1
    assert excluded["th_out_of_range"] == 1


def test_windows_to_arrays_shape() -> None:
    cfg = WindowingConfig(window_seconds=20)
    windows = extract_windows(_frame(30), cfg, user_id="u")
    result = windows_to_arrays(windows)
    assert result["arrays"]["pressure"].shape == (5, 10, 6)
    assert result["arrays"]["temperature"].shape == (5,)
    assert len(result["meta"]) == 5
