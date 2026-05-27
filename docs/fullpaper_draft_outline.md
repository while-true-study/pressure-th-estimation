# Full Paper Draft Outline

## Recommended Title

Robust Temperature and Humidity Estimation from Smart Bedding Pressure Sequences Using Movement and Contact-Structure Features

## Abstract

Briefly state the smart bedding estimation problem, the use of pressure sequences to estimate temperature and humidity, and the timestamp-limited multi-subject setting. Summarize the TCN fusion approach, movement-derived features, and contact-structure features. Report the frozen nominal `w40 v5d` result: MAE_mean reduced from 5.7569 to 5.4536 and macro_MAE_mean reduced from 7.1321 to 6.3300. State that contact features improved macro-subject robustness in representative settings but did not consistently improve micro MAE.

## I. Introduction

- Motivation: non-invasive environmental and state estimation in smart bedding.
- Challenge: pressure sequences vary by subject, posture, and contact structure.
- Constraint: timestamp-limited logs require pragmatic sequence-based evaluation.
- Contributions: TCN fusion, contact-structure features, micro and macro-subject evaluation.

## II. Dataset and Preprocessing

- Describe users and pressure sequence logs.
- Explain timestamp policy and excluded or auxiliary data at a high level.
- Use the required User02/User03 limitation wording.
- Define fixed-length pressure sequence windows and nominal window labels.

## III. Proposed Method

- Present raw pressure TCN encoder.
- Present movement-derived features.
- Present contact-structure features: entropy, center of pressure, contact area, pressure concentration.
- Present feature fusion and prediction heads for temperature and humidity.

## IV. Experimental Setup

- State pragmatic sequence-based evaluation.
- State frozen TCN baseline policy: target normalization, subject-balanced sampling, `alpha=0.5`.
- Define micro MAE and macro-subject MAE.
- State that no user-adaptive fine-tuning or CNN-BiLSTM experiment is claimed.

## V. Results and Discussion

- Table 2: movement baseline, especially nominal `w40 v5d`.
- Table 3: contact representative comparisons.
- Discuss micro vs macro interpretation.
- Include senior baseline wording.
- Include optional broader contact sweep placeholder if final sweep files remain unavailable.

## VI. Conclusion

- Summarize movement fusion improvement.
- Summarize contact features as macro-subject robustness support.
- Reiterate timestamp limitation and future work with second-level logs and broader validation.

## Captions

- Fig. 1: Proposed raw, movement, and contact fusion framework.
- Table 1: Dataset usage and timestamp policy.
- Table 2: Frozen TCN baseline results.
- Table 3: Representative contact fusion results.
- Table 4: Limitations and safe interpretation.
