from __future__ import annotations

import gc
import sys
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.contact_features import compute_contact_features_batch
from src.data.loader import load_user_data
from src.data.preprocessing import (
    add_pressure_derivatives,
    clip_outliers,
    mark_empty,
    resample_uniform,
    split_sessions,
)
from src.data.windowing import WindowingConfig, extract_windows, filter_windows, windows_to_arrays


@contextmanager
def timed(name: str):
    start = perf_counter()
    print(f"[profile] START {name}", flush=True)
    yield
    elapsed = perf_counter() - start
    print(f"[profile] END {name}: {elapsed:.2f}s", flush=True)


def mem_mb(df: pd.DataFrame) -> float:
    return df.memory_usage(deep=True).sum() / 1024 / 1024


def main() -> None:
    timings: dict[str, float] = {}

    start = perf_counter()
    print("[profile] load_user_data(user01)", flush=True)
    raw = load_user_data("user01")
    timings["load_user_data"] = perf_counter() - start
    print(f"[profile] raw rows={len(raw):,}, memory={mem_mb(raw):.1f} MB", flush=True)

    phase_mask = raw["phase"].astype(str).str.contains("post_surgery_recov", na=False)
    phase = raw.loc[phase_mask].copy()
    print(f"[profile] phase_4 rows={len(phase):,}, memory={mem_mb(phase):.1f} MB", flush=True)

    steps = [
        ("clip_outliers", lambda frame: clip_outliers(frame)),
        ("resample_uniform", lambda frame: resample_uniform(frame, dt=2.0, tau_gap=60.0)),
        ("split_sessions", lambda frame: split_sessions(frame, tau_gap=60.0)),
        ("add_pressure_derivatives", lambda frame: add_pressure_derivatives(frame)),
        ("mark_empty", lambda frame: mark_empty(frame, theta_empty=100)),
    ]
    processed = phase
    for name, func in steps:
        start = perf_counter()
        print(f"[profile] START {name}", flush=True)
        processed = func(processed)
        timings[name] = perf_counter() - start
        print(
            f"[profile] END {name}: {timings[name]:.2f}s, rows={len(processed):,}, memory={mem_mb(processed):.1f} MB",
            flush=True,
        )
        gc.collect()

    config = WindowingConfig(window_seconds=20, dt=2.0)
    start = perf_counter()
    print("[profile] START extract_windows(w20)", flush=True)
    windows_raw = extract_windows(processed, config, user_id="user01")
    timings["extract_windows"] = perf_counter() - start
    print(f"[profile] END extract_windows: {timings['extract_windows']:.2f}s, windows={len(windows_raw):,}", flush=True)

    start = perf_counter()
    print("[profile] START filter_windows", flush=True)
    windows_kept, excluded = filter_windows(windows_raw, config)
    timings["filter_windows"] = perf_counter() - start
    print(
        f"[profile] END filter_windows: {timings['filter_windows']:.2f}s, kept={len(windows_kept):,}, excluded={excluded}",
        flush=True,
    )

    start = perf_counter()
    print("[profile] START windows_to_arrays", flush=True)
    arrays = windows_to_arrays(windows_kept)["arrays"]
    timings["windows_to_arrays"] = perf_counter() - start
    print(
        f"[profile] END windows_to_arrays: {timings['windows_to_arrays']:.2f}s, pressure_shape={arrays['pressure'].shape}",
        flush=True,
    )

    start = perf_counter()
    print("[profile] START compute_contact_features_batch", flush=True)
    _ = compute_contact_features_batch(arrays["pressure"], user_id="user01", threshold=100)
    timings["compute_contact_features_batch"] = perf_counter() - start
    print(f"[profile] END compute_contact_features_batch: {timings['compute_contact_features_batch']:.2f}s", flush=True)

    print("[profile] SUMMARY", flush=True)
    for key, value in sorted(timings.items(), key=lambda item: item[1], reverse=True):
        print(f"[profile] {key}: {value:.2f}s", flush=True)


if __name__ == "__main__":
    main()
