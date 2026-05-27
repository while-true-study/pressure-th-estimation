# Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features

## Overview

This repository contains research code and paper-ready result artifacts for smart bedding pressure-sequence based temperature and humidity estimation. The project studies whether multi-channel pressure signals, movement-derived descriptors, and contact-structure descriptors can support robust regression of environmental temperature and humidity in a bedding context.

The ICFICE 2026 paper associated with this repository is titled:

**Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features**

Raw sensor data is not included in this repository.

## Key Contributions

- A pragmatic pressure-sequence evaluation pipeline for smart bedding temperature and humidity regression.
- A TCN-based raw pressure sequence encoder for multi-channel bedding pressure inputs.
- Movement-derived feature branches for late-fusion regression.
- Contact-structure descriptors, including distributional and geometric pressure-contact features.
- Target-normalized TCN training with subject-balanced sampling at `alpha=0.5`.
- Macro-subject reporting to separate window-weighted accuracy from subject-level robustness.
- A documented data policy that separates second-level timestamp evidence from row-order sequence evidence.

## Repository Structure

```text
configs/
  baseline_replication/       TCN baseline and movement-fusion configs
  contact_experiments/        Representative contact experiment configs
  contact_sweep_alpha05/      Controlled contact sweep configs
docs/                         Research notes, reports, paper package, and result summaries
outputs/                      Small committed summary tables only; generated artifacts are ignored
scripts/                      Dataset checks, training, aggregation, and reporting scripts
src/
  data/                       Loading, preprocessing, timestamp policy, and feature generation
  eval/                       Regression and macro-subject metrics
  features/                   Movement/contact feature utilities
  models/                     TCN and fusion models
  training/                   Dataset, training loop, evaluation, and logging
tests/                        Unit and regression tests
```

If final paper files are tracked, they should be placed under:

```text
papers/icfice2026/
```

Submission confirmation screenshots, emails, and private submission evidence should not be committed.

## Dataset Policy and Limitations

This repository is part of an industry-academic research workflow. Raw and processed sensor data are excluded from version control.

Current data policy:

- `user01` has second-level timestamps and is approved for timestamp-aware evidence.
- `user02` and `user03` lack second-level timestamps.
- `user02` and `user03` are used only as row-order-preserving fixed-length pressure sequences.
- The current evaluation is a pragmatic sequence-based evaluation, not strict LOSO.
- Auxiliary five-channel data is excluded from the main six-channel evidence.

Important wording:

- Use "nominal w20/w30/w40 pressure sequences" or "fixed-length pressure sequences" for the pragmatic evaluation.
- Do not claim strict leave-one-subject-out validation for the current results.
- Do not treat row-order reconstructed sequences as recovered real-time second-level windows.

## Method Overview

The core method uses:

- Multi-channel pressure sequence input.
- A TCN raw pressure encoder.
- A movement-derived feature branch.
- A contact-structure feature branch.
- Late fusion for two-target regression: temperature and humidity.

The main frozen baseline uses raw pressure plus movement-derived features. Contact-structure features are evaluated as auxiliary descriptors for robustness and condition-dependent accuracy gains.

## Experimental Setup

The fixed evaluation policy is:

- Model family: TCN.
- Experiment mode: `baseline_replication_split`.
- Target normalization: enabled.
- Sampling: subject-balanced.
- Sampling alpha: `0.5`.
- Primary nominal condition: `w40 + movement v5d`.
- Device: CUDA when available, with conservative Windows CUDA DataLoader safeguards.

The repository includes runner safeguards for long-running experiments:

- Per-job stdout/stderr logs.
- Early `startup_info.json` creation.
- Incomplete-run detection.
- Optional incomplete-run cleanup.
- Optional job timeout.
- Windows CUDA worker guard: configs may request `num_workers=2`, but effective `num_workers=0` is used on Windows CUDA when multiprocessing worker startup is unsafe.

## Key Results

### Frozen TCN Alpha=0.5 Baseline

Main condition: nominal `w40 + movement v5d`.

| Model | MAE_mean |
|---|---:|
| Raw pressure | 5.7569 |
| Raw + Movement v5d | 5.4536 |

- Micro improvement: `+5.27%`.
- Macro-subject improvement: `+11.25%`.

### Contact-Structure Sweep

The controlled contact sweep evaluated movement+contact fusion across:

- Windows: `w20`, `w30`, `w40`.
- Movement versions: `v5b`, `v5c`, `v5d`.
- Total settings: 9.

Observed result:

- 4 of 9 contact-fusion settings improved both micro and macro MAE.
- The remaining 5 settings mainly improved macro-subject robustness.
- Best micro improvement: `w30/v5c`, `+1.933%`.
- Best macro improvement: `w40/v5b`, `+11.077%`.

Safe interpretation:

**Contact-structure features are robustness-enhancing descriptors with condition-dependent accuracy gains.**

They should not be described as universally improving window-weighted accuracy.

## Reproduction Commands

Install dependencies in a local virtual environment, then run:

```bash
python -m pytest
```

Dataset integrity and timestamp policy checks:

