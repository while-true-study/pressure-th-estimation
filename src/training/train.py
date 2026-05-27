from __future__ import annotations

import csv
import json
import os
import sys
import warnings
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import torch
import yaml
from torch import nn
from torch.optim import Adam, AdamW
from torch.optim.lr_scheduler import ReduceLROnPlateau
from torch.utils.data import DataLoader, WeightedRandomSampler

from src.models.fusion import MovementFusionRegressor, RawContactFusionRegressor, RawMovementContactFusionRegressor
from src.models.mlp import MovementOnlyRegressor
from src.models.tcn import TCNRegressor
from src.training.dataset import ProcessedWindowDataset
from src.training.evaluate import evaluate_loss_and_metrics, predict


@dataclass
class TrainingArtifacts:
    output_dir: Path
    metrics: dict[str, float]
    config: dict[str, Any]


@dataclass
class SamplingPlan:
    sampler: WeightedRandomSampler | None
    summary: dict[str, Any]


@dataclass
class TargetScaler:
    mean: torch.Tensor
    std: torch.Tensor

    @classmethod
    def fit(cls, targets: torch.Tensor | Any) -> "TargetScaler":
        arr = torch.as_tensor(targets, dtype=torch.float32)
        mean = arr.mean(dim=0)
        std = arr.std(dim=0, unbiased=False)
        std = torch.where(std > 0, std, torch.ones_like(std))
        return cls(mean=mean, std=std)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "TargetScaler":
        return cls(
            mean=torch.as_tensor(payload["mean"], dtype=torch.float32),
            std=torch.as_tensor(payload["std"], dtype=torch.float32),
        )

    def transform(self, targets: torch.Tensor | Any) -> torch.Tensor | Any:
        if isinstance(targets, torch.Tensor):
            mean = self.mean.to(device=targets.device, dtype=targets.dtype)
            std = self.std.to(device=targets.device, dtype=targets.dtype)
            return (targets - mean) / std
        arr = torch.as_tensor(targets, dtype=torch.float32)
        return ((arr - self.mean) / self.std).cpu().numpy()

    def inverse_transform(self, targets: torch.Tensor | Any) -> torch.Tensor | Any:
        if isinstance(targets, torch.Tensor):
            mean = self.mean.to(device=targets.device, dtype=targets.dtype)
            std = self.std.to(device=targets.device, dtype=targets.dtype)
            return targets * std + mean
        arr = torch.as_tensor(targets, dtype=torch.float32)
        return (arr * self.std + self.mean).cpu().numpy()

    def to_dict(self) -> dict[str, list[float]]:
        return {"mean": self.mean.tolist(), "std": self.std.tolist()}


@dataclass
class FeatureScaler:
    mean: torch.Tensor
    std: torch.Tensor

    @classmethod
    def fit(cls, features: torch.Tensor | Any) -> "FeatureScaler":
        arr = torch.as_tensor(features, dtype=torch.float32)
        mean = arr.mean(dim=0)
        std = arr.std(dim=0, unbiased=False)
        std = torch.where(std > 0, std, torch.ones_like(std))
        return cls(mean=mean, std=std)

    def transform(self, features: torch.Tensor | Any) -> torch.Tensor | Any:
        if isinstance(features, torch.Tensor):
            mean = self.mean.to(device=features.device, dtype=features.dtype)
            std = self.std.to(device=features.device, dtype=features.dtype)
            return (features - mean) / std
        arr = torch.as_tensor(features, dtype=torch.float32)
        return ((arr - self.mean) / self.std).cpu().numpy()

    def transform_vector(self, vector: Any) -> Any:
        return self.transform(vector)

    def to_dict(self) -> dict[str, list[float]]:
        return {"mean": self.mean.tolist(), "std": self.std.tolist()}


def load_config(config_path: str | Path) -> dict[str, Any]:
    path = Path(config_path)
    with path.open("r", encoding="utf-8") as fp:
        return yaml.safe_load(fp)


