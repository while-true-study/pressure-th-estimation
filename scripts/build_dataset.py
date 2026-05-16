from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.contact_features import compute_contact_features_batch, save_contact_features
from src.data.loader import load_user_data
from src.data.preprocessing import preprocess_pipeline
from src.data.splits import add_subject_id, loso_folds, save_splits
from src.data.windowing import (
    WindowingConfig,
    extract_windows,
    filter_windows,
    save_windowed_dataset,
    windows_to_arrays,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build processed pressure-window datasets.")
    parser.add_argument("--user", choices=["user01", "mrs_park", "all"], required=True)
    parser.add_argument("--window", choices=["20", "30", "40", "all"], default="all")
    parser.add_argument("--output-root", default="data/processed")
    parser.add_argument("--theta-empty", type=float, default=100)
    parser.add_argument("--tau-gap", type=float, default=60)
    parser.add_argument("--dt", type=float, default=2.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    users = ["user01", "mrs_park"] if args.user == "all" else [args.user]
    windows = [20, 30, 40] if args.window == "all" else [int(args.window)]
    output_root = Path(args.output_root)
    all_meta: list[pd.DataFrame] = []

    for user_id in users:
        print(f"[build] loading {user_id}")
        raw = load_user_data(user_id)
        processed = preprocess_pipeline(
            raw,
            user_id=user_id,
            dt=args.dt,
            tau_gap=args.tau_gap,
            theta_empty=args.theta_empty,
        )
        print(f"[build] processed {user_id}: rows={len(processed)}")
        for window_seconds in windows:
            print(f"[build] {user_id} w{window_seconds}")
            config = WindowingConfig(window_seconds=window_seconds, dt=args.dt)
            windows_raw = extract_windows(processed, config, user_id=user_id)
            windows_kept, excluded = filter_windows(windows_raw, config)
            result = windows_to_arrays(windows_kept)
            arrays = result["arrays"]
            meta = result["meta"]
            meta["window_seconds"] = window_seconds
            meta["excluded_empty_ratio_high"] = excluded["empty_ratio_high"]
            meta["excluded_label_inconsistent"] = excluded["label_inconsistent"]
            meta = add_subject_id(meta)
            out_dir = output_root / user_id / f"w{window_seconds}"
            save_windowed_dataset(arrays, meta, out_dir)
            features = compute_contact_features_batch(arrays["pressure"], user_id=user_id, threshold=args.theta_empty)
            save_contact_features(features, meta, out_dir / "contact_features.csv")
            print(f"[build] saved {out_dir}: windows={len(meta)}, excluded={excluded}")
            all_meta.append(meta)

    if all_meta:
        combined = pd.concat(all_meta, ignore_index=True)
        folds = loso_folds(combined)
        save_splits(folds, output_root / "loso_splits.json")
        print(f"[build] saved LOSO folds: {len(folds)} -> {output_root / 'loso_splits.json'}")


if __name__ == "__main__":
    main()
