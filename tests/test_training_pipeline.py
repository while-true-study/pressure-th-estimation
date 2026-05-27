from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from src.eval.metrics import improvement_pct, macro_subject_metrics, regression_metrics
from src.models.fusion import MovementFusionRegressor, RawContactFusionRegressor, RawMovementContactFusionRegressor
from src.models.tcn import TCNRegressor
from src.training.dataset import ProcessedWindowDataset, load_baseline_split_payload
from src.training.train import FeatureScaler, TargetScaler, build_dataloader_config, build_sampling_plan, data_loader_kwargs, load_config, subject_balanced_weights, train_baseline


def _make_processed_fixture(root: Path, include_movement: bool = True) -> None:
    processed_root = root / "data" / "processed"
    users = ["user01", "user02", "user03"]
    global_offset = 0
    split_indices = {"train": [], "val": [], "test": []}
    for user_idx, user in enumerate(users):
        out_dir = processed_root / user / "w20"
        out_dir.mkdir(parents=True, exist_ok=True)
        pressure = np.full((2, 10, 6), fill_value=user_idx + 1, dtype=np.float32)
        temperature = np.array([24.0 + user_idx, 24.5 + user_idx], dtype=np.float32)
        humidity = np.array([55.0 + user_idx, 56.0 + user_idx], dtype=np.float32)
        np.savez_compressed(out_dir / "data.npz", pressure=pressure, temperature=temperature, humidity=humidity)
        meta = pd.DataFrame(
            {
                "window_id": [f"{user}_w0", f"{user}_w1"],
                "session_id": [f"{user}_s0", f"{user}_s1"],
                "user_id": [user, user],
                "source_file": [f"data/raw/{user}/{user}_log_a.csv", f"data/raw/{user}/{user}_log_b.csv"],
                "log_id": [f"{user}_log_a", f"{user}_log_b"],
                "temperature": temperature,
                "humidity": humidity,
                "window_seconds": [20, 20],
                "subject_id": [user, user],
                "dataset_usage": [
                    "main_timeseries_approved" if user == "user01" else "pragmatic_sequence_allowed",
                    "main_timeseries_approved" if user == "user01" else "pragmatic_sequence_allowed",
                ],
                "reconstruction_quality": [pd.NA, pd.NA],
                "experiment_mode_eligible": [
                    "strict_main_timeseries,pragmatic_sequence_loso" if user == "user01" else "pragmatic_sequence_loso",
                    "strict_main_timeseries,pragmatic_sequence_loso" if user == "user01" else "pragmatic_sequence_loso",
                ],
                "exclusion_reason": [pd.NA, pd.NA],
            }
        )
        meta.to_csv(out_dir / "meta.csv", index=False)
        if include_movement:
            movement = pd.DataFrame(
                {
                    "window_id": meta["window_id"],
                    "subject_id": meta["subject_id"],
                    "aux_subject_id": [pd.NA, pd.NA],
                    "user_id": meta["user_id"],
                    "source_file": meta["source_file"],
                    "log_id": meta["log_id"],
                    "total_pressure_mean": [1.0, 1.1],
                    "total_pressure_std": [0.1, 0.1],
                    "intensity": [0.2, 0.3],
                    "variability": [0.3, 0.4],
                    "event_frequency": [0.1, 0.2],
                    "direction_change": [0.2, 0.1],
                    "direction_amount": [0.4, 0.5],
                    "norm_intensity": [0.2, 0.3],
                    "norm_variability": [0.3, 0.4],
                    "norm_event_frequency": [0.1, 0.2],
                    "norm_direction_change": [0.2, 0.1],
                    "norm_direction_amount": [0.4, 0.5],
                    "robust_event_threshold": [0.1, 0.1],
                    "movement_version": ["v5d", "v5d"],
                    "movement_score": [0.5, 0.6],
                    "comfort_score": [0.7, 0.8],
                }
            )
            movement.to_csv(out_dir / "movement_features_v5d.csv", index=False)
        contact = pd.DataFrame(
            {
                "window_id": meta["window_id"],
                "normalized_entropy_mean": [0.1 + user_idx, 0.2 + user_idx],
                "normalized_entropy_std": [0.01, 0.02],
                "cop_x_mean": [0.3 + user_idx, 0.4 + user_idx],
                "cop_y_mean": [0.5 + user_idx, 0.6 + user_idx],
                "cop_path_length": [0.7, 0.8],
                "contact_area_std": [0.2, 0.3],
                "contact_area_max": [2.0, 3.0],
                "contact_ratio_mean": [0.4, 0.5],
                "top1_ratio_mean": [0.6, 0.7],
                "top2_ratio_mean": [0.8, 0.9],
            }
        )
        contact.to_csv(out_dir / "contact_features.csv", index=False)

        split_indices["train"].append(global_offset)
        split_indices["val"].append(global_offset + 1 if user != "user03" else global_offset)
        split_indices["test"].append(global_offset + 1)
        global_offset += 2

    split_payload = {
        "available": True,
        "is_loso": False,
        "warning": "User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.",
        "subjects": users,
        "excluded_files": [],
        "ratios": {"train": 0.69, "val": 0.152, "test": 0.158},
        "splits_by_window": {
            "w20": {
                "counts": {name: len(indices) for name, indices in split_indices.items()},
                "subject_counts": {},
                "groups": {},
                "train_indices": split_indices["train"],
                "val_indices": split_indices["val"],
                "test_indices": split_indices["test"],
            }
        },
    }
    (processed_root / "baseline_replication_splits.json").write_text(json.dumps(split_payload), encoding="utf-8")


