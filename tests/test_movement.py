import numpy as np
import pandas as pd

from src.data.movement_features import compute_movement_features_batch
from src.features.movement import extract_movement_features


def _meta(n: int) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "window_id": [f"w{i}" for i in range(n)],
            "subject_id": ["user01"] * n,
            "user_id": ["user01"] * n,
            "source_file": ["f.txt"] * n,
            "log_id": ["log0"] * n,
        }
    )


def test_constant_pressure_has_low_movement() -> None:
    window = np.ones((10, 6)) * 100
    features = extract_movement_features(window, version="v5a")
    assert features["intensity"] == 0
    assert features["event_frequency"] == 0
    assert features["direction_change"] == 0


def test_pressure_jump_increases_intensity_and_event_frequency() -> None:
    window = np.zeros((10, 6))
    window[5:, :] = 1000
    features = extract_movement_features(window, version="v5a")
    assert features["intensity"] > 0
    assert features["event_frequency"] > 0


def test_left_right_shift_changes_directional_amount() -> None:
    window = np.zeros((10, 6))
    window[:5, [2, 5]] = 1000
    window[5:, [0, 3]] = 1000
    features = extract_movement_features(window, version="v5a")
    assert features["direction_amount"] > 0
    assert features["direction_change"] > 0


def test_movement_feature_batch_row_count_matches_meta() -> None:
    windows = np.ones((3, 10, 6), dtype=float) * 100
    features = compute_movement_features_batch(windows, _meta(3), user_id="user01", version="v5a")
    assert len(features) == 3
    assert features["window_id"].tolist() == ["w0", "w1", "w2"]


def test_movement_feature_values_are_finite() -> None:
    rng = np.random.default_rng(0)
    windows = rng.integers(0, 1000, size=(4, 10, 6))
    features = compute_movement_features_batch(windows, _meta(4), user_id="user01", version="v5d")
    numeric = features.select_dtypes(include=["number"])
    assert np.isfinite(numeric.to_numpy()).all()
