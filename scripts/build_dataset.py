from __future__ import annotations

import argparse
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.contact_features import compute_contact_features_batch, save_contact_features
from src.data.loader import load_user_data
from src.data.preprocessing import preprocess_pipeline
from src.data.splits import (
    add_subject_columns,
    auxiliary_split_summary,
    baseline_replication_split,
    pending_loso_not_for_main_results,
    pragmatic_sequence_loso_folds,
    save_splits,
    strict_main_timeseries_folds,
)
from src.data.windowing import (
    WindowingConfig,
    extract_windows,
    filter_windows,
    save_windowed_dataset,
    windows_to_arrays,
)

SUPPORTED_USERS = ["user01", "user02", "user03", "mrs_park"]
SUPPORTED_WINDOWS = [20, 30, 40]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build processed pressure-window datasets.")
    parser.add_argument("--subjects", nargs="+", choices=[*SUPPORTED_USERS, "all"])
    parser.add_argument("--user", choices=[*SUPPORTED_USERS, "all"])
    parser.add_argument("--windows", nargs="+", choices=["20", "30", "40", "all"])
    parser.add_argument("--window", choices=["20", "30", "40", "all"])
    parser.add_argument("--output-root", default="data/processed")
    parser.add_argument("--theta-empty", type=float, default=100)
    parser.add_argument("--tau-gap", type=float, default=60)
    parser.add_argument("--dt", type=float, default=2.0)
    return parser.parse_args()


def main() -> None:
    started = perf_counter()
    args = parse_args()
    users = _resolve_users(args)
    windows = _resolve_windows(args)
    output_root = Path(args.output_root)

    for user_id in users:
        build_user(user_id, windows, output_root, args)

    combined = collect_processed_meta(output_root)
    if not combined.empty:
        combined = add_subject_columns(combined)
        split_payload = {
            "strict_main_timeseries": strict_main_timeseries_folds(combined, subject_col="subject_id"),
            "pragmatic_sequence_loso": pragmatic_sequence_loso_folds(combined, subject_col="subject_id"),
            "pending_loso_not_for_main_results": pending_loso_not_for_main_results(combined, subject_col="subject_id"),
            "auxiliary": auxiliary_split_summary(combined),
        }
        save_splits(split_payload, output_root / "loso_splits.json")
        baseline_payload = baseline_replication_split(combined, subject_col="subject_id")
        save_splits(baseline_payload, output_root / "baseline_replication_splits.json")
        print(f"[build] saved split summary -> {output_root / 'loso_splits.json'}", flush=True)
        print(f"[build] saved baseline replication split -> {output_root / 'baseline_replication_splits.json'}", flush=True)
    print(f"[build] total_elapsed={perf_counter() - started:.2f}s", flush=True)


def _resolve_users(args: argparse.Namespace) -> list[str]:
    raw = args.subjects or ([args.user] if args.user else ["all"])
    if "all" in raw:
        return SUPPORTED_USERS
    return list(dict.fromkeys(raw))


def _resolve_windows(args: argparse.Namespace) -> list[int]:
    raw = args.windows or ([args.window] if args.window else ["all"])
    if "all" in raw:
        return SUPPORTED_WINDOWS
    return [int(item) for item in raw]


