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
        for win_idx, start in enumerate(range(0, len(session) - config.window_length + 1, config.stride_length)):
            chunk = session.iloc[start : start + config.window_length]
            labels = chunk["label_normalized"].astype(str)
            distribution = labels.value_counts(normalize=True).to_dict()
            label_mode = max(distribution, key=distribution.get)
            windows.append(
                {
                    "window_id": f"{session_id}_w{win_idx:04d}",
                    "session_id": str(session_id),
                    "user_id": user_id,
                    "period": str(chunk["period"].iloc[0]) if "period" in chunk.columns else "",
                    "phase": str(chunk["phase"].iloc[0]) if "phase" in chunk.columns else None,
                    "start_time": chunk["timestamp"].iloc[0],
                    "end_time": chunk["timestamp"].iloc[-1],
                    "pressure": chunk[FSR_COLUMNS].to_numpy(dtype=float),
                    "label_mode": label_mode,
                    "label_consistency": float(distribution[label_mode]),
                    "label_distribution": distribution,
                    "temperature": float(chunk["temp"].mean()),
                    "humidity": float(chunk["humidity"].mean()),
                    "empty_ratio": float(chunk["is_empty"].mean()),
                    "n_samples": len(chunk),
                }
            )
    return windows


def filter_windows(windows: list[dict[str, Any]], config: WindowingConfig) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """empty_ratio와 label consistency 기준으로 윈도우를 필터링한다."""
    kept: list[dict[str, Any]] = []
    excluded = {"empty_ratio_high": 0, "label_inconsistent": 0}
    for window in windows:
        if config.exclude_empty and window["empty_ratio"] >= config.empty_ratio_threshold:
            excluded["empty_ratio_high"] += 1
            continue
        if config.exclude_inconsistent and window["label_consistency"] < config.label_consistency_threshold:
            excluded["label_inconsistent"] += 1
            continue
        kept.append(window)
    total = len(windows)
    print(f"[filter_windows] kept={len(kept)}/{total}, excluded={excluded}")
    return kept, excluded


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
        "start_time",
        "end_time",
        "label_mode",
        "label_consistency",
        "empty_ratio",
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
