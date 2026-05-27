from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.movement_features import (
    compute_movement_features_batch,
    movement_feature_output_name,
    save_movement_features,
)
from src.features.movement import movement_feature_versions

MAIN_SUBJECTS = ["user01", "user02", "user03"]
WINDOWS = [20, 30, 40]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build movement-derived features from processed window datasets.")
    parser.add_argument("--subjects", nargs="+", choices=[*MAIN_SUBJECTS, "all"], default=["all"])
    parser.add_argument("--windows", nargs="+", choices=["20", "30", "40", "all"], default=["all"])
    parser.add_argument("--versions", nargs="+", choices=[*movement_feature_versions(), "all"], default=["all"])
    parser.add_argument("--processed-root", default="data/processed")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    subjects = MAIN_SUBJECTS if "all" in args.subjects else list(dict.fromkeys(args.subjects))
    windows = WINDOWS if "all" in args.windows else [int(item) for item in args.windows]
    versions = list(movement_feature_versions()) if "all" in args.versions else list(dict.fromkeys(args.versions))
    processed_root = PROJECT_ROOT / args.processed_root

    for user_id in subjects:
        for window_seconds in windows:
            build_for_window(processed_root, user_id, window_seconds, versions)


def build_for_window(processed_root: Path, user_id: str, window_seconds: int, versions: list[str]) -> None:
    window_dir = processed_root / user_id / f"w{window_seconds}"
    meta_path = window_dir / "meta.csv"
    npz_path = window_dir / "data.npz"
    if not meta_path.exists() or not npz_path.exists():
        raise FileNotFoundError(f"Missing processed dataset for {user_id} w{window_seconds}: {window_dir}")

    meta = pd.read_csv(meta_path, low_memory=False)
    pressure = np.load(npz_path)["pressure"]
    for version in versions:
        features = compute_movement_features_batch(pressure, meta, user_id=user_id, version=version)
        if len(features) != len(meta):
            raise ValueError(f"Movement feature rows do not align with meta rows for {user_id} w{window_seconds} {version}")
        save_movement_features(features, window_dir / movement_feature_output_name(version))
        print(f"[movement] saved {window_dir / movement_feature_output_name(version)} rows={len(features)}", flush=True)


if __name__ == "__main__":
    main()
