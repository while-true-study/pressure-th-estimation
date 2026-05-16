# Data Dictionary

## Label Codes

### Movement Labels (5 types)

- UM (위로이동, MOVE_UP): 센서 합 기준 위쪽 이동
- DM (아래로이동, MOVE_DOWN): 센서 합 기준 아래쪽 이동
- RM (오른쪽으로이동, MOVE_RIGHT): 센서 합 기준 오른쪽 이동
- LM (왼쪽으로이동, MOVE_LEFT): 센서 합 기준 왼쪽 이동
- NM (자리비움, EMPTY): 6개 센서 모두 점유 기준 미만

### Control/Event Labels (24 types)

모델 입력 라벨로는 사용하지 않고, 온습도 제어 상태 및 로그 메타정보로 보존한다.

| Code | Korean Description | Notes |
|------|--------------------|-------|
| WSTOP | 물없음정지 | Water stop |
| FOH | 과열강제OFF | Forced off by overheating |
| FOF | 강제OFF | Forced off |
| FON | 강제ON | Forced on |
| AHON | 자동히터ON | Auto heater on |
| AHOF | 자동히터OFF | Auto heater off |
| BCSUP | 냉각버스트단계상승 | Burst cold step up |
| BHSDOWN | 가열버스트단계하강 | Burst hot step down |
| BHNTSDOWN | 목표온도근처가열버스트단계하강 | Burst hot near-target step down |
| STEMP | 목표온도설정 | Set temperature |
| SLIMIT | 상한설정 | Set limit |
| SMINLIMIT | 하한설정 | Set minimum limit |
| AIDONE | AI제어완료 | AI control done |
| AIHON | AI히터ON | AI heater on |
| AMODE | 자동모드 | Auto mode |
| MMODE | 수동모드 | Manual mode |
| MOF | 수동OFF | Manual off |
| MON | 수동ON | Manual on |
| AUTO_HEATER_ON | 자동히터ON | Long-form event code |
| AUTO_HEATER_OFF | 자동히터OFF | Long-form event code |
| BURST_COLD_STEP_UP | 냉각버스트단계상승 | Long-form event code |
| BURST_HOT_STEP_DOWN | 가열버스트단계하강 | Long-form event code |
| BURST_HOT_NEAR_TARGET_STEP_DOWN | 목표온도근처가열버스트단계하강 | Long-form event code |
| SET_CHATIDS | 알림채팅ID설정 | Notification chat id setting |

## Subject Timeline (user01)

| Date | Event | Impact on Analysis |
|------|-------|---------------------|
| 2025.09.01 02:10 | 급성 요도폐색 응급실 | 임상 상태 변화 |
| 2025.10.29 | 전립선 수술 (180g 제거) | 자세 분포 변화 (좌/우 반전) |
| 2025.11.05 | 소변줄 제거 | 회복 단계 시작 |
| 2025.11.12 | 데이터 누락 | 해당일 분석 제외 |
| 2026.01.25 | **압력센서 변경** | ⚠️ 하드웨어 변경 — 분포 시프트 |
| 2026.03.04 | 완치 판정 | - |
| 2026.03.30 | 당뇨약 2배 처방 | - |
| 2026.11.18 | 실내 보일러 가동 | T/H 라벨 분포 시프트 |
| 2026.12.17 | 로그파일 문자 압축 | 라벨 형식 변경 |

## Phase Definition

| Phase | Range | Description |
|-------|-------|-------------|
| phase_1_pre_emergency | ~2025.09.01 | 응급실 이전 |
| phase_2_pre_surgery | 2025.09.01~2025.10.28 | 응급실 후 수술 전 |
| phase_3_post_surgery_acute | 2025.10.29~2025.11.05 | 수술 후 회복 초기 |
| phase_4_post_surgery_recov | 2025.11.06~2026.01.24 | 회복기 (센서 변경 전) |
| phase_5_sensor_changed | 2026.01.25~2026.03.03 | 센서 변경 후 |
| phase_6_recovered | 2026.03.04~2026.11.17 | 완치 후 |
| phase_7_heating | 2026.11.18~ | 보일러 가동 |
