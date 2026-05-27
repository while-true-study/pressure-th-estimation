from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

SUBJECTS = ["user01", "user02", "user03"]
WINDOWS = [20, 30, 40]
VERSIONS = ["v5a", "v5b", "v5c", "v5d"]


def main() -> None:
    output_path = PROJECT_ROOT / "docs" / "feature_correlation_report.md"
    lines = ["# Feature Correlation Report", ""]
    for user_id in SUBJECTS:
        lines.append(f"## {user_id}")
        lines.append("")
        for window_seconds in WINDOWS:
            lines.extend(report_subject_window(user_id, window_seconds))
    output_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(output_path)


def report_subject_window(user_id: str, window_seconds: int) -> list[str]:
    lines = [f"### w{window_seconds}", ""]
    base_dir = PROJECT_ROOT / "data" / "processed" / user_id / f"w{window_seconds}"
    meta = pd.read_csv(base_dir / "meta.csv", low_memory=False)
    contact = pd.read_csv(base_dir / "contact_features.csv", low_memory=False)
    lines.append(f"- window_count: {len(meta)}")
    warnings: list[str] = []
    for version in VERSIONS:
        movement_path = base_dir / f"movement_features_{version}.csv"
        if not movement_path.exists():
            warnings.append(f"missing movement feature file for {version}")
            continue
        movement = pd.read_csv(movement_path, low_memory=False)
        merged = (
            movement.merge(contact, on="window_id", how="inner", suffixes=("_move", "_contact"))
            .merge(meta[["window_id", "temperature", "humidity"]], on="window_id", how="left")
        )
        if len(merged) != len(meta):
            warnings.append(f"{version} merged row count {len(merged)} != meta rows {len(meta)}")
        move_cols = [c for c in ["intensity", "variability", "event_frequency", "direction_change", "direction_amount", "movement_score", "comfort_score"] if c in merged.columns]
        excluded = {"window_id", "subject_id", "aux_subject_id", "user_id", "source_file", "log_id", "movement_version"}
        contact_cols = [c for c in contact.columns if c not in excluded and pd.api.types.is_numeric_dtype(contact[c])]
        corr = merged[move_cols + contact_cols + ["temperature", "humidity"]].corr(numeric_only=True)
        redundant = _redundant_pairs(corr, move_cols, contact_cols)
        move_nan_cols = [col for col in move_cols if merged[col].isna().any()]
        contact_nan_cols = [col for col in contact_cols if merged[col].isna().any()]
        env_corr = {
            env_col: {
                mcol: _safe_corr_value(corr, mcol, env_col)
                for mcol in move_cols
            }
            for env_col in ["temperature", "humidity"]
            if env_col in merged.columns
        }
        lines.append(
            f"- {version}: "
            f"redundancy={json.dumps(redundant, ensure_ascii=False)}, "
            f"movement_env_corr={json.dumps(env_corr, ensure_ascii=False)}, "
            f"nan_cols={json.dumps(sorted(move_nan_cols + contact_nan_cols), ensure_ascii=False)}"
        )
        if move_nan_cols or contact_nan_cols:
            warnings.append(f"{version} has NaN columns: {json.dumps(sorted(move_nan_cols + contact_nan_cols), ensure_ascii=False)}")
        if redundant:
            warnings.append(f"{version} high redundancy pairs: {json.dumps(redundant, ensure_ascii=False)}")
    if warnings:
        lines.append(f"- warnings: {json.dumps(warnings, ensure_ascii=False)}")
    lines.append("")
    return lines


def _safe_corr_value(corr: pd.DataFrame, left: str, right: str) -> float | None:
    if left not in corr.index or right not in corr.columns:
        return None
    value = corr.loc[left, right]
    if pd.isna(value):
        return None
    return float(value)


def _redundant_pairs(corr: pd.DataFrame, move_cols: list[str], contact_cols: list[str]) -> list[str]:
    redundant: list[str] = []
    for mcol in move_cols:
        for ccol in contact_cols:
            value = _safe_corr_value(corr, mcol, ccol)
            if value is not None and np.isfinite(value) and abs(value) > 0.9:
                redundant.append(f"{mcol}~{ccol}={value:.3f}")
    return redundant


if __name__ == "__main__":
    main()
