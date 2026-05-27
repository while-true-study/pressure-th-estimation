from __future__ import annotations

from pathlib import Path
import re
import warnings

import pandas as pd

from src.data.dataset_policy import add_dataset_policy_columns
from src.data.labels import get_user01_phase, normalize_label
from src.data.timestamp_reconstruction import (
    infer_timestamp_metadata,
    normalize_timestamp_strings,
    parse_csv_timestamps_strict,
    reconstruct_minute_bucket_timestamps,
)

FSR_COLUMNS = [f"fsr{i}" for i in range(6)]
CANONICAL_COLUMNS = [
    "timestamp",
    "user_id",
    "period",
    "source_file",
    "log_id",
    "channel_count",
    "has_fsr5",
    "timestamp_source",
    "reconstruction_method",
    "reconstruction_quality",
    *FSR_COLUMNS,
    "temp",
    "humidity",
    "label_raw",
    "label_normalized",
    "event",
]
CSV_ENCODINGS = ("utf-8-sig", "cp949", "utf-8")
TXT_ENCODINGS = ("utf-8", "utf-8-sig", "cp949")
CSV_HEADER_PATTERNS = {
    "timestamp_raw": re.compile(r"^(ts(\(.+\))?|timestamp|datetime|time)$"),
    "temp": re.compile(r"^(temp(\(.+\))?|temperature)$"),
    "humidity": re.compile(r"^(hum(\(.+\))?|humidity|rh)$"),
    "label_raw": re.compile(r"^(event|label|posture|class)$"),
}


def load_log_file(path: str | Path, user_id: str, period: str) -> pd.DataFrame:
    """단일 txt 원시 로그 파일을 표준 컬럼 DataFrame으로 로드한다."""
    file_path = Path(path)
    expected_cols = 9 if user_id == "mrs_park" else 10
    rows = [
        row
        for line in _read_text_with_fallback(file_path, TXT_ENCODINGS).splitlines()
        if (row := _parse_line(line)) and row[0][:1].isdigit() and len(row) == expected_cols
    ]
    return _build_frame(rows, file_path, user_id, period, expected_cols - 4)


def load_csv_file(path: str | Path, user_id: str, period: str) -> pd.DataFrame:
    """단일 CSV 로그 파일을 표준 컬럼 DataFrame으로 로드한다."""
    file_path = Path(path)
    frame = _read_csv_with_fallback(file_path)
    if frame.empty:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)

    column_map = _resolve_csv_columns(frame.columns)
    required = {"timestamp_raw", "temp", "humidity", "label_raw"}
    missing = sorted(required - set(column_map))
    if missing:
        raise ValueError(f"Missing required CSV columns {missing} in {file_path}")

    channel_count = sum(1 for col in FSR_COLUMNS if col in column_map)
    if channel_count == 0:
        raise ValueError(f"No pressure channel columns detected in {file_path}")

    out = pd.DataFrame(index=frame.index)
    out["timestamp_raw"] = normalize_timestamp_strings(frame[column_map["timestamp_raw"]])
    for col in FSR_COLUMNS:
        source = column_map.get(col)
        out[col] = frame[source] if source else pd.NA
    out["temp"] = frame[column_map["temp"]]
    out["humidity"] = frame[column_map["humidity"]]
    out["label_raw"] = frame[column_map["label_raw"]].astype("string").str.strip()

    reconstruction_meta = infer_timestamp_metadata(out["timestamp_raw"])
    timestamps = _parse_csv_timestamps(out["timestamp_raw"])
    valid_mask = timestamps.notna()
    out = out.loc[valid_mask].copy()
    timestamps = timestamps.loc[valid_mask]
    if out.empty:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)
    if _needs_duplicate_timestamp_expansion(out["timestamp_raw"]):
        timestamps = _expand_duplicate_minute_timestamps(out["timestamp_raw"], timestamps)

    numeric_cols = [*FSR_COLUMNS, "temp", "humidity"]
    out[numeric_cols] = out[numeric_cols].apply(pd.to_numeric, errors="coerce")
    out["timestamp"] = timestamps
    out["event"], label_clean = _extract_event(out["label_raw"])
    out["label_normalized"] = label_clean.map(normalize_label)
    out["user_id"] = user_id
    out["period"] = period
    out["source_file"] = str(file_path)
    out["log_id"] = file_path.stem
    out["channel_count"] = channel_count
    out["has_fsr5"] = channel_count == 6
    out["timestamp_source"] = reconstruction_meta["timestamp_source"]
    out["reconstruction_method"] = reconstruction_meta["reconstruction_method"]
    out["reconstruction_quality"] = reconstruction_meta["reconstruction_quality"]
    return out[CANONICAL_COLUMNS]


def load_user_data(user_id: str, base_path: str | Path = "data/raw") -> pd.DataFrame:
    """사용자별 원시 로그 파일을 모두 로드하고 session_id를 부여한다."""
    user_path = Path(base_path) / user_id
    frames: list[pd.DataFrame] = []
    for idx, file_path in enumerate(_iter_user_files(user_path)):
        period = _infer_period(file_path, user_path)
        if file_path.suffix.lower() == ".csv":
            frame = load_csv_file(file_path, user_id, period)
        else:
            frame = load_log_file(file_path, user_id=user_id, period=period)
        if frame.empty:
            continue
        frame["session_id"] = f"{user_id}_{idx:04d}"
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=[*CANONICAL_COLUMNS, "session_id"])
    if user_id == "user01" and not data.empty:
        _warn_user01_missing_day(data)
        data["phase"] = data["timestamp"].map(get_user01_phase)
    if not data.empty:
        data = add_dataset_policy_columns(data)
    return data


