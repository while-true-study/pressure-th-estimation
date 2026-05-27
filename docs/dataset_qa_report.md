# Dataset QA Report

## User02/User03 CSV Inspection

- `user02`: comma-delimited CSV with BOM header `TS(YYYY-MM-DD HH:MM), FSR1(A0) ... FSR6(A5), Temp(℃), Hum(%), Event`.
- `user03`: same column layout and delimiter as `user02`.
- Encoding: most files are `utf-8-sig`; `user2_20251008_log.csv` requires `cp949` fallback.
- Timestamp column stores minute-resolution strings such as `2025-10-05 0:50`.
- Pressure columns are six channels (`FSR1(A0)` through `FSR6(A5)`).
- Posture labels are Korean strings in `Event`; some rows include `EVENT:* posture` combinations.
- NVS/system rows are mixed into at least `user03` and are skipped by invalid-timestamp filtering.

## Subject Summaries

### user01

- Raw file count: 152
- Detected columns: timestamp, user_id, period, source_file, log_id, channel_count, has_fsr5, timestamp_source, reconstruction_method, reconstruction_quality, fsr0, fsr1, fsr2, fsr3, fsr4, fsr5, temp, humidity, label_raw, label_normalized, event, session_id, phase, dataset_usage, exclusion_reason, experiment_mode_eligible
- Raw rows: 2240597
- Rows after preprocessing: 3151905
- Session count: 2474
- Window counts: w20=554386, w30=389582, w40=268573
- Temperature stats: {"min": 17.0, "mean": 25.82, "max": 31.0, "std": 1.777}
- Humidity stats: {"min": 15.0, "mean": 27.03, "max": 80.0, "std": 9.882}
- FSR stats:
  - fsr0: {"min": 0.0, "mean": 189.428, "max": 4095.0, "std": 545.136}
  - fsr1: {"min": 0.0, "mean": 869.653, "max": 4095.0, "std": 1191.811}
  - fsr2: {"min": 0.0, "mean": 1637.436, "max": 4095.0, "std": 1630.246}
  - fsr3: {"min": 0.0, "mean": 107.836, "max": 4095.0, "std": 507.093}
  - fsr4: {"min": 0.0, "mean": 605.798, "max": 4095.0, "std": 981.964}
  - fsr5: {"min": 0.0, "mean": 655.676, "max": 4095.0, "std": 1089.195}
- Label distribution: {"LM": 1505513, "RM": 357472, "UM": 168630, "NM": 141875, "DM": 67078, "BHSDOWN": 16, "AHOF": 4, "BCSUP": 3, "STEMP": 3, "AHON": 2, "SLIMIT": 1}
- Warnings: ["user01 phase_5 onward includes known sensor replacement.", "Abnormal raw temperature values were clipped/interpolated.", "Abnormal raw humidity values were clipped/interpolated."]

### user02

- Raw file count: 7
- Detected columns: timestamp, user_id, period, source_file, log_id, channel_count, has_fsr5, timestamp_source, reconstruction_method, reconstruction_quality, fsr0, fsr1, fsr2, fsr3, fsr4, fsr5, temp, humidity, label_raw, label_normalized, event, session_id, dataset_usage, exclusion_reason, experiment_mode_eligible
- Raw rows: 71370
- Rows after preprocessing: 90335
- Session count: 7
- Window counts: w20=16423, w30=11602, w40=8037
- Temperature stats: {"min": 24.0, "mean": 27.285, "max": 32.0, "std": 1.719}
- Humidity stats: {"min": 38.0, "mean": 53.29, "max": 71.0, "std": 7.289}
- FSR stats:
  - fsr0: {"min": 0.0, "mean": 473.124, "max": 3604.0, "std": 994.287}
  - fsr1: {"min": 0.0, "mean": 1366.245, "max": 4095.0, "std": 1535.482}
  - fsr2: {"min": 0.0, "mean": 254.342, "max": 4095.0, "std": 801.827}
  - fsr3: {"min": 0.0, "mean": 214.091, "max": 4095.0, "std": 781.905}
  - fsr4: {"min": 0.0, "mean": 2659.664, "max": 4095.0, "std": 1847.712}
  - fsr5: {"min": 0.0, "mean": 45.758, "max": 4095.0, "std": 310.07}
- Label distribution: {"DM": 37338, "RM": 16079, "LM": 8539, "NM": 4419, "UM": 4386, "": 609}
- Warnings: []

### user03

