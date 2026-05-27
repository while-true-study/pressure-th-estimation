from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

from src.features.contact import MRS_PARK_SENSOR_COORDS_1x5, USER01_SENSOR_COORDS_2x3
from src.features.movement import extract_movement_features, movement_feature_versions


def compute_movement_features_batch(
    pressure_array: np.ndarray,
    meta_df: pd.DataFrame,
    user_id: str,
    version: str,
) -> pd.DataFrame:
    """윈도우 압력 배열 전체에 대해 movement feature를 계산한다."""
    coords = _coords_for_user(user_id)
    pressure = _adapt_pressure_array(pressure_array, user_id)
    rows = [extract_movement_features(window, version=version, sensor_coords=coords) for window in tqdm(pressure, desc=f"movement:{user_id}:{version}")]
    features = pd.DataFrame(rows)
    if meta_df.empty:
        return features
    prefix_cols = [col for col in ["window_id", "subject_id", "aux_subject_id", "user_id", "source_file", "log_id"] if col in meta_df.columns]
    return pd.concat([meta_df[prefix_cols].reset_index(drop=True), features.reset_index(drop=True)], axis=1)


def save_movement_features(features_df: pd.DataFrame, output_path: str | Path) -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    features_df.to_csv(output, index=False)


def movement_feature_output_name(version: str) -> str:
    if version not in movement_feature_versions():
        raise ValueError(f"Unsupported movement version: {version}")
    return f"movement_features_{version}.csv"


def _coords_for_user(user_id: str) -> dict[int, tuple[float, float]]:
    if user_id in {"user01", "user02", "user03"} or user_id.startswith("user01"):
        return USER01_SENSOR_COORDS_2x3
    if user_id == "mrs_park":
        return MRS_PARK_SENSOR_COORDS_1x5
    raise ValueError(f"Unknown user_id for movement features: {user_id}")


def _adapt_pressure_array(pressure_array: np.ndarray, user_id: str) -> np.ndarray:
    if user_id == "mrs_park" and pressure_array.shape[-1] == 6 and np.isnan(pressure_array[..., 5]).all():
        return pressure_array[..., :5]
    return pressure_array
