from __future__ import annotations

import numpy as np
import pandas as pd

FSR_COLUMNS = [f"fsr{i}" for i in range(6)]
TEMP_RANGE = (10.0, 40.0)
HUMIDITY_RANGE = (15.0, 90.0)


def clip_outliers(df: pd.DataFrame, channel_cols: list[str] | None = None) -> pd.DataFrame:
    """압력은 센서 범위로 clipping하고, T/H 비현실값은 보간한다."""
    out = df.copy()
    channels = channel_cols or [col for col in FSR_COLUMNS if col in out.columns]
    for col in channels:
        out[col] = out[col].where(out[col].isna(), out[col].clip(0, 4095))
    if "temp" in out.columns:
        out["temp"] = _clean_environment_series(out["temp"], *TEMP_RANGE)
    if "humidity" in out.columns:
        out["humidity"] = _clean_environment_series(out["humidity"], *HUMIDITY_RANGE)
    return out


def _clean_environment_series(series: pd.Series, lower: float, upper: float) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    values = values.mask((values < lower) | (values > upper))
    values = values.interpolate(method="linear", limit=5, limit_direction="both")
    values = values.ffill().bfill()
    return values


def resample_uniform(df: pd.DataFrame, dt: float = 2.0, tau_gap: float = 60.0) -> pd.DataFrame:
    """timestamp 기준으로 dt초 균일 간격 리샘플링을 수행한다."""
    if df.empty:
        return df.copy()
    sorted_df = df.sort_values("timestamp").copy()
    before = len(sorted_df)
    freq = f"{int(dt * 1000)}ms"
    gap = sorted_df["timestamp"].diff().dt.total_seconds().fillna(0)
    sorted_df["_resample_segment"] = (gap >= tau_gap).cumsum()
    frames = [_resample_segment(seg.drop(columns="_resample_segment"), freq) for _, seg in sorted_df.groupby("_resample_segment")]
    result = pd.concat(frames, ignore_index=True) if frames else sorted_df.drop(columns="_resample_segment")
    print(f"[resample_uniform] rows: {before} -> {len(result)}")
    return result


def _resample_segment(segment: pd.DataFrame, freq: str) -> pd.DataFrame:
    numeric_cols = [c for c in [*FSR_COLUMNS, "temp", "humidity"] if c in segment.columns]
    label_cols = [
        c
        for c in [
            "label_normalized",
            "label_raw",
            "event",
            "user_id",
            "period",
            "phase",
            "source_file",
            "log_id",
            "channel_count",
            "has_fsr5",
            "timestamp_source",
            "reconstruction_method",
            "reconstruction_quality",
            "dataset_usage",
            "exclusion_reason",
            "experiment_mode_eligible",
        ]
        if c in segment.columns
    ]
    numeric = segment.groupby("timestamp")[numeric_cols].mean()
    labels = segment.groupby("timestamp")[label_cols].last() if label_cols else pd.DataFrame(index=numeric.index)
    resampled = numeric.resample(freq).mean().interpolate(method="linear")
    for col in label_cols:
        resampled[col] = labels[col].resample(freq).ffill().bfill()
    return resampled.reset_index()


def split_sessions(df: pd.DataFrame, tau_gap: float = 60.0) -> pd.DataFrame:
    """인접 timestamp 차이가 tau_gap초 이상이면 새 session_id를 부여한다."""
    if df.empty:
        return df.copy()
    out = df.sort_values("timestamp").copy()
    gap = out["timestamp"].diff().dt.total_seconds().fillna(0)
    local_idx = (gap >= tau_gap).cumsum().astype(int)
    out["session_local_idx"] = local_idx
    user = out["user_id"].astype(str) if "user_id" in out.columns else pd.Series("unknown", index=out.index)
    period = out["period"].astype(str) if "period" in out.columns else pd.Series("normal", index=out.index)
    if "phase" in out.columns:
        phase = out["phase"].fillna("none").astype(str)
        out["session_id"] = [
            f"{u}_{p}_{ph}_s{i:04d}" for u, p, ph, i in zip(user, period, phase, local_idx, strict=True)
        ]
    else:
        out["session_id"] = [f"{u}_{p}_s{i:04d}" for u, p, i in zip(user, period, local_idx, strict=True)]
    return out


def add_pressure_derivatives(df: pd.DataFrame, eps: float = 1e-9) -> pd.DataFrame:
    """압력 합, 차분, 좌우/상하 방향성 지표를 추가한다."""
    out = df.copy()
    channels = [col for col in FSR_COLUMNS if col in out.columns]
    pressure = out[channels].fillna(0)
    out["pressure_sum"] = pressure.sum(axis=1)
    out["pressure_sum_delta"] = out.groupby("session_id")["pressure_sum"].diff() if "session_id" in out.columns else out["pressure_sum"].diff()
    out["left_sum"] = out[[c for c in ["fsr2", "fsr5"] if c in out.columns]].fillna(0).sum(axis=1)
    out["right_sum"] = out[[c for c in ["fsr0", "fsr3"] if c in out.columns]].fillna(0).sum(axis=1)
    out["top_sum"] = out[[c for c in ["fsr0", "fsr1", "fsr2"] if c in out.columns]].fillna(0).sum(axis=1)
    out["bottom_sum"] = out[[c for c in ["fsr3", "fsr4", "fsr5"] if c in out.columns]].fillna(0).sum(axis=1)
    out["dir_lr"] = (out["right_sum"] - out["left_sum"]) / (out["right_sum"] + out["left_sum"] + eps)
    out["dir_tb"] = (out["top_sum"] - out["bottom_sum"]) / (out["top_sum"] + out["bottom_sum"] + eps)
    return out


def mark_empty(df: pd.DataFrame, theta_empty: float = 100) -> pd.DataFrame:
    """최대 압력이 theta_empty 미만이면 is_empty=True로 표시한다."""
    out = df.copy()
    channels = [col for col in FSR_COLUMNS if col in out.columns]
    out["is_empty"] = out[channels].fillna(0).max(axis=1) < theta_empty
    return out


def preprocess_pipeline(
    df: pd.DataFrame,
    user_id: str,
    dt: float = 2.0,
    tau_gap: float = 60.0,
    theta_empty: float = 100,
) -> pd.DataFrame:
    """클리핑, 리샘플링, 세션 분리, 파생변수, empty 표시를 순차 적용한다."""
    out = df.copy()
    if "user_id" not in out.columns:
        out["user_id"] = user_id
    steps = [
        ("clip_outliers", lambda frame: clip_outliers(frame)),
        ("resample_uniform", lambda frame: resample_uniform(frame, dt=dt, tau_gap=tau_gap)),
        ("split_sessions", lambda frame: split_sessions(frame, tau_gap=tau_gap)),
        ("add_pressure_derivatives", lambda frame: add_pressure_derivatives(frame)),
        ("mark_empty", lambda frame: mark_empty(frame, theta_empty=theta_empty)),
    ]
    for name, func in steps:
        out = func(out)
        missing = int(out.isna().sum().sum())
        print(f"[{name}] rows={len(out)}, missing={missing}")
    return out
