from pathlib import Path
import warnings

import pandas as pd

from src.data.labels import get_user01_phase, normalize_label

FSR_COLUMNS = [f"fsr{i}" for i in range(6)]

def load_log_file(path: str | Path, user_id: str, period: str) -> pd.DataFrame:
    """단일 원시 로그 파일을 표준 컬럼 DataFrame으로 로드한다."""
    file_path = Path(path)
    expected_cols = 9 if user_id == "mrs_park" else 10
    rows = [
        row for line in file_path.read_text(encoding="utf-8").splitlines()
        if (row := _parse_line(line)) and row[0][:1].isdigit() and len(row) == expected_cols
    ]
    return _build_frame(rows, file_path, user_id, period, expected_cols - 4)

def load_user_data(user_id: str, base_path: str | Path = "data/raw") -> pd.DataFrame:
    """사용자별 원시 로그 파일을 모두 로드하고 session_id를 부여한다."""
    user_path = Path(base_path) / user_id
    frames: list[pd.DataFrame] = []
    for idx, file_path in enumerate(sorted(user_path.rglob("*.txt"))):
        frame = load_log_file(file_path, user_id, _infer_period(file_path, user_path))
        if frame.empty:
            continue
        frame["session_id"] = f"{user_id}_{idx:04d}"
        frames.append(frame)
    data = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if user_id == "user01" and not data.empty:
        _warn_user01_missing_day(data)
        data["phase"] = data["timestamp"].map(get_user01_phase)
    return data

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
        return frame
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
    frame["channel_count"] = channel_count
    frame["has_fsr5"] = channel_count == 6
    ordered = [
        "timestamp", "user_id", "period", "source_file", "channel_count", "has_fsr5",
        *FSR_COLUMNS, "temp", "humidity", "label_raw", "label_normalized", "event",
    ]
    return frame[ordered]

def _parse_timestamps(values: pd.Series, path: Path, period: str) -> pd.Series:
    has_year = values.str.slice(0, 4).str.isnumeric()
    if has_year.all():
        return pd.to_datetime(values, errors="raise")
    full_values = values.where(has_year, f"{_infer_year(path, period)}-" + values)
    return pd.to_datetime(full_values, errors="raise")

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
    event_mask = labels.str.startswith("EVENT:", na=False)
    events = pd.Series(pd.NA, index=labels.index, dtype="object")
    clean = labels.copy()
    if event_mask.any():
        split = labels[event_mask].str.split(n=1)
        events.loc[event_mask] = split.str[0].str.replace("EVENT:", "", regex=False)
        clean.loc[event_mask] = split.str[1]
    return events, clean

def _warn_user01_missing_day(frame: pd.DataFrame) -> None:
    missing_day = pd.Timestamp("2025-11-12").date()
    if not frame["timestamp"].dt.date.eq(missing_day).any():
        warnings.warn(
            "user01 has known missing data on 2025-11-12; exclude this day from analyses.",
            stacklevel=2,
        )
