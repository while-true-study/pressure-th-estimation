from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm

from src.features.contact import (
    MRS_PARK_SENSOR_COORDS_1x5,
    USER01_SENSOR_COORDS_2x3,
    extract_all_contact_features,
)


def compute_contact_features_batch(pressure_array: np.ndarray, user_id: str, threshold: float = 100) -> pd.DataFrame:
    """윈도우 압력 배열 전체에 대해 Contact Structure Features를 계산한다."""
    coords = _coords_for_user(user_id)
    pressure = _adapt_pressure_array(pressure_array, user_id)
    rows = [
        extract_all_contact_features(window, coords, threshold=threshold)
        for window in tqdm(pressure, desc=f"contact_features:{user_id}")
    ]
    return pd.DataFrame(rows)


def save_contact_features(features_df: pd.DataFrame, meta_df: pd.DataFrame, output_path: str | Path) -> None:
    """window_id를 붙인 contact feature CSV를 저장한다."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if meta_df.empty or "window_id" not in meta_df.columns:
        result = pd.DataFrame(columns=["window_id"])
    else:
        result = pd.concat([meta_df[["window_id"]].reset_index(drop=True), features_df.reset_index(drop=True)], axis=1)
    result.to_csv(output, index=False)


def _coords_for_user(user_id: str) -> dict[int, tuple[float, float]]:
    if user_id.startswith("user01") or user_id in {"user02", "user03"}:
        return USER01_SENSOR_COORDS_2x3
    if user_id == "mrs_park":
        return MRS_PARK_SENSOR_COORDS_1x5
    raise ValueError(f"Unknown user_id for contact features: {user_id}")


def _adapt_pressure_array(pressure_array: np.ndarray, user_id: str) -> np.ndarray:
    if user_id == "mrs_park" and pressure_array.shape[-1] == 6 and np.isnan(pressure_array[..., 5]).all():
        return pressure_array[..., :5]
    return pressure_array
