from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PATTERNS = [
    "entropy",
    "cop_",
    "contact_",
    "top1_ratio",
    "top2_ratio",
]


def main() -> None:
    report = check_contact_feature_readiness()
    print(report["report_path"])


def check_contact_feature_readiness(
    processed_root: Path | None = None,
    report_path: Path | None = None,
) -> dict[str, Any]:
    processed_root = processed_root or (PROJECT_ROOT / "data" / "processed")
    report_path = report_path or (PROJECT_ROOT / "docs" / "contact_feature_readiness_report.md")
    rows = []
    blocking: list[str] = []
    for subject_id in ["user01", "user02", "user03"]:
        for window in [20, 30, 40]:
            rows.append(check_one(processed_root, subject_id, window))
    frame = pd.DataFrame(rows)
    for _, row in frame.iterrows():
        if not bool(row["exists"]):
            blocking.append(f"{row['subject_id']} w{row['window']}: missing contact_features.csv")
        elif not bool(row["row_match"]):
            blocking.append(f"{row['subject_id']} w{row['window']}: row count mismatch")
        elif int(row["nan_count"]) > 0 or int(row["inf_count"]) > 0:
            blocking.append(f"{row['subject_id']} w{row['window']}: NaN/inf detected")
        elif not bool(row["required_columns_ok"]):
            blocking.append(f"{row['subject_id']} w{row['window']}: missing required contact feature groups")
    report_path.write_text("\n".join(build_report(frame, blocking)).rstrip() + "\n", encoding="utf-8")
    return {"report_path": report_path, "frame": frame}


def check_one(processed_root: Path, subject_id: str, window: int) -> dict[str, Any]:
    out_dir = processed_root / subject_id / f"w{window}"
    meta_path = out_dir / "meta.csv"
    feature_path = out_dir / "contact_features.csv"
    if not feature_path.exists() or not meta_path.exists():
        return {
            "subject_id": subject_id,
            "window": window,
            "exists": False,
            "row_match": False,
            "nan_count": math.nan,
            "inf_count": math.nan,
            "required_columns_ok": False,
            "near_constant_features": "",
            "split_alignment_ok": False,
        }
    meta = pd.read_csv(meta_path, low_memory=False)
    features = pd.read_csv(feature_path, low_memory=False)
    numeric = features.select_dtypes(include=[np.number]).copy()
    nan_count = int(numeric.isna().sum().sum())
    inf_count = int(np.isinf(numeric.to_numpy(dtype=float, copy=False)).sum()) if not numeric.empty else 0
    required_columns_ok = all(any(pattern in col for col in features.columns) for pattern in REQUIRED_PATTERNS)
    near_constant = [col for col in numeric.columns if float(numeric[col].std(ddof=0)) < 1e-8]
    split_alignment_ok = "window_id" in features.columns and features["window_id"].astype(str).tolist() == meta["window_id"].astype(str).tolist()
    return {
        "subject_id": subject_id,
        "window": window,
        "exists": True,
        "row_match": len(meta) == len(features),
        "nan_count": nan_count,
        "inf_count": inf_count,
        "required_columns_ok": required_columns_ok,
        "near_constant_features": ",".join(near_constant),
        "split_alignment_ok": split_alignment_ok,
        "feature_columns": ",".join(features.columns),
    }


def build_report(frame: pd.DataFrame, blocking: list[str]) -> list[str]:
    lines = [
        "# Contact Feature Readiness Report",
        "",
        "## Summary",
        "",
        df_block(frame, "Per-subject/window readiness"),
        "",
        "## Blocking Issues",
        "",
    ]
    if blocking:
        lines.extend([f"- {item}" for item in blocking])
    else:
        lines.append("- No blocking issues detected for `user01/user02/user03` contact feature files.")
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- This script checks availability, row alignment with `meta.csv`, NaN/inf, required contact feature groups, near-constant features, and split-aligned `window_id` order.",
            "- No contact model training is run here.",
        ]
    )
    return lines


def df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


if __name__ == "__main__":
    main()
