from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.analyze_baseline_runs import analyze_baseline_runs


def _make_analysis_fixture(root: Path) -> tuple[Path, Path, Path]:
    processed_root = root / "data" / "processed"
    run_root = root / "outputs" / "baseline_replication"
    raw_run = run_root / "tcn_raw_w40"
    fusion_run = run_root / "tcn_movement_fusion_v5d_w40"
    for run_dir in [raw_run, fusion_run]:
        run_dir.mkdir(parents=True, exist_ok=True)

    users = ["user01", "user02", "user03"]
    global_offset = 0
    split_indices = {"train": [], "val": [], "test": []}
    pred_rows_raw = []
    pred_rows_fusion = []
    for user_idx, user in enumerate(users):
        out_dir = processed_root / user / "w40"
        out_dir.mkdir(parents=True, exist_ok=True)
        pressure = np.full((3, 20, 6), fill_value=user_idx + 1, dtype=np.float32)
        np.savez_compressed(out_dir / "data.npz", pressure=pressure, temperature=np.array([20, 21, 22], dtype=np.float32), humidity=np.array([40, 50, 60], dtype=np.float32))
        source_names = [f"{user}_a.csv", f"{user}_b.csv", f"{user}_c.csv"]
        usage = "main_timeseries_approved" if user == "user01" else "pragmatic_sequence_allowed"
        meta = pd.DataFrame(
            {
                "window_id": [f"{user}_w0", f"{user}_w1", f"{user}_w2"],
                "session_id": [f"{user}_s0", f"{user}_s1", f"{user}_s2"],
                "user_id": [user] * 3,
                "subject_id": [user] * 3,
                "source_file": [f"data/raw/{user}/{name}" for name in source_names],
                "log_id": [Path(name).stem for name in source_names],
                "temperature": [20 + user_idx, 21 + user_idx, 22 + user_idx],
                "humidity": [40 + user_idx * 10, 50 + user_idx * 10, 60 + user_idx * 10],
                "window_seconds": [40, 40, 40],
                "dataset_usage": [usage] * 3,
                "reconstruction_quality": [pd.NA, "unknown_requires_manual_check", "unknown_requires_manual_check"],
                "timestamp_source": ["original_seconds" if user == "user01" else "reconstructed_from_minute"] * 3,
                "reconstruction_method": ["none" if user == "user01" else "minute_bucket_row_order_2s"] * 3,
            }
        )
        meta.to_csv(out_dir / "meta.csv", index=False)
        movement = pd.DataFrame(
            {
                "window_id": meta["window_id"],
                "subject_id": meta["subject_id"],
                "aux_subject_id": [pd.NA] * 3,
                "user_id": meta["user_id"],
                "source_file": meta["source_file"],
                "log_id": meta["log_id"],
                "intensity": [0.1, 0.2, 0.3],
                "variability": [0.2, 0.3, 0.4],
                "event_frequency": [0.1, 0.2, 0.3],
                "direction_change": [0.0, 0.1, 0.2],
                "direction_amount": [0.05, 0.06, 0.07],
                "norm_intensity": [0.1, 0.2, 0.3],
                "norm_variability": [0.2, 0.3, 0.4],
                "norm_event_frequency": [0.1, 0.2, 0.3],
                "norm_direction_change": [0.0, 0.1, 0.2],
                "norm_direction_amount": [0.05, 0.06, 0.07],
                "movement_score": [0.2, 0.3, 0.4],
                "comfort_score": [0.8, 0.7, 0.6],
            }
        )
        movement.to_csv(out_dir / "movement_features_v5d.csv", index=False)
        split_indices["train"].append(global_offset)
        split_indices["val"].append(global_offset + 1)
        split_indices["test"].append(global_offset + 2)
        pred_rows_raw.append(
            {
                "window_id": f"{user}_w2",
                "subject_id": user,
                "source_file": f"data/raw/{user}/{source_names[2]}",
                "log_id": Path(source_names[2]).stem,
                "target_temperature": 22 + user_idx,
                "target_humidity": 60 + user_idx * 10,
                "pred_temperature": 21.5 + user_idx,
                "pred_humidity": 55 + user_idx * 10,
            }
        )
        pred_rows_fusion.append(
            {
                "window_id": f"{user}_w2",
                "subject_id": user,
                "source_file": f"data/raw/{user}/{source_names[2]}",
                "log_id": Path(source_names[2]).stem,
                "target_temperature": 22 + user_idx,
                "target_humidity": 60 + user_idx * 10,
                "pred_temperature": 21.2 + user_idx,
                "pred_humidity": 56 + user_idx * 10,
            }
        )
        global_offset += 3

    split_payload = {
        "available": True,
        "is_loso": False,
        "warning": "User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.",
        "subjects": users,
        "excluded_files": [],
        "ratios": {"train": 0.69, "val": 0.152, "test": 0.158},
        "splits_by_window": {
            "w40": {
                "counts": {"train": 3, "val": 3, "test": 3},
                "subject_counts": {},
                "groups": {},
                "train_indices": split_indices["train"],
                "val_indices": split_indices["val"],
                "test_indices": split_indices["test"],
            }
        },
    }
    (processed_root / "baseline_replication_splits.json").write_text(json.dumps(split_payload), encoding="utf-8")
    pd.DataFrame(pred_rows_raw).to_csv(raw_run / "predictions_test.csv", index=False)
    pd.DataFrame(pred_rows_fusion).to_csv(fusion_run / "predictions_test.csv", index=False)
    pd.DataFrame({"epoch": [1, 2], "train_loss": [10.0, 9.0], "val_loss": [11.0, 10.5]}).to_csv(raw_run / "training_log.csv", index=False)
    pd.DataFrame({"epoch": [1, 2], "train_loss": [10.2, 9.3], "val_loss": [11.4, 10.9]}).to_csv(fusion_run / "training_log.csv", index=False)
    (raw_run / "metrics.json").write_text(json.dumps({"MAE_mean": 2.0, "RMSE_mean": 2.5, "window_seconds": 40}), encoding="utf-8")
    (fusion_run / "metrics.json").write_text(json.dumps({"MAE_mean": 2.2, "RMSE_mean": 2.6, "window_seconds": 40}), encoding="utf-8")
    return raw_run, fusion_run, processed_root / "baseline_replication_splits.json"


def test_analysis_script_generates_report(tmp_path: Path) -> None:
    raw_run, fusion_run, split_path = _make_analysis_fixture(tmp_path)
    result = analyze_baseline_runs(raw_run=raw_run, fusion_run=fusion_run, split_path=split_path, window_seconds=40)
    assert result["report_path"].exists()
    assert result["output_dir"].exists()
    text = result["report_path"].read_text(encoding="utf-8")
    assert "Executive Summary" in text
    assert "Macro-Subject Metrics" in text
    assert "Naive Baseline Comparison" in text
    assert "Normalization Audit" in text


def test_missing_prediction_file_fails_clearly(tmp_path: Path) -> None:
    raw_run, fusion_run, split_path = _make_analysis_fixture(tmp_path)
    (raw_run / "predictions_test.csv").unlink()
    try:
        analyze_baseline_runs(raw_run=raw_run, fusion_run=fusion_run, split_path=split_path, window_seconds=40)
    except FileNotFoundError as exc:
        assert "predictions_test.csv" in str(exc)
    else:
        raise AssertionError("Expected FileNotFoundError")
