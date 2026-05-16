import pytest

from src.data.labels import get_user01_phase, normalize_label


@pytest.mark.parametrize(
    ("raw_label", "expected"),
    [
        ("자리비움", "EMPTY"),
        ("위로이동", "MOVE_UP"),
        ("아래로이동", "MOVE_DOWN"),
        ("좌로이동", "MOVE_LEFT"),
        ("우로이동", "MOVE_RIGHT"),
        ("LM", "MOVE_LEFT"),
        ("RM", "MOVE_RIGHT"),
        ("EVENT:AHON LM", "MOVE_LEFT"),
        ("BHSDOWN RM", "MOVE_RIGHT"),
    ],
)
def test_normalize_label(raw_label: str, expected: str) -> None:
    assert normalize_label(raw_label) == expected


@pytest.mark.parametrize(
    ("timestamp", "expected"),
    [
        ("2025-08-31 23:59:59", "phase_1_pre_emergency"),
        ("2025-09-01 00:00:00", "phase_2_pre_surgery"),
        ("2025-10-28 23:59:59", "phase_2_pre_surgery"),
        ("2025-10-29 00:00:00", "phase_3_post_surgery_acute"),
        ("2025-11-05 23:59:59", "phase_3_post_surgery_acute"),
        ("2025-11-06 00:00:00", "phase_4_post_surgery_recov"),
        ("2026-01-25 00:00:00", "phase_5_sensor_changed"),
        ("2026-03-04 00:00:00", "phase_6_recovered"),
        ("2026-11-18 00:00:00", "phase_7_heating"),
    ],
)
def test_get_user01_phase(timestamp: str, expected: str) -> None:
    assert get_user01_phase(timestamp) == expected
