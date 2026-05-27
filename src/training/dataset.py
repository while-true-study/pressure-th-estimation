from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

from src.data.dataset_policy import add_dataset_policy_columns

SUPPORTED_USERS = ["user01", "user02", "user03", "mrs_park"]
SUPPORTED_WINDOWS = [20, 30, 40]
MOVEMENT_FEATURE_TYPES = {"raw_plus_movement", "raw_plus_movement_plus_contact", "movement_only"}
CONTACT_FEATURE_TYPES = {"raw_plus_contact", "raw_plus_movement_plus_contact", "contact_only"}


@dataclass(frozen=True)
class SampleRecord:
    global_index: int
    local_index: int
    user_id: str
    window_seconds: int
    processed_dir: Path
    meta: dict[str, Any]


def collect_processed_meta_index(processed_root: str | Path = "data/processed") -> pd.DataFrame:
    processed_root = Path(processed_root)
    frames: list[pd.DataFrame] = []
    global_offset = 0
    for user_id in SUPPORTED_USERS:
        for window_seconds in SUPPORTED_WINDOWS:
            meta_path = processed_root / user_id / f"w{window_seconds}" / "meta.csv"
            if not meta_path.exists():
                continue
            frame = pd.read_csv(meta_path, low_memory=False)
            frame["user_id"] = frame.get("user_id", user_id)
            frame["window_seconds"] = frame.get("window_seconds", window_seconds).fillna(window_seconds).astype(int)
            if "dataset_usage" not in frame.columns:
                frame = add_dataset_policy_columns(frame)
            frame["processed_dir"] = str(meta_path.parent)
            frame["local_index"] = np.arange(len(frame), dtype=int)
            frame.index = pd.RangeIndex(global_offset, global_offset + len(frame))
            frame["global_index"] = frame.index.astype(int)
            global_offset += len(frame)
            frames.append(frame)
    return pd.concat(frames, axis=0) if frames else pd.DataFrame()


def load_baseline_split_payload(
    split_path: str | Path = "data/processed/baseline_replication_splits.json",
) -> dict[str, Any]:
    path = Path(split_path)
    return json.loads(path.read_text(encoding="utf-8"))


def split_indices_for_window(
    split_payload: dict[str, Any],
    split_name: str,
    window_seconds: int,
) -> list[int]:
    block = split_payload["splits_by_window"][f"w{window_seconds}"]
    return [int(idx) for idx in block[f"{split_name}_indices"]]