def build_user(user_id: str, windows: list[int], output_root: Path, args: argparse.Namespace) -> list[pd.DataFrame]:
    print(f"[build] loading {user_id}", flush=True)
    raw = load_user_data(user_id)
    print(f"[build] loaded {user_id}: rows={len(raw)}", flush=True)

    window_parts: dict[int, dict[str, list]] = {
        window_seconds: {"arrays": [], "meta": [], "features": [], "stats": []} for window_seconds in windows
    }

    for chunk_name, raw_chunk in iter_raw_chunks(raw, user_id):
        phase_started = perf_counter()
        print(f"[build] phase_start user={user_id} phase={chunk_name} raw_rows={len(raw_chunk)}", flush=True)
        processed = preprocess_pipeline(
            raw_chunk,
            user_id=user_id,
            dt=args.dt,
            tau_gap=args.tau_gap,
            theta_empty=args.theta_empty,
        )
        print(
            f"[build] phase_processed user={user_id} phase={chunk_name} rows={len(processed)} "
            f"elapsed={perf_counter() - phase_started:.2f}s",
            flush=True,
        )

        for window_seconds in windows:
            config = WindowingConfig(window_seconds=window_seconds, dt=args.dt)
            print(f"[build] window_start user={user_id} phase={chunk_name} w{window_seconds}", flush=True)
            windows_raw = extract_windows(processed, config, user_id=user_id)
            windows_kept, excluded = filter_windows(windows_raw, config)
            result = windows_to_arrays(windows_kept)
            arrays = result["arrays"]
            meta = result["meta"]
            meta["window_seconds"] = window_seconds
            meta["excluded_empty_ratio_high"] = excluded["empty_ratio_high"]
            meta["excluded_label_inconsistent"] = excluded["label_inconsistent"]
            meta["excluded_th_out_of_range"] = excluded["th_out_of_range"]
            meta = add_subject_columns(meta)
            features = compute_contact_features_batch(arrays["pressure"], user_id=user_id, threshold=args.theta_empty)

            window_parts[window_seconds]["arrays"].append(arrays)
            window_parts[window_seconds]["meta"].append(meta)
            window_parts[window_seconds]["features"].append(features)
            window_parts[window_seconds]["stats"].append(
                {
                    "phase": chunk_name,
                    "processed_rows": len(processed),
                    "raw_windows": len(windows_raw),
                    "kept_windows": len(windows_kept),
                    **excluded,
                }
            )
            print(
                f"[build] window_done user={user_id} phase={chunk_name} w{window_seconds} "
                f"raw_windows={len(windows_raw)} kept={len(windows_kept)} excluded={excluded}",
                flush=True,
            )

    saved_meta: list[pd.DataFrame] = []
    for window_seconds, parts in window_parts.items():
        arrays = concat_arrays(parts["arrays"])
        meta = pd.concat(parts["meta"], ignore_index=True) if parts["meta"] else pd.DataFrame()
        features = pd.concat(parts["features"], ignore_index=True) if parts["features"] else pd.DataFrame()
        out_dir = output_root / user_id / f"w{window_seconds}"
        save_windowed_dataset(arrays, meta, out_dir)
        save_contact_features(features, meta, out_dir / "contact_features.csv")
        saved_meta.append(meta)
        print_phase_summary(user_id, window_seconds, parts["stats"], meta)
        print(f"[build] saved {out_dir}: windows={len(meta)}", flush=True)
    return saved_meta


def iter_raw_chunks(raw: pd.DataFrame, user_id: str):
    if user_id == "user01" and "phase" in raw.columns:
        for phase, chunk in raw.groupby("phase", sort=True):
            yield str(phase), chunk.copy()
    else:
        yield "all", raw


def concat_arrays(array_parts: list[dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    if not array_parts:
        return {
            "pressure": np.empty((0, 0, 6), dtype="float32"),
            "temperature": np.empty((0,), dtype="float32"),
            "humidity": np.empty((0,), dtype="float32"),
        }
    return {
        "pressure": np.concatenate([part["pressure"] for part in array_parts], axis=0),
        "temperature": np.concatenate([part["temperature"] for part in array_parts], axis=0),
        "humidity": np.concatenate([part["humidity"] for part in array_parts], axis=0),
    }


def collect_processed_meta(output_root: Path) -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for user_id in SUPPORTED_USERS:
        for window_seconds in SUPPORTED_WINDOWS:
            meta_path = output_root / user_id / f"w{window_seconds}" / "meta.csv"
            if not meta_path.exists():
                continue
            frame = pd.read_csv(meta_path, low_memory=False)
            frame["window_seconds"] = frame.get("window_seconds", window_seconds)
            frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def print_phase_summary(user_id: str, window_seconds: int, stats: list[dict], meta: pd.DataFrame) -> None:
    stats_df = pd.DataFrame(stats)
    print(f"[summary] {user_id} w{window_seconds} phase stats", flush=True)
    print(stats_df.to_string(index=False), flush=True)
    if not meta.empty and "subject_id" in meta.columns:
        print(f"[summary] {user_id} w{window_seconds} main subject windows", flush=True)
        print(meta.groupby("subject_id").size().to_string(), flush=True)
    if not meta.empty and "aux_subject_id" in meta.columns:
        aux = meta.dropna(subset=["aux_subject_id"])
        if not aux.empty:
            print(f"[summary] {user_id} w{window_seconds} auxiliary subject windows", flush=True)
            print(aux.groupby("aux_subject_id").size().to_string(), flush=True)
    if not meta.empty and "phase" in meta.columns:
        print(f"[summary] {user_id} w{window_seconds} phase windows", flush=True)
        print(meta.groupby("phase").size().to_string(), flush=True)


if __name__ == "__main__":
    main()
