import math

import numpy as np
import pytest

from src.features.contact import (
    USER01_SENSOR_COORDS_2x3,
    center_of_pressure,
    contact_area,
    extract_all_contact_features,
    pressure_concentration_ratio,
    pressure_distribution_entropy,
)


def test_zero_pressure_window() -> None:
    window = np.zeros((10, 6))

    entropy = pressure_distribution_entropy(window)
    cop = center_of_pressure(window, USER01_SENSOR_COORDS_2x3)
    area = contact_area(window)
    concentration = pressure_concentration_ratio(window)

    assert entropy["entropy_mean"] == 0
    assert entropy["normalized_entropy_mean"] == 0
    assert area["contact_area_mean"] == 0
    assert area["contact_ratio_mean"] == 0
    assert math.isnan(cop["cop_x_mean"])
    assert math.isnan(cop["cop_y_mean"])
    assert math.isnan(concentration["top1_ratio_mean"])


def test_single_channel_active_window() -> None:
    window = np.zeros((10, 6))
    window[:, 2] = 1000

    entropy = pressure_distribution_entropy(window)
    concentration = pressure_concentration_ratio(window)
    cop = center_of_pressure(window, USER01_SENSOR_COORDS_2x3)

    assert entropy["entropy_mean"] == pytest.approx(0)
    assert entropy["normalized_entropy_mean"] == pytest.approx(0)
    assert concentration["top1_ratio_mean"] == pytest.approx(1)
    assert concentration["top2_ratio_mean"] == pytest.approx(1)
    assert cop["cop_x_mean"] == pytest.approx(-1)
    assert cop["cop_y_mean"] == pytest.approx(1)


def test_uniform_pressure_window() -> None:
    window = np.ones((10, 6)) * 100

    entropy = pressure_distribution_entropy(window)
    concentration = pressure_concentration_ratio(window)

    assert entropy["entropy_mean"] == pytest.approx(math.log(6))
    assert entropy["normalized_entropy_mean"] == pytest.approx(1)
    assert concentration["top1_ratio_mean"] == pytest.approx(1 / 6)
    assert concentration["top2_ratio_mean"] == pytest.approx(2 / 6)


def test_contact_area_threshold() -> None:
    window = np.array([[0, 101, 200, 99, 500, 100], [200, 200, 0, 0, 0, 0]])

    features = contact_area(window, threshold=100)

    assert features["contact_area_mean"] == pytest.approx(2.5)
    assert features["contact_area_max"] == pytest.approx(3)
    assert features["contact_ratio_mean"] == pytest.approx(2.5 / 6)


def test_extract_all_contact_features_sanity() -> None:
    rng = np.random.default_rng(42)
    window = rng.integers(0, 1000, size=(10, 6))

    features = extract_all_contact_features(window, USER01_SENSOR_COORDS_2x3)

    assert 15 <= len(features) <= 25
    assert "normalized_entropy_mean" in features
    assert "entropy_mean" not in features
    assert "cop_path_length" in features
    assert "contact_ratio_mean" in features
    assert "contact_area_mean" not in features
    assert "top1_ratio_mean" in features


def test_user01_sensor_coordinate_signs() -> None:
    left_window = np.zeros((10, 6))
    right_window = np.zeros((10, 6))
    up_window = np.zeros((10, 6))
    down_window = np.zeros((10, 6))
    left_window[:, [2, 5]] = 1000
    right_window[:, [0, 3]] = 1000
    up_window[:, 1] = 1000
    down_window[:, 4] = 1000

    assert center_of_pressure(left_window, USER01_SENSOR_COORDS_2x3)["cop_x_mean"] < 0
    assert center_of_pressure(right_window, USER01_SENSOR_COORDS_2x3)["cop_x_mean"] > 0
    assert center_of_pressure(up_window, USER01_SENSOR_COORDS_2x3)["cop_y_mean"] > 0
    assert center_of_pressure(down_window, USER01_SENSOR_COORDS_2x3)["cop_y_mean"] < 0
