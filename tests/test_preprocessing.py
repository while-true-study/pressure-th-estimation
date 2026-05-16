import pandas as pd

from src.data.preprocessing import (
    add_pressure_derivatives,
    clip_outliers,
    mark_empty,
    resample_uniform,
    split_sessions,
)


def test_clip_outliers() -> None:
    df = pd.DataFrame({"fsr0": [-1, 100, 5000], "fsr5": [pd.NA, 10, 5000], "temp": [-5, 25, 99], "humidity": [-1, 50, 101]})
    out = clip_outliers(df)
    assert out["fsr0"].tolist() == [0, 100, 4095]
    assert pd.isna(out.loc[0, "fsr5"])
    assert out["temp"].tolist() == [25.0, 25.0, 25.0]
    assert out["humidity"].tolist() == [50.0, 50.0, 50.0]


def test_clip_outliers_interpolates_invalid_temperature_humidity() -> None:
    df = pd.DataFrame({"temp": [22.0, 0.0, 24.0], "humidity": [45.0, 0.0, 55.0]})
    out = clip_outliers(df)
    assert out["temp"].tolist() == [22.0, 23.0, 24.0]
    assert out["humidity"].tolist() == [45.0, 50.0, 55.0]


def test_resample_uniform() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-01-01 00:00:00", "2026-01-01 00:00:03"]),
            "fsr0": [0, 3],
            "temp": [20, 23],
            "humidity": [50, 53],
            "label_normalized": ["A", "B"],
        }
    )
    out = resample_uniform(df, dt=2.0)
    assert out["timestamp"].diff().dropna().dt.total_seconds().eq(2).all()
    assert len(out) == 2


def test_split_sessions() -> None:
    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(["2026-01-01 00:00:00", "2026-01-01 00:00:02", "2026-01-01 00:01:05"]),
            "user_id": ["u", "u", "u"],
            "period": ["p", "p", "p"],
        }
    )
    out = split_sessions(df, tau_gap=60)
    assert out["session_local_idx"].tolist() == [0, 0, 1]
    assert out["session_id"].nunique() == 2


def test_add_pressure_derivatives() -> None:
    df = pd.DataFrame({"session_id": ["s", "s"], "fsr0": [1, 2], "fsr1": [1, 2], "fsr2": [1, 2], "fsr3": [1, 2], "fsr4": [1, 2], "fsr5": [pd.NA, pd.NA]})
    out = add_pressure_derivatives(df)
    assert out["pressure_sum"].tolist() == [5, 10]
    assert pd.isna(out.loc[0, "pressure_sum_delta"])
    assert out.loc[1, "pressure_sum_delta"] == 5


def test_mark_empty() -> None:
    df = pd.DataFrame({"fsr0": [0, 200], "fsr1": [99, 0]})
    out = mark_empty(df, theta_empty=100)
    assert out["is_empty"].tolist() == [True, False]
