from __future__ import annotations

from typing import Any

import numpy as np
import torch
from torch.utils.data import DataLoader

from src.eval.metrics import macro_subject_metrics, regression_metrics


@torch.no_grad()
def predict(
    model: torch.nn.Module,
    loader: DataLoader,
    device: torch.device,
    feature_type: str,
    target_scaler: Any | None = None,
) -> dict[str, Any]:
    model.eval()
    predictions: list[np.ndarray] = []
    predictions_norm: list[np.ndarray] = []
    targets: list[np.ndarray] = []
    targets_norm: list[np.ndarray] = []
    rows: list[dict[str, Any]] = []
    subject_ids: list[str] = []
    for batch in loader:
        outputs = _forward_batch(model, batch, device, feature_type)
        y = batch["target"].to(device)
        outputs_np = outputs.cpu().numpy()
        y_np = y.cpu().numpy()
        predictions_norm.append(outputs_np)
        targets.append(y_np)
        if target_scaler is not None:
            y_norm = target_scaler.transform(y_np)
            pred_orig = target_scaler.inverse_transform(outputs_np)
        else:
            y_norm = y_np
            pred_orig = outputs_np
        predictions.append(pred_orig)
        targets_norm.append(y_norm)
        metadata = batch["metadata"]
        batch_size = len(metadata["window_id"])
        for idx in range(batch_size):
            subject_id = str(metadata["subject_id"][idx])
            subject_ids.append(subject_id)
            rows.append(
                {
                    "window_id": metadata["window_id"][idx],
                    "subject_id": subject_id,
                    "source_file": metadata["source_file"][idx],
                    "log_id": metadata["log_id"][idx],
                    "target_temperature": float(y_np[idx, 0]),
                    "target_humidity": float(y_np[idx, 1]),
                    "pred_temperature": float(pred_orig[idx, 0]),
                    "pred_humidity": float(pred_orig[idx, 1]),
                    "y_true_T": float(y_np[idx, 0]),
                    "y_true_H": float(y_np[idx, 1]),
                    "y_pred_T": float(pred_orig[idx, 0]),
                    "y_pred_H": float(pred_orig[idx, 1]),
                    "y_true_T_norm": float(y_norm[idx, 0]),
                    "y_true_H_norm": float(y_norm[idx, 1]),
                    "y_pred_T_norm": float(outputs_np[idx, 0]),
                    "y_pred_H_norm": float(outputs_np[idx, 1]),
                }
            )
    y_true = np.concatenate(targets, axis=0) if targets else np.empty((0, 2), dtype=float)
    y_pred = np.concatenate(predictions, axis=0) if predictions else np.empty((0, 2), dtype=float)
    metrics = regression_metrics(y_true, y_pred)
    if subject_ids:
        metrics.update(macro_subject_metrics(y_true, y_pred, subject_ids))
    return {"metrics": metrics, "predictions": rows}


@torch.no_grad()
def evaluate_loss_and_metrics(
    model: torch.nn.Module,
    loader: DataLoader,
    device: torch.device,
    feature_type: str,
    criterion: torch.nn.Module,
    target_scaler: Any | None = None,
    limit_batches: int | None = None,
) -> dict[str, float]:
    model.eval()
    losses: list[float] = []
    predictions_orig: list[np.ndarray] = []
    targets_orig: list[np.ndarray] = []
    subject_ids: list[str] = []
    for batch_idx, batch in enumerate(loader):
        preds = _forward_batch(model, batch, device, feature_type)
        target_orig = batch["target"].to(device)
        target_np = target_orig.cpu().numpy()
        if target_scaler is not None:
            target_norm = torch.as_tensor(target_scaler.transform(target_np), dtype=torch.float32, device=device)
            pred_orig = target_scaler.inverse_transform(preds.cpu().numpy())
        else:
            target_norm = target_orig
            pred_orig = preds.cpu().numpy()
        loss = criterion(preds, target_norm)
        losses.append(float(loss.item()))
        predictions_orig.append(pred_orig)
        targets_orig.append(target_np)
        if "metadata" in batch and "subject_id" in batch["metadata"]:
            subject_ids.extend(str(subject_id) for subject_id in batch["metadata"]["subject_id"])
        if limit_batches is not None and (batch_idx + 1) >= limit_batches:
            break
    y_true = np.concatenate(targets_orig, axis=0) if targets_orig else np.empty((0, 2), dtype=float)
    y_pred = np.concatenate(predictions_orig, axis=0) if predictions_orig else np.empty((0, 2), dtype=float)
    metrics = regression_metrics(y_true, y_pred)
    if subject_ids:
        metrics.update(macro_subject_metrics(y_true, y_pred, subject_ids))
    metrics["loss_normalized"] = float(sum(losses) / max(len(losses), 1))
    return metrics


def _forward_batch(
    model: torch.nn.Module,
    batch: dict[str, Any],
    device: torch.device,
    feature_type: str,
) -> torch.Tensor:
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
