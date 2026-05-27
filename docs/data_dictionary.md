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

## Timestamp Precision Policy

- `seconds-level`: 원래 로그가 초 단위 timestamp를 직접 제공하는 경우
- `minute-level`: 원래 로그가 `YYYY-MM-DD HH:MM` 형태만 제공하는 경우
- `minute-level` raw timestamp는 2초 리샘플링 전에 반드시 integrity report에서 중복도와 gap 구조를 확인해야 한다.
- `minute-level` timestamp를 2초 간격으로 확장한 데이터는 exploratory processing은 가능하지만, 원시 time fidelity 관점에서는 blocking issue로 표시한다.
- `user02`, `user03`의 2초 timestamp는 원본 초 단위 timestamp가 아니라 minute bucket 내부 row order 기반 복원값일 수 있다.

## Timestamp Reconstruction Metadata

- `timestamp_source`
  - `original_seconds`
  - `reconstructed_from_minute`
  - `unknown`
- `reconstruction_method`
  - `none`
  - `minute_bucket_row_order_2s`
- `reconstruction_quality`
  - `safe_reconstruct_2s`
  - `usable_with_caution`
  - `exclude_from_main`
  - `unknown_requires_manual_check`
- `dataset_usage`
  - `main_timeseries_approved`
  - `pragmatic_sequence_allowed`
  - `auxiliary_only`
  - `excluded_from_main`
  - `pending_manual_check`
- `experiment_mode_eligible`
  - `strict_main_timeseries`
  - `pragmatic_sequence_loso`

`reconstruction_quality=exclude_from_main`인 파일/윈도우는 main LOSO 실험에서 제외 권고한다.

## Strict vs Pragmatic Modes

- `strict_main_timeseries`: 원본 초 단위 timestamp가 승인된 대상만 포함한다. 현재는 `user01`만 해당하므로 LOSO는 비활성 상태다.
- `pragmatic_sequence_loso`: `user01`, `user02`, `user03`를 고정 길이 pressure sequence window로 비교하는 실험 모드다.
- `user02`, `user03`의 `w20`, `w30`, `w40`는 row-order 기반 nominal window로 해석해야 하며, 방어 가능한 실시간 20/30/40초 window라고 기술하면 안 된다.
- 논문/보고서 표현은 `fixed-length pressure sequence windows`를 권장한다.

## Movement-Derived Features

`src/features/movement.py`는 다음 base component를 계산한다.

- total pressure: `S(t) = sum(fsr_i)`
- intensity: `mean(abs(diff(S)))`
- variability: `MAD(S)`
- event_frequency: `abs(diff(S))`가 robust threshold를 넘는 비율
- direction_change: 좌우/상하 directional signal의 sign-flip rate
- direction_amount: directional signal 변화량의 평균 절대값
- movement_score: version별 normalized component 가중합
- comfort_score: movement_score에 대한 Gaussian 형태 점수

## Movement Feature Versions

- `v5a`, `v5b`, `v5c`, `v5d`는 현재 저장소에 baseline 원본 수식이 없어서 placeholder replication으로 구현되어 있다.
- 각 version은 동일한 raw component를 쓰되 가중치와 comfort target/sigma가 다르다.
- 이 값들은 `requires verification against baseline code` 상태다.

## Movement Feature Outputs

- `data/processed/{subject}/w20/movement_features_v5a.csv`
- `data/processed/{subject}/w20/movement_features_v5b.csv`
- `data/processed/{subject}/w20/movement_features_v5c.csv`
- `data/processed/{subject}/w20/movement_features_v5d.csv`
- `w30`, `w40`도 동일 구조

## Known Unresolved Issues

- `user02`, `user03` raw CSV는 minute-level timestamp를 사용한다.
- `docs/timestamp_reconstruction_report.md`에서 파일별 reconstruction quality를 반드시 확인해야 한다.
- `mrs_park`는 5채널이라 main 6-channel LOSO에 포함하지 않는다.
- movement version weight는 baseline 원본 코드 확인 전까지 provisional이다.
