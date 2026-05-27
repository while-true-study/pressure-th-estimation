# Baseline Replication Policy

## Split Mode

- `baseline_replication_split` is a grouped train/val/test split, not LOSO.
- It uses pragmatic-eligible data from `user01`, `user02`, and `user03`.
- It differs from `pragmatic_sequence_loso` because the split unit is log/session group rather than subject hold-out.
- Included subjects: ["user01", "user02", "user03"]
- Excluded files: ["user2_20251008_log.csv", "user3_20251009_log.csv", "user3_20251010_log.csv", "user3_20251011_log.csv", "user3_20251012_log.csv"]
- Target ratios: {"train": 0.69, "val": 0.152, "test": 0.158}
- Warning: User02/User03 use row-order-based sequence windows due to missing second-level timestamps. Window duration is not guaranteed.

## Interpretation

- `user01` windows retain real-time interpretation.
- `user02` and `user03` windows must be described as fixed-length pressure sequence windows or nominal windows.
- This split is intended to mirror the senior paper's grouped train/val/test workflow, not to replace strict time-series validation.

## Window Counts

### w20

- Current counts: {"train": 397362, "val": 86856, "test": 92353}
- Senior paper counts: {"train": 69310, "val": 15299, "test": 15831}
- Current subject counts: {"train": {"user01": 382037, "user02": 9687, "user03": 5638}, "val": {"user01": 84686, "user02": 2170}, "test": {"user01": 87663, "user02": 2169, "user03": 2521}}
- Current group counts: {"train": 104, "val": 27, "test": 29}

### w30

- Current counts: {"train": 279730, "val": 60769, "test": 64723}
- Senior paper counts: {"train": 43316, "val": 9560, "test": 9896}
- Current subject counts: {"train": {"user01": 268905, "user02": 6851, "user03": 3974}, "val": {"user01": 59245, "user02": 1524}, "test": {"user01": 61432, "user02": 1531, "user03": 1760}}
- Current group counts: {"train": 104, "val": 27, "test": 29}

### w40

- Current counts: {"train": 193135, "val": 41744, "test": 44509}
- Senior paper counts: {"train": 34669, "val": 7651, "test": 7924}
- Current subject counts: {"train": {"user01": 185637, "user02": 4755, "user03": 2743}, "val": {"user01": 40699, "user02": 1045}, "test": {"user01": 42237, "user02": 1056, "user03": 1216}}
- Current group counts: {"train": 104, "val": 27, "test": 29}

## Senior Paper Comparison

### w20

- `train`: current=397362, senior=69310, ratio_diff=4.733
- `val`: current=86856, senior=15299, ratio_diff=4.677
- `test`: current=92353, senior=15831, ratio_diff=4.834
- Likely causes of difference:
- excluded User02/User03 files under the conservative timestamp policy
- current preprocessing and filtering may differ from the senior pipeline
- augmentation groups (`raw/aug1/aug2`) are not currently present in this repository build
- timestamp-limited pragmatic policy prevents treating User02/User03 as true real-time windows

### w30

- `train`: current=279730, senior=43316, ratio_diff=5.458
- `val`: current=60769, senior=9560, ratio_diff=5.357
- `test`: current=64723, senior=9896, ratio_diff=5.540
- Likely causes of difference:
- excluded User02/User03 files under the conservative timestamp policy
- current preprocessing and filtering may differ from the senior pipeline
- augmentation groups (`raw/aug1/aug2`) are not currently present in this repository build
- timestamp-limited pragmatic policy prevents treating User02/User03 as true real-time windows

### w40

- `train`: current=193135, senior=34669, ratio_diff=4.571
- `val`: current=41744, senior=7651, ratio_diff=4.456
- `test`: current=44509, senior=7924, ratio_diff=4.617
- Likely causes of difference:
- excluded User02/User03 files under the conservative timestamp policy
- current preprocessing and filtering may differ from the senior pipeline
- augmentation groups (`raw/aug1/aug2`) are not currently present in this repository build
- timestamp-limited pragmatic policy prevents treating User02/User03 as true real-time windows