def _iter_user_files(user_path: Path) -> list[Path]:
    if not user_path.exists():
        return []
    files = [
        path
        for path in user_path.rglob("*")
        if path.is_file() and path.name != ".gitkeep" and path.suffix.lower() in {".txt", ".csv"}
    ]
    return sorted(files)


def _read_text_with_fallback(path: Path, encodings: tuple[str, ...]) -> str:
    last_error: Exception | None = None
    for encoding in encodings:
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise ValueError(f"Could not read {path}")


def _read_csv_with_fallback(path: Path) -> pd.DataFrame:
    last_error: Exception | None = None
    for encoding in CSV_ENCODINGS:
        try:
            return pd.read_csv(
                path,
                encoding=encoding,
                dtype="string",
                keep_default_na=False,
                on_bad_lines="skip",
            )
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise ValueError(f"Could not read CSV {path}")


def _resolve_csv_columns(columns: pd.Index) -> dict[str, str]:
    resolved: dict[str, str] = {}
    for original in columns:
        normalized = _normalize_column_name(str(original))
        fsr_match = re.fullmatch(r"fsr([1-6])(?:\(a[0-5]\))?", normalized)
        if fsr_match:
            resolved[f"fsr{int(fsr_match.group(1)) - 1}"] = str(original)
            continue
        for canonical, pattern in CSV_HEADER_PATTERNS.items():
            if pattern.fullmatch(normalized):
                resolved[canonical] = str(original)
                break
    return resolved


def _normalize_column_name(name: str) -> str:
    return name.strip().lstrip("\ufeff").lower().replace(" ", "")


def _parse_line(line: str) -> list[str]:
    text = line.strip().rstrip('",')
    if '"csvData": "' in text:
        text = text.split('"csvData": "', 1)[1]
    if not text or text.startswith("["):
        return []
    return [part.strip().strip('"') for part in text.split(",")]


def _build_frame(
    rows: list[list[str]], path: Path, user_id: str, period: str, channel_count: int
) -> pd.DataFrame:
    columns = ["timestamp_raw", *FSR_COLUMNS[:channel_count], "temp", "humidity", "label_raw"]
    frame = pd.DataFrame(rows, columns=columns)
    if frame.empty:
        return pd.DataFrame(columns=CANONICAL_COLUMNS)
    if channel_count == 5:
        frame["fsr5"] = pd.NA
    numeric_cols = FSR_COLUMNS + ["temp", "humidity"]
    frame[numeric_cols] = frame[numeric_cols].apply(pd.to_numeric, errors="coerce")
    frame["timestamp"] = _parse_timestamps(frame["timestamp_raw"], path, period)
    frame["event"], label_clean = _extract_event(frame["label_raw"])
    frame["label_normalized"] = label_clean.map(normalize_label)
    frame["user_id"] = user_id
    frame["period"] = period
    frame["source_file"] = str(path)
    frame["log_id"] = path.stem
    frame["channel_count"] = channel_count
    frame["has_fsr5"] = channel_count == 6
    frame["timestamp_source"] = "original_seconds"
    frame["reconstruction_method"] = "none"
    frame["reconstruction_quality"] = pd.NA
    return frame[CANONICAL_COLUMNS]


def _parse_timestamps(values: pd.Series, path: Path, period: str) -> pd.Series:
    values = values.astype("string").str.strip()
    has_year = values.str.slice(0, 4).str.isnumeric()
    if has_year.all():
        return pd.to_datetime(values, errors="raise")
    full_values = values.where(has_year, f"{_infer_year(path, period)}-" + values)
    return pd.to_datetime(full_values, errors="raise")


def _parse_csv_timestamps(values: pd.Series) -> pd.Series:
    return parse_csv_timestamps_strict(values)


def _needs_duplicate_timestamp_expansion(values: pd.Series) -> bool:
    text = normalize_timestamp_strings(values)
    return text.str.fullmatch(r"\d{4}-\d{2}-\d{2} \d{1,2}:\d{2}").all() and text.duplicated().any()


def _expand_duplicate_minute_timestamps(raw_values: pd.Series, timestamps: pd.Series) -> pd.Series:
    return reconstruct_minute_bucket_timestamps(raw_values, timestamps)


def _infer_year(path: Path, period: str) -> int:
    text = " ".join([period, *path.parts])
    if "2026" in text:
        return 2026
    if "2025" in text:
        return 2025
    raise ValueError(f"Cannot infer year for {path}")


def _infer_period(path: Path, user_path: Path) -> str:
    text = "/".join(path.relative_to(user_path).parts[:-1])
    if "수술전" in text or "pre" in text:
        return "pre_surgery"
    if "수술후" in text or "post" in text:
        return "post_surgery"
    return "2026" if "2026" in text else "normal"


def _extract_event(labels: pd.Series) -> tuple[pd.Series, pd.Series]:
    labels = labels.astype("string").fillna("").str.strip()
    event_mask = labels.str.startswith("EVENT:", na=False)
    events = pd.Series(pd.NA, index=labels.index, dtype="object")
    clean = labels.copy()
    if event_mask.any():
        split = labels[event_mask].str.split(n=1)
        events.loc[event_mask] = split.str[0].str.replace("EVENT:", "", regex=False)
        clean.loc[event_mask] = split.str[1].fillna("")
    return events, clean


def _warn_user01_missing_day(frame: pd.DataFrame) -> None:
    missing_day = pd.Timestamp("2025-11-12").date()
    if not frame["timestamp"].dt.date.eq(missing_day).any():
        warnings.warn(
            "user01 has known missing data on 2025-11-12; exclude this day from analyses.",
            stacklevel=2,
        )
