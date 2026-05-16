from __future__ import annotations

import numpy as np

# Verified from phase_4 data: MOVE_LEFT activates fsr2/fsr5 (left side),
# MOVE_RIGHT activates fsr0/fsr3 (right side).
# Coordinate system: x positive=right, y positive=top (user-facing).
USER01_SENSOR_COORDS_2x3 = {
    0: (1.0, 1.0),  # 우상
    1: (0.0, 1.0),  # 중상
    2: (-1.0, 1.0),  # 좌상
    3: (1.0, -1.0),  # 우하
    4: (0.0, -1.0),  # 중하
    5: (-1.0, -1.0),  # 좌하
}

# Mrs.Park (5채널) - 배치 불명. 일단 1x5 가정.
MRS_PARK_SENSOR_COORDS_1x5 = {
    0: (-1.0, 0.0),
    1: (-0.5, 0.0),
    2: (0.0, 0.0),
    3: (0.5, 0.0),
    4: (1.0, 0.0),
}


def pressure_distribution_entropy(window: np.ndarray, eps: float = 1e-9) -> dict[str, float]:
    """윈도우 내 압력 분포 entropy 통계를 계산한다."""
    values = _as_2d_float(window)
    channels = values.shape[1]
    total = values.sum(axis=1)
    probs = np.divide(values, total[:, None], out=np.zeros_like(values), where=total[:, None] > 0)
    entropy = -np.sum(np.where(probs > 0, probs * np.log(probs + eps), 0.0), axis=1)
    entropy = np.where(total > 0, entropy, 0.0)
    entropy = np.maximum(entropy, 0.0)
    norm = entropy / np.log(channels) if channels > 1 else entropy
    return {
        "entropy_mean": _mean(entropy),
        "entropy_std": _std(entropy),
        "entropy_max": _max(entropy),
        "entropy_min": _min(entropy),
        "normalized_entropy_mean": _mean(norm),
        "normalized_entropy_std": _std(norm),
        "normalized_entropy_max": _max(norm),
        "normalized_entropy_min": _min(norm),
    }


def center_of_pressure(
    window: np.ndarray, sensor_coords: dict[int, tuple[float, float]], eps: float = 1e-9
) -> dict[str, float]:
    """윈도우 내 Center of Pressure 통계와 이동 경로 길이를 계산한다."""
    values = _as_2d_float(window)
    coords = _coords_array(sensor_coords, values.shape[1])
    total = values.sum(axis=1)
    cop_x = np.full(values.shape[0], np.nan)
    cop_y = np.full(values.shape[0], np.nan)
    valid = total > eps
    cop_x[valid] = values[valid].dot(coords[:, 0]) / total[valid]
    cop_y[valid] = values[valid].dot(coords[:, 1]) / total[valid]
    valid_xy = np.column_stack([cop_x, cop_y])
    valid_xy = valid_xy[~np.isnan(valid_xy).any(axis=1)]
    if len(valid_xy) > 1:
        cop_path_length = float(np.linalg.norm(np.diff(valid_xy, axis=0), axis=1).sum())
    else:
        cop_path_length = 0.0
    return {
        "cop_x_mean": _nanmean(cop_x),
        "cop_y_mean": _nanmean(cop_y),
        "cop_x_std": _nanstd(cop_x),
        "cop_y_std": _nanstd(cop_y),
        "cop_path_length": cop_path_length,
        "cop_range_x": _nanrange(cop_x),
        "cop_range_y": _nanrange(cop_y),
    }


def contact_area(window: np.ndarray, threshold: float = 100) -> dict[str, float]:
    """threshold 초과 채널 수 기반 접촉 면적 통계를 계산한다."""
    values = _as_2d_float(window)
    area = (values > threshold).sum(axis=1).astype(float)
    ratio = area / values.shape[1]
    return {
        "contact_area_mean": _mean(area),
        "contact_area_std": _std(area),
        "contact_area_max": _max(area),
        "contact_ratio_mean": _mean(ratio),
    }


def pressure_concentration_ratio(window: np.ndarray, eps: float = 1e-9) -> dict[str, float]:
    """최대 및 상위 2개 채널 압력 집중도를 계산한다."""
    values = _as_2d_float(window)
    total = values.sum(axis=1)
    sorted_values = np.sort(values, axis=1)
    top1 = np.full(values.shape[0], np.nan)
    top2 = np.full(values.shape[0], np.nan)
    valid = total > eps
    top1[valid] = sorted_values[valid, -1] / total[valid]
    top2[valid] = sorted_values[valid, -2:].sum(axis=1) / total[valid]
    return {
        "top1_ratio_mean": _nanmean(top1),
        "top1_ratio_std": _nanstd(top1),
        "top2_ratio_mean": _nanmean(top2),
        "top2_ratio_std": _nanstd(top2),
    }


def extract_all_contact_features(
    window: np.ndarray, sensor_coords: dict[int, tuple[float, float]], threshold: float = 100
) -> dict[str, float]:
    """중복을 제거한 Contact Structure Feature dict를 반환한다."""
    entropy = pressure_distribution_entropy(window)
    area = contact_area(window, threshold=threshold)
    features = (
        {key: value for key, value in entropy.items() if key.startswith("normalized_entropy_")}
        | center_of_pressure(window, sensor_coords)
        | {key: value for key, value in area.items() if key != "contact_area_mean"}
        | pressure_concentration_ratio(window)
    )
    # Redundant features removed from aggregated dict. Individual functions still available.
    return features


def _as_2d_float(window: np.ndarray) -> np.ndarray:
    values = np.asarray(window, dtype=float)
    if values.ndim != 2:
        raise ValueError(f"window must be 2D, got shape={values.shape}")
    return np.nan_to_num(values, nan=0.0, posinf=0.0, neginf=0.0)


def _coords_array(sensor_coords: dict[int, tuple[float, float]], channels: int) -> np.ndarray:
    missing = [idx for idx in range(channels) if idx not in sensor_coords]
    if missing:
        raise ValueError(f"sensor_coords missing channels: {missing}")
    return np.asarray([sensor_coords[idx] for idx in range(channels)], dtype=float)


def _mean(values: np.ndarray) -> float:
    return float(np.mean(values))


def _std(values: np.ndarray) -> float:
    return float(np.std(values))


def _max(values: np.ndarray) -> float:
    return float(np.max(values))


def _min(values: np.ndarray) -> float:
    return float(np.min(values))


def _nanmean(values: np.ndarray) -> float:
    return float(np.nanmean(values)) if not np.isnan(values).all() else float("nan")


def _nanstd(values: np.ndarray) -> float:
    return float(np.nanstd(values)) if not np.isnan(values).all() else float("nan")


def _nanrange(values: np.ndarray) -> float:
    return float(np.nanmax(values) - np.nanmin(values)) if not np.isnan(values).all() else float("nan")