def test_dataset_length_and_raw_shape(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    assert len(dataset) == 3
    sample = dataset[0]
    assert tuple(sample["raw"].shape) == (6, 10)
    assert tuple(sample["target"].shape) == (2,)


def test_movement_feature_alignment_and_vector_shape(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="test",
        window_seconds=20,
        feature_type="raw_plus_movement",
        movement_version="v5d",
    )
    sample = dataset[0]
    assert tuple(sample["movement"].shape) == (12,)
    assert "source_file" in sample["metadata"]


def test_raw_plus_contact_dataset_loads(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_plus_contact",
    )
    sample = dataset[0]
    assert tuple(sample["raw"].shape) == (6, 10)
    assert sample["contact"].numel() == len(dataset.contact_feature_columns)


def test_raw_plus_movement_plus_contact_dataset_loads(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_plus_movement_plus_contact",
        movement_version="v5d",
    )
    sample = dataset[0]
    assert tuple(sample["movement"].shape) == (12,)
    assert sample["contact"].numel() == len(dataset.contact_feature_columns)


def test_contact_feature_row_count_mismatch_fails(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    path = tmp_path / "data" / "processed" / "user01" / "w20" / "contact_features.csv"
    contact = pd.read_csv(path)
    contact.iloc[:1].to_csv(path, index=False)
    try:
        ProcessedWindowDataset.from_split(
            processed_root=tmp_path / "data" / "processed",
            split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
            split_name="train",
            window_seconds=20,
            feature_type="raw_plus_contact",
        )
    except ValueError as exc:
        assert "Contact feature length mismatch" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_missing_movement_file_raises_clear_error(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path, include_movement=False)
    try:
        ProcessedWindowDataset.from_split(
            processed_root=tmp_path / "data" / "processed",
            split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
            split_name="train",
            window_seconds=20,
            feature_type="raw_plus_movement",
            movement_version="v5d",
        )
    except FileNotFoundError as exc:
        assert "movement_features_v5d.csv" in str(exc)
    else:
        raise AssertionError("Expected FileNotFoundError")


def test_split_payload_loads(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    payload = load_baseline_split_payload(tmp_path / "data" / "processed" / "baseline_replication_splits.json")
    assert payload["is_loso"] is False


def test_tcn_forward_and_backward() -> None:
    model = TCNRegressor()
    x = torch.randn(4, 6, 10)
    y = model(x)
    assert tuple(y.shape) == (4, 2)
    loss = torch.nn.functional.mse_loss(y, torch.randn(4, 2))
    loss.backward()


def test_fusion_forward_and_backward() -> None:
    model = MovementFusionRegressor(movement_dim=12)
    y = model(torch.randn(4, 6, 10), torch.randn(4, 12))
    assert tuple(y.shape) == (4, 2)
    loss = torch.nn.functional.mse_loss(y, torch.randn(4, 2))
    loss.backward()


def test_contact_fusion_forward_and_backward() -> None:
    model = RawContactFusionRegressor(contact_dim=10)
    y = model(torch.randn(4, 6, 10), torch.randn(4, 10))
    assert tuple(y.shape) == (4, 2)
    loss = torch.nn.functional.mse_loss(y, torch.randn(4, 2))
    loss.backward()


def test_movement_contact_fusion_forward_and_backward() -> None:
    model = RawMovementContactFusionRegressor(movement_dim=12, contact_dim=10)
    y = model(torch.randn(4, 6, 10), torch.randn(4, 12), torch.randn(4, 10))
    assert tuple(y.shape) == (4, 2)
    loss = torch.nn.functional.mse_loss(y, torch.randn(4, 2))
    loss.backward()


def test_regression_metrics() -> None:
    y_true = np.array([[1.0, 2.0], [3.0, 4.0]])
    y_pred = np.array([[2.0, 2.0], [1.0, 8.0]])
    metrics = regression_metrics(y_true, y_pred)
    assert metrics["MAE_T"] == 1.5
    assert metrics["MAE_H"] == 2.0
    assert round(improvement_pct(8.0, 10.0), 3) == 20.0


def test_macro_subject_metrics() -> None:
    y_true = np.array([[1.0, 2.0], [3.0, 4.0], [10.0, 20.0], [14.0, 24.0]])
    y_pred = np.array([[2.0, 1.0], [1.0, 8.0], [12.0, 18.0], [12.0, 20.0]])
    subjects = ["a", "a", "b", "b"]
    metrics = macro_subject_metrics(y_true, y_pred, subjects)
    assert metrics["macro_MAE_T"] == 1.75
    assert metrics["macro_MAE_H"] == 2.75
    assert metrics["macro_MAE_mean"] == 2.25


def test_target_scaler_fit_transform_inverse() -> None:
    targets = np.array([[20.0, 40.0], [22.0, 44.0], [24.0, 48.0]], dtype=np.float32)
    scaler = TargetScaler.fit(targets)
    transformed = scaler.transform(targets)
    np.testing.assert_allclose(transformed.mean(axis=0), np.zeros(2), atol=1e-6)
    np.testing.assert_allclose(transformed.std(axis=0), np.ones(2), atol=1e-6)
    restored = scaler.inverse_transform(transformed)
    np.testing.assert_allclose(restored, targets, atol=1e-6)


def test_dataloader_config_handles_worker_modes() -> None:
    zero = build_dataloader_config(
        {"num_workers": 0, "pin_memory": True, "persistent_workers": True, "prefetch_factor": 4},
        "cuda",
    )
    assert zero["num_workers"] == 0
    assert zero["requested_num_workers"] == 0
    assert zero["pin_memory"] is True
    assert zero["persistent_workers"] is False
    assert zero["prefetch_factor"] is None
    assert data_loader_kwargs(zero) == {"num_workers": 0, "pin_memory": True}
    workers = build_dataloader_config(
        {"num_workers": 2, "pin_memory": True, "persistent_workers": True, "prefetch_factor": 2},
        "cpu",
    )
    assert workers["pin_memory"] is False
    assert data_loader_kwargs(workers) == {
        "num_workers": 2,
        "pin_memory": False,
        "persistent_workers": True,
        "prefetch_factor": 2,
    }


def test_contact_feature_scaler_fits_on_train_only(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    train_ds = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_plus_contact",
    )
    val_ds = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="val",
        window_seconds=20,
        feature_type="raw_plus_contact",
    )
    scaler = FeatureScaler.fit(train_ds.contact_array())
    train_ds.set_feature_scalers(contact_scaler=scaler)
    val_ds.set_feature_scalers(contact_scaler=scaler)
    np.testing.assert_allclose(scaler.transform(train_ds.contact_array()).mean(axis=0), np.zeros(len(train_ds.contact_feature_columns)), atol=1e-6)
    assert not np.allclose(scaler.transform(val_ds.contact_array()).mean(axis=0), 0.0)


def test_config_load_and_dry_run_training(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    config_path = tmp_path / "tcn_raw.yaml"
    config_path.write_text(
        "\n".join(
            [
                "experiment_name: tcn_raw",
                "experiment_mode: baseline_replication_split",
                "subjects: [user01, user02, user03]",
                "feature_type: raw_only",
                "movement_version: null",
                "target_normalization: true",
                "model:",
                "  family: tcn",
                "  dropout: 0.2",
                "training:",
                "  optimizer: Adam",
                "  lr: 0.001",
                "  batch_size: 2",
                "  max_epochs: 2",
                "  early_stopping_patience: 2",
                "  scheduler: ReduceLROnPlateau",
            ]
        ),
        encoding="utf-8",
    )
    cfg = load_config(config_path)
    assert cfg["feature_type"] == "raw_only"
    assert cfg["target_normalization"] is True
    artifacts = train_baseline(
        config_path=config_path,
        window_seconds=20,
        processed_root=tmp_path / "data" / "processed",
        output_root=tmp_path / "outputs",
        max_epochs_override=1,
        limit_batches=1,
        device="cpu",
    )
    assert (artifacts.output_dir / "best_model.pt").exists()
    startup_info = json.loads((artifacts.output_dir / "startup_info.json").read_text(encoding="utf-8"))
    assert startup_info["run_name"] == artifacts.output_dir.name
    assert startup_info["window"] == 20
    assert startup_info["device_requested"] == "cpu"
    assert startup_info["device_resolved"] == "cpu"
    assert startup_info["feature_type"] == "raw_only"
    assert (artifacts.output_dir / "metrics.json").exists()
    assert (artifacts.output_dir / "target_scaler.json").exists()
    training_log = pd.read_csv(artifacts.output_dir / "training_log.csv")
    assert {"val_MAE_T", "val_MAE_H", "val_MAE_mean", "val_macro_MAE_T", "val_macro_MAE_H", "val_macro_MAE_mean"}.issubset(training_log.columns)
    predictions = pd.read_csv(artifacts.output_dir / "predictions_test.csv")
    assert {"y_true_T", "y_true_H", "y_pred_T", "y_pred_H"}.issubset(predictions.columns)


def test_target_normalization_false_preserves_old_behavior(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    config_path = tmp_path / "tcn_raw_false.yaml"
    config_path.write_text(
        "\n".join(
            [
                "experiment_name: tcn_raw",
                "experiment_mode: baseline_replication_split",
                "subjects: [user01, user02, user03]",
                "feature_type: raw_only",
                "movement_version: null",
                "target_normalization: false",
                "model:",
                "  family: tcn",
                "  dropout: 0.2",
                "training:",
                "  optimizer: Adam",
                "  lr: 0.001",
                "  batch_size: 2",
                "  max_epochs: 1",
                "  early_stopping_patience: 1",
                "  scheduler: ReduceLROnPlateau",
            ]
        ),
        encoding="utf-8",
    )
    artifacts = train_baseline(
        config_path=config_path,
        window_seconds=20,
        processed_root=tmp_path / "data" / "processed",
        output_root=tmp_path / "outputs",
        max_epochs_override=1,
        limit_batches=1,
        device="cpu",
    )
    assert not (artifacts.output_dir / "target_scaler.json").exists()


def test_subject_balanced_sampler_assigns_inverse_frequency_weights(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    extra_meta = dataset.records[0].meta.copy()
    extra_meta["window_id"] = "user01_extra"
    dataset.records.append(
        type(dataset.records[0])(
            global_index=999,
            local_index=0,
            user_id="user01",
            window_seconds=20,
            processed_dir=dataset.records[0].processed_dir,
            meta=extra_meta,
        )
    )
    counts, sample_weights, subject_weights = subject_balanced_weights(dataset, alpha=1.0)
    assert counts == {"user01": 2, "user02": 1, "user03": 1}
    assert subject_weights["user01"] == 0.5
    assert subject_weights["user02"] == 1.0
    assert subject_weights["user03"] == 1.0
    assert sample_weights == [0.5, 1.0, 1.0, 0.5]


def test_subject_balanced_sampler_alpha_zero_produces_uniform_weights(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    counts, sample_weights, subject_weights = subject_balanced_weights(dataset, alpha=0.0)
    assert counts == {"user01": 1, "user02": 1, "user03": 1}
    assert subject_weights == {"user01": 1.0, "user02": 1.0, "user03": 1.0}
    assert sample_weights == [1.0, 1.0, 1.0]


def test_subject_balanced_sampler_alpha_half_produces_sqrt_inverse_weights(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    first = dataset.records[0]
    dataset.records.append(
        type(first)(global_index=999, local_index=0, user_id="user01", window_seconds=20, processed_dir=first.processed_dir, meta={**first.meta, "window_id": "u01_extra"})
    )
    counts, sample_weights, subject_weights = subject_balanced_weights(dataset, alpha=0.5)
    assert counts == {"user01": 2, "user02": 1, "user03": 1}
    assert np.isclose(subject_weights["user01"], 1 / np.sqrt(2))
    assert np.isclose(subject_weights["user02"], 1.0)
    assert np.isclose(subject_weights["user03"], 1.0)
    assert np.isclose(sample_weights[0], 1 / np.sqrt(2))
    assert np.isclose(sample_weights[-1], 1 / np.sqrt(2))


def test_subject_balanced_sampler_expected_proportions_are_balanced(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    first = dataset.records[0]
    second = dataset.records[1]
    dataset.records.append(
        type(first)(global_index=997, local_index=0, user_id="user01", window_seconds=20, processed_dir=first.processed_dir, meta={**first.meta, "window_id": "u01_x1"})
    )
    dataset.records.append(
        type(first)(global_index=998, local_index=0, user_id="user01", window_seconds=20, processed_dir=first.processed_dir, meta={**first.meta, "window_id": "u01_x2"})
    )
    dataset.records.append(
        type(second)(global_index=999, local_index=1, user_id="user02", window_seconds=20, processed_dir=second.processed_dir, meta={**second.meta, "window_id": "u02_x1", "subject_id": "user02"})
    )
    plan = build_sampling_plan(
        dataset,
        {"strategy": "subject_balanced", "alpha": 1.0, "replacement": True, "num_samples_per_epoch": "auto"},
    )
    proportions = plan.summary["expected_subject_proportions"]
    assert set(proportions) == {"user01", "user02", "user03"}
    assert abs(proportions["user01"] - proportions["user02"]) < 1e-6
    assert abs(proportions["user02"] - proportions["user03"]) < 1e-6
    assert plan.summary["num_samples_per_epoch"] == len(dataset)
    assert plan.summary["alpha"] == 1.0


def test_subject_balanced_sampler_alpha_zero_matches_original_distribution(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    first = dataset.records[0]
    dataset.records.append(
        type(first)(global_index=997, local_index=0, user_id="user01", window_seconds=20, processed_dir=first.processed_dir, meta={**first.meta, "window_id": "u01_x1"})
    )
    dataset.records.append(
        type(first)(global_index=998, local_index=0, user_id="user01", window_seconds=20, processed_dir=first.processed_dir, meta={**first.meta, "window_id": "u01_x2"})
    )
    plan = build_sampling_plan(
        dataset,
        {"strategy": "subject_balanced", "alpha": 0.0, "replacement": True, "num_samples_per_epoch": "auto"},
    )
    proportions = plan.summary["expected_subject_proportions"]
    assert np.isclose(proportions["user01"], 0.6)
    assert np.isclose(proportions["user02"], 0.2)
    assert np.isclose(proportions["user03"], 0.2)


def test_subject_balanced_sampler_requires_subject_id(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    dataset = ProcessedWindowDataset.from_split(
        processed_root=tmp_path / "data" / "processed",
        split_path=tmp_path / "data" / "processed" / "baseline_replication_splits.json",
        split_name="train",
        window_seconds=20,
        feature_type="raw_only",
    )
    broken = dataset.records[0]
    broken.meta["subject_id"] = ""
    try:
        build_sampling_plan(dataset, {"strategy": "subject_balanced", "alpha": 0.5})
    except ValueError as exc:
        assert "subject_id" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_training_outputs_sampling_summary_without_reweighting_val_test(tmp_path: Path) -> None:
    _make_processed_fixture(tmp_path)
    config_path = tmp_path / "tcn_raw_balanced.yaml"
    config_path.write_text(
        "\n".join(
            [
                "experiment_name: tcn_raw_targetnorm_subjectbalanced",
                "experiment_mode: baseline_replication_split",
                "subjects: [user01, user02, user03]",
                "feature_type: raw_only",
                "movement_version: null",
                "target_normalization: true",
                "sampling:",
                "  strategy: subject_balanced",
                "  replacement: true",
                "  num_samples_per_epoch: auto",
                "model:",
                "  family: tcn",
                "  dropout: 0.2",
                "training:",
                "  optimizer: Adam",
                "  lr: 0.001",
                "  batch_size: 2",
                "  max_epochs: 1",
                "  early_stopping_patience: 1",
                "  scheduler: ReduceLROnPlateau",
            ]
        ),
        encoding="utf-8",
    )
    artifacts = train_baseline(
        config_path=config_path,
        window_seconds=20,
        processed_root=tmp_path / "data" / "processed",
        output_root=tmp_path / "outputs",
        max_epochs_override=1,
        limit_batches=1,
        device="cpu",
    )
    summary = json.loads((artifacts.output_dir / "sampling_summary.json").read_text(encoding="utf-8"))
    assert summary["strategy"] == "subject_balanced"
    assert summary["alpha"] == 1.0
    assert summary["num_samples_per_epoch"] == 3
    assert artifacts.metrics["val_size"] == 3
    assert artifacts.metrics["test_size"] == 3
    assert "macro_MAE_mean" in artifacts.metrics


def test_startup_info_written_before_dataset_loading(tmp_path: Path) -> None:
    config_path = tmp_path / "tcn_raw.yaml"
    config_path.write_text(
        "\n".join(
            [
                "experiment_name: tcn_raw",
                "experiment_mode: baseline_replication_split",
                "feature_type: raw_only",
                "movement_version: null",
                "target_normalization: true",
                "model:",
                "  family: tcn",
                "training:",
                "  optimizer: Adam",
                "  lr: 0.001",
                "  batch_size: 2",
                "  max_epochs: 2",
                "  early_stopping_patience: 2",
            ]
        ),
        encoding="utf-8",
    )
    try:
        train_baseline(
            config_path=config_path,
            window_seconds=20,
            processed_root=tmp_path / "missing_processed",
            output_root=tmp_path / "outputs",
            max_epochs_override=1,
            limit_batches=1,
            device="cpu",
        )
    except Exception:
        pass
    else:
        raise AssertionError("Expected dataset loading to fail")
    startup_path = tmp_path / "outputs" / "tcn_raw_w20_targetnorm_dryrun" / "startup_info.json"
    assert startup_path.exists()
    startup_info = json.loads(startup_path.read_text(encoding="utf-8"))
    assert startup_info["output_dir"].endswith("tcn_raw_w20_targetnorm_dryrun")
    assert startup_info["target_normalization"] is True