def train_baseline(
    config_path: str | Path,
    window_seconds: int,
    processed_root: str | Path = "data/processed",
    output_root: str | Path = "outputs/baseline_replication",
    max_epochs_override: int | None = None,
    limit_batches: int | None = None,
    device: str | None = None,
) -> TrainingArtifacts:
    config = load_config(config_path)
    feature_type = str(config["feature_type"])
    movement_version = config.get("movement_version")
    training_cfg = config["training"]
    target_normalization = bool(config.get("target_normalization", False))
    max_epochs = int(max_epochs_override or training_cfg["max_epochs"])
    run_name = _run_name(config, window_seconds, max_epochs, limit_batches, target_normalization)
    output_dir = Path(output_root) / run_name
    output_dir.mkdir(parents=True, exist_ok=True)
    used_device = resolve_device(device)
    dataloader_config = build_dataloader_config(training_cfg, str(used_device))
    _write_startup_info(
        output_dir=output_dir,
        run_name=run_name,
        config_path=config_path,
        window_seconds=window_seconds,
        device_requested=device,
        device_resolved=used_device,
        feature_type=feature_type,
        movement_version=movement_version,
        target_normalization=target_normalization,
        sampling_config=config.get("sampling"),
        dataloader_config=dataloader_config,
    )
    print(f"output_dir={output_dir}", flush=True)
    print(f"using_device={used_device}", flush=True)
    print(f"feature_type={feature_type}", flush=True)
    print(f"movement_version={movement_version}", flush=True)

    split_path = Path(processed_root) / "baseline_replication_splits.json"
    print("train loading start", flush=True)
    train_ds = ProcessedWindowDataset.from_split(
        processed_root=processed_root,
        split_path=split_path,
        split_name="train",
        window_seconds=window_seconds,
        feature_type=feature_type,
        movement_version=movement_version,
        include_metadata=False,
    )
    print("train loading end", flush=True)
    print("val loading start", flush=True)
    val_ds = ProcessedWindowDataset.from_split(
        processed_root=processed_root,
        split_path=split_path,
        split_name="val",
        window_seconds=window_seconds,
        feature_type=feature_type,
        movement_version=movement_version,
        include_metadata=True,
    )
    print("val loading end", flush=True)
    print("test loading start", flush=True)
    test_ds = ProcessedWindowDataset.from_split(
        processed_root=processed_root,
        split_path=split_path,
        split_name="test",
        window_seconds=window_seconds,
        feature_type=feature_type,
        movement_version=movement_version,
        include_metadata=True,
    )
    print("test loading end", flush=True)
    print(f"train_size={len(train_ds)}", flush=True)
    print(f"val_size={len(val_ds)}", flush=True)
    print(f"test_size={len(test_ds)}", flush=True)
    print(f"movement_feature_dim={_feature_dim(train_ds, 'movement')}", flush=True)
    print(f"contact_feature_dim={_feature_dim(train_ds, 'contact')}", flush=True)

    batch_size = int(training_cfg["batch_size"])
    patience = int(training_cfg["early_stopping_patience"])
    print(f"batch_size={batch_size}", flush=True)
    print(f"num_workers={dataloader_config['num_workers']}", flush=True)
    print(f"pin_memory={dataloader_config['pin_memory']}", flush=True)
    print(f"persistent_workers={dataloader_config['persistent_workers']}", flush=True)
    print(f"prefetch_factor={dataloader_config['prefetch_factor']}", flush=True)

    model = build_model(config, train_ds).to(used_device)
    optimizer = build_optimizer(model, training_cfg)
    scheduler = ReduceLROnPlateau(optimizer, mode="min", factor=0.5, patience=3) if training_cfg.get("scheduler") == "ReduceLROnPlateau" else None
    criterion = nn.MSELoss()
    print("scaler fitting start", flush=True)
    target_scaler = TargetScaler.fit(train_ds.targets_array()) if target_normalization else None
    movement_feature_scaler = FeatureScaler.fit(train_ds.movement_array()) if feature_type in {"raw_plus_movement", "raw_plus_movement_plus_contact", "movement_only"} else None
    contact_feature_scaler = FeatureScaler.fit(train_ds.contact_array()) if feature_type in {"raw_plus_contact", "raw_plus_movement_plus_contact", "contact_only"} else None
    print("scaler fitting end", flush=True)
    for dataset in [train_ds, val_ds, test_ds]:
        dataset.set_feature_scalers(movement_scaler=movement_feature_scaler, contact_scaler=contact_feature_scaler)
    sampling_plan = build_sampling_plan(train_ds, config.get("sampling"))
    print(json.dumps({"sampling_summary": sampling_plan.summary}, ensure_ascii=False))

    train_loader, val_loader, test_loader, dataloader_config = build_data_loaders_with_fallback(
        train_ds=train_ds,
        val_ds=val_ds,
        test_ds=test_ds,
        batch_size=batch_size,
        sampling_plan=sampling_plan,
        dataloader_config=dataloader_config,
        output_dir=output_dir,
    )
    print(f"effective_num_workers={dataloader_config['num_workers']}", flush=True)
    print(f"effective_pin_memory={dataloader_config['pin_memory']}", flush=True)
    print(f"effective_persistent_workers={dataloader_config['persistent_workers']}", flush=True)
    print(f"effective_prefetch_factor={dataloader_config['prefetch_factor']}", flush=True)

    best_state = deepcopy(model.state_dict())
    best_val_loss = float("inf")
    stale_epochs = 0
    training_rows: list[dict[str, float]] = []
    print("training start", flush=True)
    for epoch in range(1, max_epochs + 1):
        train_loss = _run_epoch(
            model,
            train_loader,
            optimizer,
            criterion,
            used_device,
            feature_type,
            limit_batches,
            target_scaler,
        )
        val_eval = evaluate_loss_and_metrics(
            model,
            val_loader,
            used_device,
            feature_type,
            criterion,
            target_scaler=target_scaler,
            limit_batches=limit_batches,
        )
        val_loss = float(val_eval["loss_normalized"])
        if scheduler is not None:
            scheduler.step(val_loss)
        training_rows.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "val_loss": val_loss,
                "train_loss_normalized": train_loss,
                "val_loss_normalized": val_loss,
                "val_MAE_T": float(val_eval["MAE_T"]),
                "val_MAE_H": float(val_eval["MAE_H"]),
                "val_MAE_mean": float(val_eval["MAE_mean"]),
                "val_macro_MAE_T": float(val_eval.get("macro_MAE_T", float("nan"))),
                "val_macro_MAE_H": float(val_eval.get("macro_MAE_H", float("nan"))),
                "val_macro_MAE_mean": float(val_eval.get("macro_MAE_mean", float("nan"))),
            }
        )
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_state = deepcopy(model.state_dict())
            stale_epochs = 0
        else:
            stale_epochs += 1
        if stale_epochs >= patience:
            break

    model.load_state_dict(best_state)
    torch.save(model.state_dict(), output_dir / "best_model.pt")
    result = predict(model, test_loader, used_device, feature_type, target_scaler=target_scaler)
    metrics = dict(result["metrics"])
    metrics["best_val_loss"] = float(best_val_loss)
    metrics["best_val_loss_normalized"] = float(best_val_loss)
    metrics["window_seconds"] = int(window_seconds)
    metrics["train_size"] = len(train_ds)
    metrics["val_size"] = len(val_ds)
    metrics["test_size"] = len(test_ds)
    metrics["dry_run"] = bool(limit_batches is not None or max_epochs_override is not None)
    metrics["target_normalization"] = target_normalization

    (output_dir / "config_snapshot.yaml").write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=False), encoding="utf-8")
    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (output_dir / "sampling_summary.json").write_text(json.dumps(sampling_plan.summary, indent=2), encoding="utf-8")
    if target_scaler is not None:
        (output_dir / "target_scaler.json").write_text(json.dumps(target_scaler.to_dict(), indent=2), encoding="utf-8")
    if movement_feature_scaler is not None:
        (output_dir / "movement_feature_scaler.json").write_text(json.dumps(movement_feature_scaler.to_dict(), indent=2), encoding="utf-8")
    if contact_feature_scaler is not None:
        (output_dir / "contact_feature_scaler.json").write_text(json.dumps(contact_feature_scaler.to_dict(), indent=2), encoding="utf-8")
    _write_csv(output_dir / "training_log.csv", training_rows)
    _write_csv(output_dir / "predictions_test.csv", result["predictions"])
    return TrainingArtifacts(output_dir=output_dir, metrics=metrics, config=config)