class ProcessedWindowDataset(Dataset[dict[str, Any]]):
    """Processed window dataset.

    Raw pressure tensors are returned in channel-first shape `[C, L]`.
    Targets are returned as `[temperature, humidity]`.
    """

    def __init__(
        self,
        records: list[SampleRecord],
        arrays_by_dir: dict[Path, np.ndarray],
        feature_type: str = "raw_only",
        movement_version: str | None = None,
        movement_by_dir: dict[Path, pd.DataFrame] | None = None,
        contact_by_dir: dict[Path, pd.DataFrame] | None = None,
        contact_feature_columns: list[str] | None = None,
        include_metadata: bool = True,
    ) -> None:
        self.records = records
        self.arrays_by_dir = arrays_by_dir
        self.feature_type = feature_type
        self.movement_version = movement_version
        self.movement_by_dir = movement_by_dir or {}
        self.contact_by_dir = contact_by_dir or {}
        self.contact_feature_columns = contact_feature_columns or []
        self.movement_scaler: Any | None = None
        self.contact_scaler: Any | None = None
        self.include_metadata = include_metadata

    @classmethod
    def from_split(
        cls,
        processed_root: str | Path,
        split_path: str | Path,
        split_name: str,
        window_seconds: int,
        feature_type: str = "raw_only",
        movement_version: str | None = None,
        include_metadata: bool = True,
    ) -> "ProcessedWindowDataset":
        processed_root = Path(processed_root)
        combined = collect_processed_meta_index(processed_root)
        split_payload = load_baseline_split_payload(split_path)
        indices = split_indices_for_window(split_payload, split_name, window_seconds)
        if combined.empty:
            raise ValueError("No processed meta.csv files were found.")
        selected = combined.loc[indices].copy()
        selected = selected.loc[selected["window_seconds"].astype(int).eq(window_seconds)].copy()
        if selected.empty:
            raise ValueError(f"No rows found for split={split_name}, window={window_seconds}.")
        if selected["dataset_usage"].astype(str).eq("excluded_from_main").any():
            raise ValueError("Excluded rows were selected for baseline training.")

        arrays_by_dir: dict[Path, np.ndarray] = {}
        movement_by_dir: dict[Path, pd.DataFrame] = {}
        contact_by_dir: dict[Path, pd.DataFrame] = {}
        contact_feature_columns: list[str] | None = None
        for processed_dir_str in sorted(selected["processed_dir"].astype(str).unique()):
            processed_dir = Path(processed_dir_str)
            arrays = np.load(processed_dir / "data.npz")
            arrays_by_dir[processed_dir] = arrays["pressure"]
            if feature_type in MOVEMENT_FEATURE_TYPES:
                if movement_version is None:
                    raise ValueError("movement_version is required for movement-based datasets.")
                movement_path = processed_dir / f"movement_features_{movement_version}.csv"
                if not movement_path.exists():
                    raise FileNotFoundError(f"Movement feature file is missing: {movement_path}")
                movement = pd.read_csv(movement_path, low_memory=False)
                meta = selected.loc[selected["processed_dir"].astype(str).eq(processed_dir_str)]
                full_meta = pd.read_csv(processed_dir / "meta.csv", low_memory=False)
                _validate_movement_alignment(full_meta, movement, movement_path)
                movement_by_dir[processed_dir] = movement
            if feature_type in CONTACT_FEATURE_TYPES:
                contact_path = processed_dir / "contact_features.csv"
                if not contact_path.exists():
                    raise FileNotFoundError(f"Contact feature file is missing: {contact_path}")
                contact = pd.read_csv(contact_path, low_memory=False)
                full_meta = pd.read_csv(processed_dir / "meta.csv", low_memory=False)
                _validate_contact_alignment(full_meta, contact, contact_path)
                columns = _contact_feature_columns(contact)
                if contact_feature_columns is None:
                    contact_feature_columns = columns
                elif contact_feature_columns != columns:
                    raise ValueError(f"Contact feature columns differ for {contact_path}.")
                _validate_contact_values(contact, columns, contact_path)
                contact_by_dir[processed_dir] = contact

        records = []
        for _, row in selected.iterrows():
            records.append(
                SampleRecord(
                    global_index=int(row["global_index"]),
                    local_index=int(row["local_index"]),
                    user_id=str(row["user_id"]),
                    window_seconds=int(row["window_seconds"]),
                    processed_dir=Path(str(row["processed_dir"])),
                    meta=row.to_dict(),
                )
            )
        return cls(
            records=records,
            arrays_by_dir=arrays_by_dir,
            feature_type=feature_type,
            movement_version=movement_version,
            movement_by_dir=movement_by_dir,
            contact_by_dir=contact_by_dir,
            contact_feature_columns=contact_feature_columns,
            include_metadata=include_metadata,
        )

    def __len__(self) -> int:
        return len(self.records)

    def targets_array(self) -> np.ndarray:
        return np.asarray(
            [[float(record.meta["temperature"]), float(record.meta["humidity"])] for record in self.records],
            dtype=np.float32,
        )

    def movement_array(self) -> np.ndarray:
        if self.feature_type not in MOVEMENT_FEATURE_TYPES:
            raise ValueError("movement_array is only available for movement feature datasets.")
        return np.asarray(
            [_movement_vector_from_row(self.movement_by_dir[record.processed_dir].iloc[record.local_index]) for record in self.records],
            dtype=np.float32,
        )

    def contact_array(self) -> np.ndarray:
        if self.feature_type not in CONTACT_FEATURE_TYPES:
            raise ValueError("contact_array is only available for contact feature datasets.")
        return np.asarray(
            [_contact_vector_from_row(self.contact_by_dir[record.processed_dir].iloc[record.local_index], self.contact_feature_columns) for record in self.records],
            dtype=np.float32,
        )

    def set_feature_scalers(self, movement_scaler: Any | None = None, contact_scaler: Any | None = None) -> None:
        self.movement_scaler = movement_scaler
        self.contact_scaler = contact_scaler

    def __getitem__(self, index: int) -> dict[str, Any]:
        record = self.records[index]
        raw = self.arrays_by_dir[record.processed_dir][record.local_index]
        raw_tensor = torch.as_tensor(raw.T, dtype=torch.float32)
        target = torch.tensor(
            [
                float(record.meta["temperature"]),
                float(record.meta["humidity"]),
            ],
            dtype=torch.float32,
        )
        item: dict[str, Any] = {"raw": raw_tensor, "target": target}
        if self.include_metadata:
            item["metadata"] = {
                "window_id": record.meta.get("window_id"),
                "subject_id": record.meta.get("subject_id"),
                "source_file": record.meta.get("source_file"),
                "log_id": record.meta.get("log_id"),
                "user_id": record.user_id,
            }
        if self.feature_type in MOVEMENT_FEATURE_TYPES:
            movement = self.movement_by_dir[record.processed_dir].iloc[record.local_index]
            movement_vector = _movement_vector_from_row(movement)
            if self.movement_scaler is not None:
                movement_vector = self.movement_scaler.transform_vector(movement_vector)
            item["movement"] = torch.tensor(movement_vector, dtype=torch.float32)
        if self.feature_type in CONTACT_FEATURE_TYPES:
            contact = self.contact_by_dir[record.processed_dir].iloc[record.local_index]
            contact_vector = _contact_vector_from_row(contact, self.contact_feature_columns)
            if self.contact_scaler is not None:
                contact_vector = self.contact_scaler.transform_vector(contact_vector)
            item["contact"] = torch.tensor(contact_vector, dtype=torch.float32)
        return item


