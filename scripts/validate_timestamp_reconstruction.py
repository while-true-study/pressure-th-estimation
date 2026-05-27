from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loader import _iter_user_files, _read_csv_with_fallback
from src.data.timestamp_reconstruction import analyze_timestamp_reconstruction

SUBJECTS = ["user02", "user03"]
WINDOWS = [20, 30, 40]


def main() -> None:
    report_path = PROJECT_ROOT / "docs" / "timestamp_reconstruction_report.md"
    lines = ["# Timestamp Reconstruction Report", ""]
    lines.extend(_overview_section())
    lines.extend(_per_file_section())
    lines.extend(_window_acceptability_section())
    lines.extend(_subject_imbalance_section())
    report_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(report_path)


def analyze_csv_file(path: Path) -> dict[str, object]:
    frame = _read_csv_with_fallback(path)
    raw_ts = frame.iloc[:, 0] if not frame.empty else pd.Series([], dtype="string")
    analysis = analyze_timestamp_reconstruction(raw_ts)
    recommendation = _recommendation(analysis)
    return analysis | {"recommendation": recommendation}


def _overview_section() -> list[str]:
    lines = ["## Overview", ""]
    lines.append("- User02/User03 raw CSV files do not provide original second-level timestamps.")
    lines.append("- Any 2-second timeline used in preprocessing is reconstructed from row order within each minute bucket.")
    lines.append("- Reconstructed timestamps must be tracked as `timestamp_source=reconstructed_from_minute` and never treated as original sensor timestamps.")
    lines.append("")
    return lines


def _per_file_section() -> list[str]:
    lines = ["## Per-File Reconstruction Analysis", ""]
    for subject in SUBJECTS:
        lines.append(f"### {subject}")
        lines.append("")
        for path in _iter_user_files(PROJECT_ROOT / "data" / "raw" / subject):
            if path.suffix.lower() != ".csv":
                continue
            analysis = analyze_csv_file(path)
            lines.append(f"- `{path.relative_to(PROJECT_ROOT)}`: {json.dumps(analysis, ensure_ascii=False)}")
        lines.append("")
    return lines


def _window_acceptability_section() -> list[str]:
    lines = ["## Window Acceptability", ""]
    lines.append("- `safe_reconstruct_2s`: defensible for w20/w30/w40, but still document as reconstructed.")
    lines.append("- `usable_with_caution`: usable for exploratory baselines; keep session-level evaluation and report timestamp reconstruction caveat.")
    lines.append("- `exclude_from_main`: keep out of main experiments and LOSO model selection unless raw second-level timestamps are recovered.")
    lines.append("- `unknown_requires_manual_check`: do not use in main experiments until manually reviewed.")
    lines.append("")
    target = PROJECT_ROOT / "data" / "raw" / "user02" / "user2_20251008_log.csv"
    status = analyze_csv_file(target)
    lines.append("### user2_20251008_log.csv")
    lines.append("")
    lines.append(f"- status: `{status['recommendation']}`")
    lines.append(f"- analysis: {json.dumps(status, ensure_ascii=False)}")
    lines.append("- recommendation rationale: malformed/non-minute timestamp rows remain, reconstruction still produces duplicate or unstable behavior, and the file should be excluded from main experiments unless a cleaner export is recovered.")
    lines.append("")
    return lines


def _subject_imbalance_section() -> list[str]:
    lines = ["## Subject Imbalance For LOSO", ""]
    window_counts: dict[int, dict[str, int]] = {}
    for window_seconds in WINDOWS:
        counts: dict[str, int] = {}
        for subject in ["user01", "user02", "user03"]:
            meta = pd.read_csv(PROJECT_ROOT / "data" / "processed" / subject / f"w{window_seconds}" / "meta.csv", low_memory=False)
            counts[subject] = int(len(meta))
        window_counts[window_seconds] = counts
        largest = max(counts.values())
        smallest = min(counts.values())
        lines.append(f"### w{window_seconds}")
        lines.append("")
        lines.append(f"- per_subject_windows: {json.dumps(counts, ensure_ascii=False)}")
        lines.append(f"- imbalance_ratio_largest_to_smallest: {largest / max(smallest, 1):.3f}")
        lines.append("")

    split_path = PROJECT_ROOT / "data" / "processed" / "loso_splits.json"
    payload = json.loads(split_path.read_text(encoding="utf-8"))
    lines.append("### Main LOSO Folds")
    lines.append("")
    strict_payload = payload.get("strict_main_timeseries", {})
    pending_payload = payload.get("pending_loso_not_for_main_results", {})
    if strict_payload.get("available"):
        for fold in strict_payload.get("folds", []):
            lines.append(
                f"- strict test_subject=`{fold['test_subject']}` train_windows={len(fold['train_indices'])} test_windows={len(fold['test_indices'])}"
            )
    else:
        lines.append(f"- strict_main_timeseries: unavailable ({strict_payload.get('warning', 'n/a')})")
    for fold in pending_payload.get("folds", []):
        lines.append(
            f"- pending test_subject=`{fold['test_subject']}` train_windows={len(fold['train_indices'])} test_windows={len(fold['test_indices'])}"
        )
    lines.append("")
    lines.append("### Training Recommendation")
    lines.append("")
    lines.append("- Use a subject-balanced sampler or per-subject window cap in training because user01 dominates all window sizes.")
    lines.append("- Keep session-level evaluation and report per-subject metrics, not only pooled metrics.")
    lines.append("- If reconstructed files with `exclude_from_main` remain on disk, filter them out before model selection.")
    lines.append("")
    return lines


def _recommendation(analysis: dict[str, object]) -> str:
    quality = str(analysis["reconstruction_quality"])
    if quality == "exclude_from_main":
        return "exclude_from_main"
    if quality == "safe_reconstruct_2s":
        return "keep_for_main_with_reconstruction_flag"
    if quality == "usable_with_caution":
        return "keep_with_caution"
    return "manual_review_required"


if __name__ == "__main__":
    main()
