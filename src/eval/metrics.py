from __future__ import annotations

import math

import numpy as np


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    abs_err = np.abs(y_pred - y_true)
    sq_err = np.square(y_pred - y_true)
    mae_t = float(abs_err[:, 0].mean())
    mae_h = float(abs_err[:, 1].mean())
    rmse_t = float(math.sqrt(sq_err[:, 0].mean()))
    rmse_h = float(math.sqrt(sq_err[:, 1].mean()))
    return {
        "MAE_T": mae_t,
        "MAE_H": mae_h,
        "RMSE_T": rmse_t,
        "RMSE_H": rmse_h,
        "MAE_mean": float((mae_t + mae_h) / 2.0),
        "RMSE_mean": float((rmse_t + rmse_h) / 2.0),
    }


def macro_subject_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    subject_ids: list[str] | np.ndarray,
) -> dict[str, float]:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    subject_arr = np.asarray(subject_ids)
    unique_subjects = [str(subject) for subject in np.unique(subject_arr)]
    if y_true.shape[0] != subject_arr.shape[0]:
        raise ValueError("subject_ids length must match y_true rows")
    per_subject = []
    for subject in unique_subjects:
        mask = subject_arr.astype(str) == subject
        per_subject.append(regression_metrics(y_true[mask], y_pred[mask]))
    keys = ["MAE_T", "MAE_H", "RMSE_T", "RMSE_H", "MAE_mean", "RMSE_mean"]
    macro = {f"macro_{key}": float(np.mean([metrics[key] for metrics in per_subject])) for key in keys}
    macro["macro_subject_count"] = float(len(unique_subjects))
    return macro


def improvement_pct(candidate: float, baseline: float) -> float:
    if baseline == 0:
        raise ValueError("baseline must be non-zero")
    return float((baseline - candidate) / baseline * 100.0)