- Raw file count: 7
- Detected columns: timestamp, user_id, period, source_file, log_id, channel_count, has_fsr5, timestamp_source, reconstruction_method, reconstruction_quality, fsr0, fsr1, fsr2, fsr3, fsr4, fsr5, temp, humidity, label_raw, label_normalized, event, session_id, dataset_usage, exclusion_reason, experiment_mode_eligible
- Raw rows: 107256
- Rows after preprocessing: 152724
- Session count: 15
- Window counts: w20=22044, w30=15516, w40=10722
- Temperature stats: {"min": 26.0, "mean": 29.552, "max": 34.0, "std": 1.006}
- Humidity stats: {"min": 42.0, "mean": 50.439, "max": 72.0, "std": 3.938}
- FSR stats:
  - fsr0: {"min": 0.0, "mean": 16.817, "max": 4095.0, "std": 238.092}
  - fsr1: {"min": 0.0, "mean": 793.372, "max": 4095.0, "std": 1316.45}
  - fsr2: {"min": 0.0, "mean": 1380.692, "max": 4095.0, "std": 1712.225}
  - fsr3: {"min": 0.0, "mean": 950.618, "max": 4095.0, "std": 1628.511}
  - fsr4: {"min": 0.0, "mean": 1131.083, "max": 4095.0, "std": 1713.433}
  - fsr5: {"min": 0.0, "mean": 206.066, "max": 4095.0, "std": 822.45}
- Label distribution: {"LM": 42164, "NM": 27823, "RM": 24041, "DM": 8831, "UM": 4027, "": 370}
- Warnings: ["Abnormal raw temperature values were clipped/interpolated.", "Abnormal raw humidity values were clipped/interpolated."]

### mrs_park

- Raw file count: 11
- Detected columns: timestamp, user_id, period, source_file, log_id, channel_count, has_fsr5, timestamp_source, reconstruction_method, reconstruction_quality, fsr0, fsr1, fsr2, fsr3, fsr4, fsr5, temp, humidity, label_raw, label_normalized, event, session_id, dataset_usage, exclusion_reason, experiment_mode_eligible
- Raw rows: 148122
- Rows after preprocessing: 193849
- Session count: 30
- Window counts: w20=23418, w30=16501, w40=11394
- Temperature stats: {"min": 26.0, "mean": 29.015, "max": 34.0, "std": 1.18}
- Humidity stats: {"min": 29.0, "mean": 52.409, "max": 71.0, "std": 5.152}
- FSR stats:
  - fsr0: {"min": 0.0, "mean": 810.398, "max": 4095.0, "std": 1408.93}
  - fsr1: {"min": 0.0, "mean": 989.491, "max": 4095.0, "std": 1563.297}
  - fsr2: {"min": 0.0, "mean": 688.781, "max": 4095.0, "std": 1451.985}
  - fsr3: {"min": 0.0, "mean": 852.075, "max": 4095.0, "std": 1522.969}
  - fsr4: {"min": 0.0, "mean": 162.492, "max": 4095.0, "std": 734.821}
  - fsr5: n/a
- Label distribution: {"NM": 57415, "LM": 42279, "RM": 24545, "UM": 12602, "DM": 11102, "50": 95, "48": 56, "51": 24, "": 2, "우로이동.": 1, "68": 1}
- Warnings: ["Missing pressure channels detected.", "Abnormal raw temperature values were clipped/interpolated.", "Abnormal raw humidity values were clipped/interpolated."]

## Split Summaries

- Strict main approved subjects: {"user01": 1212541}
- Pragmatic sequence eligible subjects: {"user01": 1212541, "user02": 30788, "user03": 17852}
- Pending/unvalidated LOSO subjects: {"user01": 1212541, "user02": 36062, "user03": 48282}
- Auxiliary subjects: {"mrs_park": 51313, "user01_v1": 647441, "user01_v2": 565100}
- Strict main available: False
- Strict main warning: Main LOSO is not available because fewer than 2 approved subjects exist.
- Pragmatic sequence available: True
- Pragmatic sequence warning: User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.
- Pragmatic sequence test subjects: ["user01", "user02", "user03"]
- Pending LOSO test subjects: ["user01", "user02", "user03"]
- Auxiliary split summary: {"subject_counts": {"mrs_park": 51313, "user01_v1": 647441, "user01_v2": 565100}, "phase_counts": [{"aux_subject_id": "user01_v1", "phase": "phase_1_pre_emergency", "windows": 24870}, {"aux_subject_id": "user01_v1", "phase": "phase_2_pre_surgery", "windows": 709}, {"aux_subject_id": "user01_v1", "phase": "phase_3_post_surgery_acute", "windows": 3277}, {"aux_subject_id": "user01_v1", "phase": "phase_4_post_surgery_recov", "windows": 618585}, {"aux_subject_id": "user01_v2", "phase": "phase_5_sensor_changed", "windows": 322502}, {"aux_subject_id": "user01_v2", "phase": "phase_6_recovered", "windows": 242598}]}
