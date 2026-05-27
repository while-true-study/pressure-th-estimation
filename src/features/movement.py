from __future__ import annotations

import math

import numpy as np

from src.features.contact import USER01_SENSOR_COORDS_2x3, _as_2d_float, _coords_array

DEFAULT_MOVEMENT_VERSIONS = ("v5a", "v5b", "v5c", "v5d")
VERSION_PARAMS = {
    "v5a": {"weights": (0.30, 0.20, 0.20, 0.15, 0.15), "target": 0.35, "sigma": 0.18},
    "v5b": {"weights": (0.24, 0.24, 0.18, 0.17, 0.17), "target": 0.32, "sigma": 0.16},
    "v5c": {"weights": (0.18, 0.22, 0.22, 0.19, 0.19), "target": 0.30, "sigma": 0.15},
    "v5d": {"weights": (0.28, 0.18, 0.16, 0.19, 0.19), "target": 0.38, "sigma": 0.20},
}


def movement_feature_versions() -> tuple[str, ...]:
    return DEFAULT_MOVEMENT_VERSIONS


def extract_movement_components(
    window: np.ndarray,
    sensor_coords: dict[int, tuple[float, float]] = USER01_SENSOR_COORDS_2x3,
    eps: float = 1e-9,
) -> dict[str, float]:
    """한 윈도우의 movement-derived base components를 계산한다."""
    values = _as_2d_float(window)
    coords = _coords_array(sensor_coords, values.shape[1])
    total_pressure = values.sum(axis=1)
    total_diff = np.diff(total_pressure)
    abs_diff = np.abs(total_diff)

    intensity = float(abs_diff.mean()) if abs_diff.size else 0.0
    variability = _mad(total_pressure)
    diff_mad = _mad(total_diff) if total_diff.size else 0.0
    robust_threshold = float(np.median(abs_diff) + 3.0 * diff_mad) if abs_diff.size else 0.0
    if robust_threshold <= eps:
        robust_threshold = eps
    event_frequency = float(np.mean(abs_diff > robust_threshold)) if abs_diff.size else 0.0

    x = coords[:, 0]
    y = coords[:, 1]
    weighted_x = values.dot(x)
    weighted_y = values.dot(y)
    direction_lr = np.divide(weighted_x, total_pressure + eps)
    direction_tb = np.divide(weighted_y, total_pressure + eps)
    direction_change = _direction_change_rate(direction_lr, direction_tb)
    direction_amount = float(
        (np.abs(np.diff(direction_lr)).mean() if len(direction_lr) > 1 else 0.0
         + np.abs(np.diff(direction_tb)).mean() if len(direction_tb) > 1 else 0.0)
        / 2.0
    )

    pressure_scale = float(np.median(total_pressure) + eps)
    norm_intensity = float(np.tanh(intensity / pressure_scale))
    norm_variability = float(np.tanh(variability / pressure_scale))
    norm_event_frequency = float(np.clip(event_frequency, 0.0, 1.0))
    norm_direction_change = float(np.clip(direction_change, 0.0, 1.0))
    norm_direction_amount = float(np.tanh(direction_amount))

    return {
        "total_pressure_mean": float(total_pressure.mean()) if len(total_pressure) else 0.0,
        "total_pressure_std": float(total_pressure.std()) if len(total_pressure) else 0.0,
        "intensity": intensity,
        "variability": variability,
        "event_frequency": event_frequency,
        "direction_change": direction_change,
        "direction_amount": direction_amount,
        "norm_intensity": norm_intensity,
        "norm_variability": norm_variability,
        "norm_event_frequency": norm_event_frequency,
        "norm_direction_change": norm_direction_change,
        "norm_direction_amount": norm_direction_amount,
        "robust_event_threshold": robust_threshold,
    }


def score_movement_version(components: dict[str, float], version: str) -> dict[str, float]:
    """base component를 버전별 movement/comfort score로 변환한다."""
    if version not in VERSION_PARAMS:
        raise ValueError(f"Unsupported movement version: {version}")
    params = VERSION_PARAMS[version]
    weights = params["weights"]
    movement_score = float(
        weights[0] * components["norm_intensity"]
        + weights[1] * components["norm_variability"]
        + weights[2] * components["norm_event_frequency"]
        + weights[3] * components["norm_direction_change"]
        + weights[4] * components["norm_direction_amount"]
    )
    comfort_score = float(
        math.exp(-0.5 * ((movement_score - params["target"]) / max(params["sigma"], 1e-6)) ** 2)
    )
    return {
        "movement_version": version,
        "movement_score": movement_score,
        "comfort_score": comfort_score,
    }


def extract_movement_features(
    window: np.ndarray,
    version: str,
    sensor_coords: dict[int, tuple[float, float]] = USER01_SENSOR_COORDS_2x3,
) -> dict[str, float]:
    components = extract_movement_components(window, sensor_coords=sensor_coords)
    return components | score_movement_version(components, version)


def _mad(values: np.ndarray) -> float:
    arr = np.asarray(values, dtype=float)
    if arr.size == 0:
        return 0.0
    med = np.median(arr)
    return float(np.median(np.abs(arr - med)))


def _direction_change_rate(direction_lr: np.ndarray, direction_tb: np.ndarray, eps: float = 1e-6) -> float:
    if len(direction_lr) < 2:
        return 0.0
    lr_sign = _stable_sign(direction_lr, eps)
    tb_sign = _stable_sign(direction_tb, eps)
    lr_flips = np.count_nonzero(np.diff(lr_sign) != 0)
    tb_flips = np.count_nonzero(np.diff(tb_sign) != 0)
    denom = max(2 * (len(direction_lr) - 1), 1)
    return float((lr_flips + tb_flips) / denom)


def _stable_sign(values: np.ndarray, eps: float) -> np.ndarray:
    signs = np.sign(np.asarray(values, dtype=float))
    signs[np.abs(values) <= eps] = 0
    return signs.astype(int)
