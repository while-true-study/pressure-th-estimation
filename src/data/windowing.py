from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

FSR_COLUMNS = [f"fsr{i}" for i in range(6)]


@dataclass
class WindowingConfig:
    window_seconds: int
    dt: float = 2.0
    stride_seconds: int | None = None
    empty_ratio_threshold: float = 0.5
    label_consistency_threshold: float = 0.8
    exclude_empty: bool = True
    exclude_inconsistent: bool = True
    exclude_th_out_of_range: bool = True
    temperature_range: tuple[float, float] = (10.0, 40.0)
    humidity_range: tuple[float, float] = (15.0, 90.0)
    window_length: int = field(init=False)
    stride_length: int = field(init=False)

    def __post_init__(self) -> None:
        if self.stride_seconds is None:
            self.stride_seconds = self.window_seconds // 2
        self.window_length = int(self.window_seconds // self.dt)
        self.stride_length = int(self.stride_seconds // self.dt)
        if self.window_length <= 0 or self.stride_length <= 0:
            raise ValueError("window_length and stride_length must be positive")


def extract_windows(df: pd.DataFrame, config: WindowingConfig, user_id: str) -> list[dict[str, Any]]:
    """전처리된 DataFrame에서 session별 sliding window를 추출한다."""
    windows: list[dict[str, Any]] = []
    for session_id, session in df.sort_values("timestamp").groupby("session_id"):
        if len(session) < config.window_length:
            continue
        session = session.reset_index(drop=True)
        pressure = session[FSR_COLUMNS].to_numpy(dtype=float, copy=False)
        labels = session["label_normalized"].astype(str).to_numpy()
        is_empty = session["is_empty"].to_numpy(dtype=float)
        temp = session["temp"].to_numpy(dtype=float)
        humidity = session["humidity"].to_numpy(dtype=float)
        timestamps = pd.to_datetime(session["timestamp"]).to_numpy()
        period = str(session["period"].iloc[0]) if "period" in session.columns else ""
        phase = str(session["phase"].iloc[0]) if "phase" in session.columns else None
        source_file = str(session["source_file"].iloc[0]) if "source_file" in session.columns else ""
        log_id = str(session["log_id"].iloc[0]) if "log_id" in session.columns else ""
        timestamp_source = str(session["timestamp_source"].iloc[0]) if "timestamp_source" in session.columns else ""
        reconstruction_method = str(session["reconstruction_method"].iloc[0]) if "reconstruction_method" in session.columns else ""
        reconstruction_quality = str(session["reconstruction_quality"].iloc[0]) if "reconstruction_quality" in session.columns else ""
        dataset_usage = str(session["dataset_usage"].iloc[0]) if "dataset_usage" in session.columns else ""
        exclusion_reason = str(session["exclusion_reason"].iloc[0]) if "exclusion_reason" in session.columns else ""
        experiment_mode_eligible = (
            str(session["experiment_mode_eligible"].iloc[0]) if "experiment_mode_eligible" in session.columns else ""
        )
        for win_idx, start in enumerate(range(0, len(session) - config.window_length + 1, config.stride_length)):
            end = start + config.window_length
            window_labels = labels[start:end]
            label_values, counts = np.unique(window_labels, return_counts=True)
            mode_pos = int(np.argmax(counts))
            label_mode = str(label_values[mode_pos])
            distribution = {str(label): float(count / config.window_length) for label, count in zip(label_values, counts, strict=True)}
            temperature = float(np.nanmean(temp[start:end]))
            humidity_mean = float(np.nanmean(humidity[start:end]))
            windows.append(
                {
                    "window_id": f"{session_id}_w{win_idx:04d}",
                    "session_id": str(session_id),
                    "user_id": user_id,
                    "period": period,
                    "phase": phase,
                    "source_file": source_file,
                    "log_id": log_id,
                    "timestamp_source": timestamp_source,
                    "reconstruction_method": reconstruction_method,
                    "reconstruction_quality": reconstruction_quality,
                    "dataset_usage": dataset_usage,
                    "exclusion_reason": exclusion_reason,
                    "experiment_mode_eligible": experiment_mode_eligible,
                    "start_time": pd.Timestamp(timestamps[start]),
                    "end_time": pd.Timestamp(timestamps[end - 1]),
                    "pressure": pressure[start:end],
                    "label_mode": label_mode,
                    "label_consistency": float(distribution[label_mode]),
                    "label_distribution": distribution,
                    "temperature": temperature,
                    "humidity": humidity_mean,
                    "th_out_of_range": _is_th_out_of_range(temperature, humidity_mean, config),
                    "empty_ratio": float(np.nanmean(is_empty[start:end])),
                    "n_samples": config.window_length,
                }
            )
    return windows


def filter_windows(windows: list[dict[str, Any]], config: WindowingConfig) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """empty_ratio와 label consistency 기준으로 윈도우를 필터링한다."""
    kept: list[dict[str, Any]] = []
    excluded = {"empty_ratio_high": 0, "label_inconsistent": 0, "th_out_of_range": 0}
    for window in windows:
        if config.exclude_empty and window["empty_ratio"] >= config.empty_ratio_threshold:
            excluded["empty_ratio_high"] += 1
            continue
        if config.exclude_inconsistent and window["label_consistency"] < config.label_consistency_threshold:
            excluded["label_inconsistent"] += 1
            continue
        if config.exclude_th_out_of_range and window.get("th_out_of_range", False):
            excluded["th_out_of_range"] += 1
            continue
        kept.append(window)
    total = len(windows)
    print(f"[filter_windows] kept={len(kept)}/{total}, excluded={excluded}", flush=True)
    return kept, excluded


def _is_th_out_of_range(temperature: float, humidity: float, config: WindowingConfig) -> bool:
    temp_min, temp_max = config.temperature_range
    hum_min, hum_max = config.humidity_range
    return (
        not np.isfinite(temperature)
        or not np.isfinite(humidity)
        or temperature < temp_min
        or temperature > temp_max
        or humidity < hum_min
        or humidity > hum_max
    )


def windows_to_arrays(windows: list[dict[str, Any]]) -> dict[str, Any]:
    """윈도우 리스트를 학습 배열과 메타 DataFrame으로 변환한다."""
    pressure = np.stack([w["pressure"] for w in windows]).astype("float32") if windows else np.empty((0, 0, 6), dtype="float32")
    temperature = np.asarray([w["temperature"] for w in windows], dtype="float32")
    humidity = np.asarray([w["humidity"] for w in windows], dtype="float32")
    meta_cols = [
        "window_id",
        "session_id",
        "user_id",
        "period",
        "phase",
        "source_file",
        "log_id",
        "timestamp_source",
        "reconstruction_method",
        "reconstruction_quality",
        "dataset_usage",
        "exclusion_reason",
        "experiment_mode_eligible",
        "start_time",
        "end_time",
        "label_mode",
        "label_consistency",
        "empty_ratio",
        "temperature",
        "humidity",
    ]
    meta = pd.DataFrame([{col: w.get(col) for col in meta_cols} for w in windows])
    return {"arrays": {"pressure": pressure, "temperature": temperature, "humidity": humidity}, "meta": meta}


def save_windowed_dataset(arrays_dict: dict[str, np.ndarray], meta_df: pd.DataFrame, output_dir: str | Path) -> None:
    """윈도우 배열은 NPZ, 메타정보는 CSV로 저장한다."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_dir / "data.npz", **arrays_dict)
    meta = meta_df.copy()
    for col in ["start_time", "end_time"]:
        if col in meta.columns:
            meta[col] = pd.to_datetime(meta[col]).dt.strftime("%Y-%m-%dT%H:%M:%S")
    meta.to_csv(out_dir / "meta.csv", index=False)
