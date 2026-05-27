from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.training.train import train_baseline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a baseline replication model.")
    parser.add_argument("--config", required=True)
    parser.add_argument("--window", required=True, type=int, choices=[20, 30, 40])
    parser.add_argument("--processed-root", default="data/processed")
    parser.add_argument("--output-root", default="outputs/baseline_replication")
    parser.add_argument("--max-epochs", type=int)
    parser.add_argument("--limit-batches", type=int)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--device")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    max_epochs = args.max_epochs
    limit_batches = args.limit_batches
    if args.dry_run:
        max_epochs = max_epochs or 1
        limit_batches = limit_batches or 2
    artifacts = train_baseline(
        config_path=args.config,
        window_seconds=args.window,
        processed_root=args.processed_root,
        output_root=args.output_root,
        max_epochs_override=max_epochs,
        limit_batches=limit_batches,
        device=args.device,
    )
    print(json.dumps(artifacts.metrics, indent=2))
    print(artifacts.output_dir)


if __name__ == "__main__":
    main()