```bash
python scripts/check_dataset_integrity.py
python scripts/validate_timestamp_reconstruction.py
```

Movement feature generation:

```bash
python scripts/build_movement_features.py --subjects user01 user02 user03 --windows 20 30 40 --versions v5a v5b v5c v5d
```

Single dry-run training example:

```bash
python scripts/train_baseline.py --config configs/baseline_replication/tcn_raw.yaml --window 20 --dry-run
```

Representative contact aggregation:

```bash
python scripts/aggregate_contact_secondary.py
python scripts/aggregate_contact_all_representative.py
```

Controlled contact sweep aggregation:

```bash
python scripts/aggregate_contact_sweep_alpha05.py
```

Long training jobs are not required to inspect the committed summary tables and reports.

## Paper Artifacts

Relevant research reports and paper-ready summaries include:

- `docs/frozen_tcn_baseline_alpha05_summary.md`
- `docs/contact_representative_summary.md`
- `docs/contact_sweep_alpha05_results.md`
- `docs/paper_results_package.md`
- `docs/paper_claims_and_limitations.md`
- `outputs/tcn_baseline_sweep_alpha05/paper_table_main.csv`
- `outputs/tcn_baseline_sweep_alpha05/paper_table_comparison.csv`
- `outputs/paper_tables/`

Only small summary tables are tracked from `outputs/`. Generated model checkpoints, per-run predictions, logs, and raw/processed data are ignored.

## What Not to Claim

Do not claim:

- Strict LOSO validation for the current evaluation.
- Completed user-adaptive fine-tuning.
- CNN-BiLSTM experimental results.
- Universal accuracy improvement from contact-structure features.
- Recovery of true second-level timestamps for `user02` or `user03`.
- Main evidence from auxiliary five-channel data.

Appropriate wording:

- "Pragmatic sequence-based evaluation."
- "Row-order-preserving fixed-length pressure sequences."
- "Contact-structure features improve robustness and provide condition-dependent accuracy gains."

## Future Work

- Extend validation to additional timestamp-complete participants.
- Add strict LOSO evaluation when enough timestamp-complete subjects are available.
- Evaluate user-adaptive fine-tuning as a separate controlled study.
- Compare TCN against CNN-BiLSTM and other sequence models in a future experiment.
- Expand contact-structure analysis for a Scopus-level extension with stronger statistical validation.

## Citation

Citation information will be updated after publication.

```bibtex
@inproceedings{donghoon2026smartbeddingth,
  title = {Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features},
  author = {TBD},
  booktitle = {Proceedings of ICFICE 2026},
  year = {2026},
  note = {To appear}
}
```

## Acknowledgment

This work was conducted as part of a smart bedding temperature and humidity estimation research project using pressure-sensor sequence data. Raw data are governed by collaboration and privacy constraints and are not distributed in this repository.

---

# 스마트 침구 압력 시퀀스 기반 온습도 추정 연구

## 개요

이 저장소는 스마트 침구의 다채널 압력 시퀀스를 이용해 온도와 습도를 추정하는 연구 코드를 포함한다. 핵심 목적은 압력 시계열, 움직임 기반 특징, 접촉 구조 특징이 침구 환경의 온습도 회귀 문제에서 어느 정도의 정확도와 강건성을 제공하는지 평가하는 것이다.

ICFICE 2026 논문 제목은 다음과 같다.

**Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features**

원시 센서 데이터는 이 저장소에 포함하지 않는다.

## 주요 기여

- 스마트 침구 압력 시퀀스 기반 온습도 회귀 평가 파이프라인을 구축했다.
- 다채널 압력 입력을 처리하는 TCN 기반 원시 압력 인코더를 사용했다.
- 움직임 기반 특징 분기와 접촉 구조 특징 분기를 late fusion 방식으로 결합했다.
- 온도와 습도 목표값에 대해 target normalization을 적용했다.
- `alpha=0.5` subject-balanced sampling을 사용했다.
- window-weighted 성능과 subject-level 강건성을 구분하기 위해 macro-subject 지표를 함께 보고했다.
- 초 단위 타임스탬프가 있는 데이터와 row-order 기반 시퀀스 데이터를 명확히 구분하는 데이터 정책을 문서화했다.

## 저장소 구조

```text
configs/       실험 설정 파일
docs/          연구 보고서, 논문 패키지, 결과 요약
outputs/       작은 요약 CSV만 추적하며 대형 생성물은 제외
scripts/       데이터 점검, 학습, 집계, 보고서 생성 스크립트
src/           데이터 처리, 특징 추출, 모델, 학습 코드
tests/         단위 테스트와 회귀 테스트
```

최종 논문 파일을 추적해야 하는 경우 다음 경로에 둔다.

```text
papers/icfice2026/
```

투고 확인 화면, 이메일, 제출 증빙 자료는 커밋하지 않는다.

## 데이터 정책과 한계

현재 데이터 정책은 다음과 같다.

