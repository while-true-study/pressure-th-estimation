from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.splits import BASELINE_REPLICATION_RATIOS, SENIOR_PAPER_COUNTS

RAW_USERS = ["user01", "user02", "user03"]
WINDOWS = [20, 30, 40]


def main() -> None:
    processed_root = PROJECT_ROOT / "data" / "processed"
    split_path = processed_root / "baseline_replication_splits.json"
    payload = json.loads(split_path.read_text(encoding="utf-8"))
    output_path = PROJECT_ROOT / "docs" / "baseline_replication_policy.md"
    output_path.write_text("\n".join(build_report(payload, processed_root)).rstrip() + "\n", encoding="utf-8")
    print(output_path)


def build_report(payload: dict[str, object], processed_root: Path) -> list[str]:
    lines = ["# Baseline Replication Policy", ""]
    lines.extend(_policy_summary(payload))
    lines.extend(_count_summary(payload))
    lines.extend(_difference_analysis(payload))
    return lines


def _policy_summary(payload: dict[str, object]) -> list[str]:
    excluded = payload.get("excluded_files", [])
    lines = [
        "## Split Mode",
        "",
        "- `baseline_replication_split` is a grouped train/val/test split, not LOSO.",
        "- It uses pragmatic-eligible data from `user01`, `user02`, and `user03`.",
        "- It differs from `pragmatic_sequence_loso` because the split unit is log/session group rather than subject hold-out.",
        f"- Included subjects: {json.dumps(payload.get('subjects', []), ensure_ascii=False)}",
        f"- Excluded files: {json.dumps(excluded, ensure_ascii=False)}",
        f"- Target ratios: {json.dumps(BASELINE_REPLICATION_RATIOS, ensure_ascii=False)}",
        f"- Warning: {payload.get('warning')}",
        "",
        "## Interpretation",
        "",
        "- `user01` windows retain real-time interpretation.",
        "- `user02` and `user03` windows must be described as fixed-length pressure sequence windows or nominal windows.",
        "- This split is intended to mirror the senior paper's grouped train/val/test workflow, not to replace strict time-series validation.",
        "",
    ]
    return lines


def _count_summary(payload: dict[str, object]) -> list[str]:
    lines = ["## Window Counts", ""]
    for window_key in [f"w{window}" for window in WINDOWS]:
        block = payload.get("splits_by_window", {}).get(window_key, {})
        counts = block.get("counts", {})
        lines.append(f"### {window_key}")
        lines.append("")
        lines.append(f"- Current counts: {json.dumps(counts, ensure_ascii=False)}")
        lines.append(f"- Senior paper counts: {json.dumps(block.get('senior_paper_counts', {}), ensure_ascii=False)}")
        lines.append(f"- Current subject counts: {json.dumps(block.get('subject_counts', {}), ensure_ascii=False)}")
        lines.append(f"- Current group counts: {json.dumps(block.get('groups', {}), ensure_ascii=False)}")
        lines.append("")
    return lines


def _difference_analysis(payload: dict[str, object]) -> list[str]:
    lines = ["## Senior Paper Comparison", ""]
    for window in WINDOWS:
        window_key = f"w{window}"
        block = payload.get("splits_by_window", {}).get(window_key, {})
        current = block.get("counts", {})
        ratio_diff = block.get("ratio_difference", {})
        lines.append(f"### {window_key}")
        lines.append("")
        for split_name in ["train", "val", "test"]:
            current_count = int(current.get(split_name, 0))
            senior_count = int(SENIOR_PAPER_COUNTS[window][split_name])
            diff_ratio = ratio_diff.get(split_name)
            if diff_ratio is None:
                lines.append(f"- `{split_name}`: current={current_count}, senior={senior_count}, ratio_diff=n/a")
            else:
                lines.append(f"- `{split_name}`: current={current_count}, senior={senior_count}, ratio_diff={diff_ratio:.3f}")
        lines.append("- Likely causes of difference:")
        lines.append("- excluded User02/User03 files under the conservative timestamp policy")
        lines.append("- current preprocessing and filtering may differ from the senior pipeline")
        lines.append("- augmentation groups (`raw/aug1/aug2`) are not currently present in this repository build")
        lines.append("- timestamp-limited pragmatic policy prevents treating User02/User03 as true real-time windows")
        lines.append("")
    return lines


if __name__ == "__main__":
    main()
