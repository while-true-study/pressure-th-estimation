from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]

WINDOWS = [20, 30, 40]
CONFIG_NAMES = [
    "tcn_raw_targetnorm_subjectbalanced_sqrt.yaml",
    "tcn_movement_fusion_v5a_targetnorm_subjectbalanced_sqrt.yaml",
    "tcn_movement_fusion_v5b_targetnorm_subjectbalanced_sqrt.yaml",
    "tcn_movement_fusion_v5c_targetnorm_subjectbalanced_sqrt.yaml",
    "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt.yaml",
]
REUSE_MAP = {
    "tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_sqrt" / "tcn_raw_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
    "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm": PROJECT_ROOT / "outputs" / "baseline_replication_subjectbalanced_sqrt" / "tcn_movement_fusion_v5d_targetnorm_subjectbalanced_sqrt_w40_targetnorm",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run TCN alpha=0.5 baseline sweep.")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--output-root", default="outputs/tcn_baseline_sweep_alpha05")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--continue-on-error", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_root = PROJECT_ROOT / args.output_root
    output_root.mkdir(parents=True, exist_ok=True)
    device = resolve_device_arg(args.device)

    for config_name in CONFIG_NAMES:
        config_path = PROJECT_ROOT / "configs" / "baseline_replication" / config_name
        for window in WINDOWS:
            run_name = expected_run_name(config_path, window)
            output_dir = output_root / run_name
            metrics_path = output_dir / "metrics.json"
            if not args.force and metrics_path.exists():
                print(f"[skip] {run_name} already exists")
                continue
            if not args.force and seed_from_reuse(run_name, output_dir):
                print(f"[reuse] {run_name}")
                continue
            cmd = [
                sys.executable,
                str(PROJECT_ROOT / "scripts" / "train_baseline.py"),
                "--config",
                str(config_path),
                "--window",
                str(window),
                "--device",
                device,
                "--output-root",
                str(output_root),
            ]
            print("[run]", " ".join(cmd))
            result = subprocess.run(cmd, cwd=PROJECT_ROOT)
            if result.returncode != 0 and not args.continue_on_error:
                raise SystemExit(result.returncode)


def expected_run_name(config_path: Path, window: int) -> str:
    stem = config_path.stem
    return f"{stem}_w{window}_targetnorm"


def seed_from_reuse(run_name: str, output_dir: Path) -> bool:
    source = REUSE_MAP.get(run_name)
    if source is None or not (source / "metrics.json").exists():
        return False
    if output_dir.exists():
        shutil.rmtree(output_dir)
    shutil.copytree(source, output_dir)
    return True


def resolve_device_arg(device: str) -> str:
    if device == "cuda" and not torch.cuda.is_available():
        return "cpu"
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    return device


if __name__ == "__main__":
    main()