def _write_startup_info(
    output_dir: Path,
    run_name: str,
    config_path: str | Path,
    window_seconds: int,
    device_requested: str | None,
    device_resolved: torch.device,
    feature_type: str,
    movement_version: Any,
    target_normalization: bool,
    sampling_config: dict[str, Any] | None,
    dataloader_config: dict[str, Any],
) -> None:
    payload = {
        "run_name": run_name,
        "config_path": str(config_path),
        "window": int(window_seconds),
        "device_requested": device_requested,
        "device_resolved": str(device_resolved),
        "output_dir": str(output_dir),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "python_executable": sys.executable,
        "cwd": os.getcwd(),
        "feature_type": feature_type,
        "movement_version": movement_version,
        "target_normalization": target_normalization,
        "sampling_config": sampling_config,
        "dataloader_config": dataloader_config,
    }
    (output_dir / "startup_info.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _update_startup_info(output_dir: Path, updates: dict[str, Any]) -> None:
    path = output_dir / "startup_info.json"
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    payload.update(updates)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _feature_dim(dataset: ProcessedWindowDataset, feature_name: str) -> int | None:
    if feature_name == "movement" and dataset.feature_type in {"raw_plus_movement", "raw_plus_movement_plus_contact", "movement_only"}:
        return int(dataset[0]["movement"].numel())
    if feature_name == "contact" and dataset.feature_type in {"raw_plus_contact", "raw_plus_movement_plus_contact", "contact_only"}:
        return int(dataset[0]["contact"].numel())
    return None


def build_model(config: dict[str, Any], dataset: ProcessedWindowDataset) -> torch.nn.Module:
    feature_type = str(config["feature_type"])
    dropout = float(config.get("model", {}).get("dropout", 0.2))
    if feature_type == "raw_only":
        return TCNRegressor(dropout=dropout)
    if feature_type == "raw_plus_movement":
        sample = dataset[0]
        movement_dim = int(sample["movement"].numel())
        return MovementFusionRegressor(dropout=dropout, movement_dim=movement_dim)
    if feature_type == "raw_plus_contact":
        sample = dataset[0]
        contact_dim = int(sample["contact"].numel())
        return RawContactFusionRegressor(dropout=dropout, contact_dim=contact_dim)
    if feature_type == "raw_plus_movement_plus_contact":
        sample = dataset[0]
        movement_dim = int(sample["movement"].numel())
        contact_dim = int(sample["contact"].numel())
        return RawMovementContactFusionRegressor(dropout=dropout, movement_dim=movement_dim, contact_dim=contact_dim)
    if feature_type == "movement_only":
        sample = dataset[0]
        movement_dim = int(sample["movement"].numel())
        return MovementOnlyRegressor(input_dim=movement_dim, dropout=dropout)
    raise ValueError(f"Unsupported feature_type: {feature_type}")


def build_optimizer(model: torch.nn.Module, training_cfg: dict[str, Any]) -> torch.optim.Optimizer:
    lr = float(training_cfg["lr"])
    opt_name = str(training_cfg.get("optimizer", "Adam"))
    if opt_name == "Adam":
        return Adam(model.parameters(), lr=lr)
    if opt_name == "AdamW":
        return AdamW(model.parameters(), lr=lr)
    raise ValueError(f"Unsupported optimizer: {opt_name}")


def build_dataloader_config(training_cfg: dict[str, Any], device: str | None) -> dict[str, Any]:
    num_workers = int(training_cfg.get("num_workers", 0))
    use_cuda = str(device or "").lower().startswith("cuda")
    pin_memory = bool(training_cfg.get("pin_memory", False)) and use_cuda
    requested_num_workers = num_workers
    if os.name == "nt" and use_cuda and num_workers > 0:
        num_workers = 0
    if num_workers <= 0:
        return {
            "num_workers": 0,
            "requested_num_workers": requested_num_workers,
            "pin_memory": pin_memory,
            "persistent_workers": False,
            "prefetch_factor": None,
            "worker_policy": "disabled_on_windows_cuda" if requested_num_workers > 0 and os.name == "nt" and use_cuda else "single_process",
        }
    return {
        "num_workers": num_workers,
        "requested_num_workers": requested_num_workers,
        "pin_memory": pin_memory,
        "persistent_workers": bool(training_cfg.get("persistent_workers", False)),
        "prefetch_factor": int(training_cfg.get("prefetch_factor", 2)),
        "worker_policy": "multiprocessing",
    }


def build_data_loaders_with_fallback(
    train_ds: ProcessedWindowDataset,
    val_ds: ProcessedWindowDataset,
    test_ds: ProcessedWindowDataset,
    batch_size: int,
    sampling_plan: SamplingPlan,
    dataloader_config: dict[str, Any],
    output_dir: Path,
) -> tuple[DataLoader, DataLoader, DataLoader, dict[str, Any]]:
    def make_loaders(config: dict[str, Any]) -> tuple[DataLoader, DataLoader, DataLoader]:
        kwargs = data_loader_kwargs(config)
        return (
            DataLoader(
                train_ds,
                batch_size=batch_size,
                shuffle=sampling_plan.sampler is None,
                sampler=sampling_plan.sampler,
                **kwargs,
            ),
            DataLoader(val_ds, batch_size=batch_size, shuffle=False, **kwargs),
            DataLoader(test_ds, batch_size=batch_size, shuffle=False, **kwargs),
        )

    loaders = make_loaders(dataloader_config)
    try:
        for loader in loaders:
            iterator = iter(loader)
            next(iterator)
            shutdown = getattr(iterator, "_shutdown_workers", None)
            if shutdown is not None:
                shutdown()
        return (*make_loaders(dataloader_config), dataloader_config)
    except Exception as exc:
        fallback = {
            **dataloader_config,
            "num_workers": 0,
            "persistent_workers": False,
            "prefetch_factor": None,
            "fallback_reason": f"{type(exc).__name__}: {exc}",
        }
        print(f"dataloader worker fallback: {fallback['fallback_reason']}", flush=True)
        _update_startup_info(output_dir, {"dataloader_config": fallback})
        return (*make_loaders(fallback), fallback)


def data_loader_kwargs(config: dict[str, Any]) -> dict[str, Any]:
    kwargs = {
        "num_workers": int(config["num_workers"]),
        "pin_memory": bool(config["pin_memory"]),
    }
    if int(config["num_workers"]) > 0:
        kwargs["persistent_workers"] = bool(config["persistent_workers"])
        kwargs["prefetch_factor"] = int(config["prefetch_factor"])
    return kwargs


def resolve_device(device: str | None) -> torch.device:
    requested = (device or ("cuda" if torch.cuda.is_available() else "cpu")).lower()
    if requested == "cuda" and not torch.cuda.is_available():
        warnings.warn("CUDA was requested but is unavailable. Falling back to CPU.", stacklevel=2)
        requested = "cpu"
    return torch.device(requested)


def build_sampling_plan(dataset: ProcessedWindowDataset, sampling_cfg: dict[str, Any] | None) -> SamplingPlan:
    strategy = "uniform_shuffle"
    summary: dict[str, Any] = {
        "strategy": strategy,
        "alpha": 0.0,
        "replacement": None,
        "num_samples_per_epoch": len(dataset),
        "train_subject_counts": {},
        "subject_sampling_weights": {},
        "expected_subject_proportions": {},
    }
    if not sampling_cfg:
        return SamplingPlan(sampler=None, summary=summary)

    strategy = str(sampling_cfg.get("strategy", "uniform_shuffle"))
    summary["strategy"] = strategy
    if strategy != "subject_balanced":
        return SamplingPlan(sampler=None, summary=summary)

    alpha = float(sampling_cfg.get("alpha", 1.0))
    counts, sample_weights, subject_weights = subject_balanced_weights(dataset, alpha=alpha)
    replacement = bool(sampling_cfg.get("replacement", True))
    requested_samples = sampling_cfg.get("num_samples_per_epoch", "auto")
    num_samples = len(dataset) if requested_samples in (None, "auto") else int(requested_samples)
    subject_mass = {subject_id: subject_weights[subject_id] * counts[subject_id] for subject_id in counts}
    total_mass = sum(subject_mass.values())
    expected = {subject_id: float(subject_mass[subject_id] / total_mass) for subject_id in counts}
    summary.update(
        {
            "alpha": alpha,
            "replacement": replacement,
            "num_samples_per_epoch": num_samples,
            "train_subject_counts": counts,
            "subject_sampling_weights": subject_weights,
            "expected_subject_proportions": expected,
        }
    )
    sampler = WeightedRandomSampler(
        weights=torch.as_tensor(sample_weights, dtype=torch.double),
        num_samples=num_samples,
        replacement=replacement,
    )
    return SamplingPlan(sampler=sampler, summary=summary)


def subject_balanced_weights(
    dataset: ProcessedWindowDataset,
    alpha: float = 1.0,
) -> tuple[dict[str, int], list[float], dict[str, float]]:
    counts: dict[str, int] = {}
    subjects: list[str] = []
    for record in dataset.records:
        subject_id = record.meta.get("subject_id")
        if subject_id is None or str(subject_id).strip() == "":
            raise ValueError("subject_balanced sampling requires subject_id in train split metadata.")
        subject_key = str(subject_id)
        counts[subject_key] = counts.get(subject_key, 0) + 1
        subjects.append(subject_key)
    if len(counts) <= 1:
        raise ValueError("subject_balanced sampling requires at least two subjects in the train split.")
    subject_weights = {subject_id: 1.0 / (count**alpha) for subject_id, count in counts.items()}
    sample_weights = [subject_weights[subject_id] for subject_id in subjects]
    return counts, sample_weights, subject_weights


def _run_epoch(
    model: torch.nn.Module,
    loader: DataLoader,
    optimizer: torch.optim.Optimizer,
    criterion: nn.Module,
    device: torch.device,
    feature_type: str,
    limit_batches: int | None,
    target_scaler: TargetScaler | None,
) -> float:
    model.train()
    losses: list[float] = []
    for batch_idx, batch in enumerate(loader):
        optimizer.zero_grad(set_to_none=True)
        preds = _forward(model, batch, device, feature_type)
        target = batch["target"].to(device)
        if target_scaler is not None:
            target = target_scaler.transform(target)
        loss = criterion(preds, target)
        loss.backward()
        optimizer.step()
        losses.append(float(loss.item()))
        if limit_batches is not None and (batch_idx + 1) >= limit_batches:
            break
    return float(sum(losses) / max(len(losses), 1))


def _forward(model: torch.nn.Module, batch: dict[str, Any], device: torch.device, feature_type: str) -> torch.Tensor:
    raw = batch["raw"].to(device)
    if feature_type == "raw_only":
        return model(raw)
    if feature_type == "raw_plus_movement":
        movement = batch["movement"].to(device)
        return model(raw, movement)
    if feature_type == "raw_plus_contact":
        contact = batch["contact"].to(device)
        return model(raw, contact)
    if feature_type == "raw_plus_movement_plus_contact":
        movement = batch["movement"].to(device)
        contact = batch["contact"].to(device)
        return model(raw, movement, contact)
    if feature_type == "movement_only":
        movement = batch["movement"].to(device)
        return model(movement)
    if feature_type == "contact_only":
        contact = batch["contact"].to(device)
        return model(contact)
    raise ValueError(f"Unsupported feature_type: {feature_type}")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _run_name(
    config: dict[str, Any],
    window_seconds: int,
    max_epochs: int,
    limit_batches: int | None,
    target_normalization: bool,
) -> str:
    name = f"{config['experiment_name']}_w{window_seconds}"
    if target_normalization:
        name = f"{name}_targetnorm"
    if limit_batches is not None or max_epochs < int(config["training"]["max_epochs"]):
        return f"{name}_dryrun"
    return name
