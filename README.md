# Pressure-Based Temperature & Humidity Estimation

## Overview

Smart bedding pressure sensor based temperature and humidity regression research project.

## Project Structure

## Progress

- [x] Project scaffold and CI setup
- [x] Multi-period data loader (user01, mrs_park)
- [x] Label mapping verification (Korean ↔ DM/NM/UM/LM/RM)
- [x] Data dictionary and subject timeline
- [x] Phase-based analysis (sensor change at 2026-01-25 confirmed)
- [ ] Contact structure features (entropy, CoP, area, concentration)
- [ ] Movement features (replicating baseline v5a~v5d)
- [ ] Preprocessing & windowing pipeline
- [ ] Model implementation (TCN, CNN-BiLSTM, Fusion)
- [ ] LOSO + user-adaptive fine-tuning
- [ ] Statistical validation
- [ ] Paper writing

## Installation

## Development setup

```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
nbstripout --install
```

`nbstripout --install` must be run before committing notebooks to prevent output leakage.

## Data

⚠️ This repository is part of an industry-academic collaboration.
Raw sensor data is NOT included and must be obtained through proper agreements.

## Usage

## Citation

## License