- `user01`은 초 단위 타임스탬프가 있어 timestamp-aware 근거로 사용할 수 있다.
- `user02`와 `user03`은 초 단위 타임스탬프가 없다.
- `user02`와 `user03`은 row-order를 보존한 fixed-length pressure sequence로만 사용한다.
- 현재 평가는 pragmatic sequence-based evaluation이며 strict LOSO가 아니다.
- 보조적인 5채널 데이터는 주된 6채널 근거에서 제외한다.

따라서 `user02`와 `user03`에 대해 실제 20/30/40초 구간이 복원되었다고 주장해서는 안 된다. 현재 결과는 명목상 w20/w30/w40 압력 시퀀스 평가로 해석해야 한다.

## 방법 개요

모델은 다음 요소로 구성된다.

- 다채널 압력 시퀀스 입력
- TCN 기반 원시 압력 인코더
- 움직임 기반 특징 분기
- 접촉 구조 특징 분기
- 온도와 습도 회귀를 위한 late fusion

주요 frozen baseline은 raw pressure와 movement v5d를 결합한 TCN 모델이다. 접촉 구조 특징은 보조 설명자로 평가되며, 모든 조건에서 정확도를 높인다고 해석하지 않는다.

## 실험 설정

고정된 실험 정책은 다음과 같다.

- 모델: TCN
- 평가 모드: `baseline_replication_split`
- target normalization 사용
- subject-balanced sampling 사용
- sampling alpha: `0.5`
- 대표 조건: nominal `w40 + movement v5d`
- CUDA 사용 가능 시 CUDA 사용

Windows CUDA 환경에서는 PyTorch DataLoader worker spawn이 불안정할 수 있어, 설정 파일에서 `num_workers=2`를 요청하더라도 실제 실행에서는 안전하게 `num_workers=0`으로 낮출 수 있다. 이 동작은 로그에 기록된다.

## 주요 결과

### Frozen TCN Alpha=0.5 Baseline

대표 조건은 nominal `w40 + movement v5d`이다.

| 모델 | MAE_mean |
|---|---:|
| Raw pressure | 5.7569 |
| Raw + Movement v5d | 5.4536 |

- Micro improvement: `+5.27%`
- Macro-subject improvement: `+11.25%`

### Contact-Structure Sweep

접촉 구조 특징 sweep은 w20/w30/w40과 v5b/v5c/v5d 조합 총 9개 조건에서 수행했다.

- 9개 중 4개 조건은 micro와 macro MAE를 모두 개선했다.
- 나머지 5개 조건은 주로 macro-subject 강건성을 개선했다.
- Best micro improvement: `w30/v5c`, `+1.933%`
- Best macro improvement: `w40/v5b`, `+11.077%`

안전한 해석은 다음과 같다.

**접촉 구조 특징은 subject-level robustness를 높이는 설명자이며, 정확도 개선은 조건에 따라 달라진다.**

## 재현 명령

테스트:

```bash
python -m pytest
```

데이터 정책 점검:

```bash
python scripts/check_dataset_integrity.py
python scripts/validate_timestamp_reconstruction.py
```

단일 dry-run 학습:

```bash
python scripts/train_baseline.py --config configs/baseline_replication/tcn_raw.yaml --window 20 --dry-run
```

접촉 실험 결과 집계:

```bash
python scripts/aggregate_contact_secondary.py
python scripts/aggregate_contact_all_representative.py
python scripts/aggregate_contact_sweep_alpha05.py
```

커밋된 요약 표와 보고서를 확인하는 데에는 장시간 학습을 다시 실행할 필요가 없다.

## 논문 관련 산출물

주요 문서는 다음과 같다.

- `docs/frozen_tcn_baseline_alpha05_summary.md`
- `docs/contact_representative_summary.md`
- `docs/contact_sweep_alpha05_results.md`
- `docs/paper_results_package.md`
- `docs/paper_claims_and_limitations.md`
- `outputs/paper_tables/`

모델 체크포인트, 테스트 예측 파일, 로그, 원시/가공 데이터는 저장소에서 제외한다.

## 주장하지 말아야 할 내용

다음 내용은 현재 저장소의 근거로 주장하면 안 된다.

- strict LOSO 검증 완료
- user-adaptive fine-tuning 완료
- CNN-BiLSTM 결과 확보
- 접촉 구조 특징이 모든 조건에서 정확도를 개선한다는 주장
- `user02`와 `user03`의 초 단위 타임스탬프 복원
- 보조 5채널 데이터를 주된 근거로 사용했다는 주장

## 향후 연구

- 초 단위 타임스탬프가 완전한 참가자 추가 확보
- 충분한 참가자 수 확보 후 strict LOSO 평가
- user-adaptive fine-tuning의 별도 통제 실험
- CNN-BiLSTM 등 다른 시계열 모델과의 비교
- Scopus 확장 논문을 위한 통계 검증과 접촉 구조 분석 강화

## 인용

출판 이후 인용 정보를 갱신할 예정이다.

## 감사의 글

본 연구는 스마트 침구 압력 센서 시퀀스를 이용한 온습도 추정 연구의 일환으로 수행되었다. 원시 데이터는 협력 및 개인정보 보호 제약에 따라 이 저장소에 배포하지 않는다.