def _movement_vector_from_row(row: pd.Series) -> np.ndarray:
    feature_cols = [
        "intensity",
        "variability",
        "event_frequency",
        "direction_change",
        "direction_amount",
        "norm_intensity",
        "norm_variability",
        "norm_event_frequency",
        "norm_direction_change",
        "norm_direction_amount",
        "movement_score",
        "comfort_score",
    ]
    return row[feature_cols].astype(float).to_numpy(dtype=np.float32, copy=True)


def _validate_movement_alignment(meta: pd.DataFrame, movement: pd.DataFrame, movement_path: Path) -> None:
    if len(meta) != len(movement):
        raise ValueError(
            f"Movement feature length mismatch for {movement_path}: meta={len(meta)} movement={len(movement)}"
        )
    if "window_id" in meta.columns and "window_id" in movement.columns:
        left = meta["window_id"].astype(str).tolist()
        right = movement["window_id"].astype(str).tolist()
        if left != right:
            raise ValueError(f"Movement feature alignment failed for {movement_path}: window_id order mismatch.")


def _contact_feature_columns(contact: pd.DataFrame) -> list[str]:
    return [col for col in contact.select_dtypes(include=[np.number]).columns if col != "window_id"]


def _contact_vector_from_row(row: pd.Series, feature_cols: list[str]) -> np.ndarray:
    return row[feature_cols].astype(float).to_numpy(dtype=np.float32, copy=True)


def _validate_contact_alignment(meta: pd.DataFrame, contact: pd.DataFrame, contact_path: Path) -> None:
    if len(meta) != len(contact):
        raise ValueError(f"Contact feature length mismatch for {contact_path}: meta={len(meta)} contact={len(contact)}")
    if "window_id" in meta.columns and "window_id" in contact.columns:
        left = meta["window_id"].astype(str).tolist()
        right = contact["window_id"].astype(str).tolist()
        if left != right:
            raise ValueError(f"Contact feature alignment failed for {contact_path}: window_id order mismatch.")


def _validate_contact_values(contact: pd.DataFrame, feature_cols: list[str], contact_path: Path) -> None:
    if not feature_cols:
        raise ValueError(f"No numeric contact feature columns found in {contact_path}.")
    values = contact[feature_cols].to_numpy(dtype=float, copy=False)
    if np.isnan(values).any() or np.isinf(values).any():
        raise ValueError(f"Contact features contain NaN or infinite values: {contact_path}")
