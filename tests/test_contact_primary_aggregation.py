from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from scripts.aggregate_contact_primary import build_comparisons, contact_label, improvement_pct


def test_contact_comparison_labels() -> None:
    assert round(improvement_pct(9.0, 10.0), 2) == 10.0
    assert contact_label(1.0, 1.0) == "accuracy_and_robustness_improvement"
    assert contact_label(-1.0, 1.0) == "robustness_oriented_improvement"
    assert contact_label(-1.0, -1.0) == "not_useful"


def test_contact_comparison_table() -> None:
    summary = pd.DataFrame(
        [
            {"condition": "raw", "MAE_mean": 6.0, "macro_MAE_mean": 7.0},
            {"condition": "raw_plus_movement_v5d", "MAE_mean": 5.5, "macro_MAE_mean": 6.5},
            {"condition": "raw_plus_contact", "MAE_mean": 5.8, "macro_MAE_mean": 6.8},
            {"condition": "raw_plus_movement_contact_v5d", "MAE_mean": 5.3, "macro_MAE_mean": 6.2},
        ]
    )
    comparison = build_comparisons(summary)
    assert len(comparison) == 4
    key = comparison.loc[comparison["comparison"].eq("Raw + Movement + Contact vs Raw + Movement")].iloc[0]
    assert key["micro_improvement_pct"] > 0
    assert key["macro_improvement_pct"] > 0
