from __future__ import annotations

import pandas as pd

KOREAN_TO_NORMALIZED = {
    "자리비움": "NM",
    "위로이동": "UM",
    "아래로이동": "DM",
    "좌로이동": "LM",
    "우로이동": "RM",
}

CODE_TO_NORMALIZED = {
    "NM": "NM",
    "UM": "UM",
    "DM": "DM",
    "LM": "LM",
    "RM": "RM",
}

MOVEMENT_LABELS = set(KOREAN_TO_NORMALIZED) | set(CODE_TO_NORMALIZED)

# EVENT 라벨은 모델 입력에는 사용하지 않으나 메타정보로 보존한다.
EVENT_CODES = {
    "WSTOP": "물없음정지",
    "FOH": "과열강제OFF",
    "FOF": "강제OFF",
    "FON": "강제ON",
    "AHON": "자동히터ON",
    "AHOF": "자동히터OFF",
    "BCSUP": "냉각버스트단계상승",
    "BHSDOWN": "가열버스트단계하강",
    "BHNTSDOWN": "목표온도근처가열버스트단계하강",
    "STEMP": "목표온도설정",
    "SLIMIT": "상한설정",
    "SMINLIMIT": "하한설정",
    "AIDONE": "AI제어완료",
    "AIHON": "AI히터ON",
    "AMODE": "자동모드",
    "MMODE": "수동모드",
    "MOF": "수동OFF",
    "MON": "수동ON",
    "AUTO_HEATER_ON": "자동히터ON",
    "AUTO_HEATER_OFF": "자동히터OFF",
    "BURST_COLD_STEP_UP": "냉각버스트단계상승",
    "BURST_HOT_STEP_DOWN": "가열버스트단계하강",
    "BURST_HOT_NEAR_TARGET_STEP_DOWN": "목표온도근처가열버스트단계하강",
    "SET_CHATIDS": "알림채팅ID설정",
    "SET_TEMP": "목표온도설정",
    "SET_LIMIT": "상한설정",
    "SET_MIN_LIMIT": "하한설정",
    "MANUAL_MODE": "수동모드",
    "MANUAL_ON": "수동ON",
    "MANUAL_OFF": "수동OFF",
}

# 임상/하드웨어 이벤트는 phase 분리에 사용한다.
USER01_TIMELINE = [
    ("2025-09-01", "emergency"),
    ("2025-10-29", "surgery"),
    ("2025-11-05", "catheter_removed"),
    ("2025-11-12", "data_missing"),
    ("2026-01-25", "sensor_changed"),
    ("2026-03-04", "fully_recovered"),
    ("2026-03-30", "diabetes_med_increased"),
    ("2026-11-18", "heater_started"),
    ("2026-12-17", "log_format_changed"),
]


def get_user01_phase(timestamp: object) -> str:
    """user01의 timestamp가 어느 phase에 속하는지 반환한다."""
    ts = pd.Timestamp(timestamp)
    if ts < pd.Timestamp("2025-09-01"):
        return "phase_1_pre_emergency"
    if ts < pd.Timestamp("2025-10-29"):
        return "phase_2_pre_surgery"
    if ts < pd.Timestamp("2025-11-06"):
        return "phase_3_post_surgery_acute"
    if ts < pd.Timestamp("2026-01-25"):
        return "phase_4_post_surgery_recov"
    if ts < pd.Timestamp("2026-03-04"):
        return "phase_5_sensor_changed"
    if ts < pd.Timestamp("2026-11-18"):
        return "phase_6_recovered"
    return "phase_7_heating"


def normalize_label(raw_label: object) -> str:
    """자세 라벨만 NM/UM/DM/LM/RM로 정규화하고 시스템 라벨은 그대로 둔다."""
    label = _strip_event(str(raw_label).strip())
    return (KOREAN_TO_NORMALIZED | CODE_TO_NORMALIZED).get(label, label)


def _strip_event(label: str) -> str:
    if not label:
        return ""
    parts = label.split()
    for token in reversed(parts):
        if token in MOVEMENT_LABELS:
            return token
    return label
