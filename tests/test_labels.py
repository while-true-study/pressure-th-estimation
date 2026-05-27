import pytest

from src.data.labels import get_user01_phase, normalize_label


@pytest.mark.parametrize(
    ("raw_label", "expected"),
    [
        ("자리비움", "NM"),
        ("위로이동", "UM"),
        ("아래로이동", "DM"),
        ("좌로이동", "LM"),
        ("우로이동", "RM"),
        ("LM", "LM"),
        ("RM", "RM"),
        ("EVENT:AHON LM", "LM"),
        ("BHSDOWN RM", "RM"),
        ("[NVS] 저장: targetTemperature=30", "[NVS] 저장: targetTemperature=30"),
        ("AUTO_HEATER_ON", "AUTO_HEATER_ON"),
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
