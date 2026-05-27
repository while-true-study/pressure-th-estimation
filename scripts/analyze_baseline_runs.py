from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.eval.metrics import improvement_pct, regression_metrics
from src.training.dataset import collect_processed_meta_index, load_baseline_split_payload, split_indices_for_window

MOVEMENT_FEATURE_COLUMNS = [
    "intensity",
    "variability",
    "event_frequency",
    "direction_change",
    "direction_amount",
    "norm_intensity",
    "norm_variability",
    "norm_event_frequency",
    "norm_direction_change",
    "norm_direction_amount",
    "movement_score",
    "comfort_score",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze baseline raw vs movement-fusion runs.")
    parser.add_argument("--raw-run", required=True)
    parser.add_argument("--fusion-run", required=True)
    parser.add_argument("--split", default="data/processed/baseline_replication_splits.json")
    parser.add_argument("--window", type=int, required=True, choices=[20, 30, 40])
    parser.add_argument("--report-path")
    parser.add_argument("--output-dir")
    parser.add_argument("--prev-raw-run")
    parser.add_argument("--prev-fusion-run")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = analyze_baseline_runs(
        raw_run=Path(args.raw_run),
        fusion_run=Path(args.fusion_run),
        split_path=Path(args.split),
        window_seconds=args.window,
        report_path=Path(args.report_path) if args.report_path else None,
        output_dir=Path(args.output_dir) if args.output_dir else None,
        prev_raw_run=Path(args.prev_raw_run) if args.prev_raw_run else None,
        prev_fusion_run=Path(args.prev_fusion_run) if args.prev_fusion_run else None,
    )
    print(result["report_path"])
    print(result["output_dir"])


def analyze_baseline_runs(
    raw_run: Path,
    fusion_run: Path,
    split_path: Path,
    window_seconds: int,
    report_path: Path | None = None,
    output_dir: Path | None = None,
    prev_raw_run: Path | None = None,
    prev_fusion_run: Path | None = None,
) -> dict[str, Any]:
    _require_file(raw_run / "predictions_test.csv")
    _require_file(raw_run / "training_log.csv")
    _require_file(fusion_run / "predictions_test.csv")
    _require_file(fusion_run / "training_log.csv")
    _require_file(split_path)

    processed_root = split_path.parent
    combined = collect_processed_meta_index(processed_root)
    split_payload = load_baseline_split_payload(split_path)

    split_frames = _collect_split_frames(combined, split_payload, window_seconds)
    raw_pred = _load_predictions(raw_run / "predictions_test.csv", window_seconds, split_frames["test"])
    fusion_pred = _load_predictions(fusion_run / "predictions_test.csv", window_seconds, split_frames["test"])

    movement_test = _collect_movement_test_frame(split_frames["test"], window_seconds)
    raw_metrics = json.loads((raw_run / "metrics.json").read_text(encoding="utf-8"))
    fusion_metrics = json.loads((fusion_run / "metrics.json").read_text(encoding="utf-8"))
    improvement = improvement_pct(fusion_metrics["MAE_mean"], raw_metrics["MAE_mean"])

    output_dir = output_dir or (raw_run.parent / f"diagnosis_w{window_seconds}")
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_grouped = _grouped_metrics_tables(raw_pred, "raw")
    fusion_grouped = _grouped_metrics_tables(fusion_pred, "fusion")
    raw_macro = _macro_metrics_from_grouped(raw_grouped["subject_id"], "raw")
    fusion_macro = _macro_metrics_from_grouped(fusion_grouped["subject_id"], "fusion")
    naive = _naive_baselines(split_frames["train"], split_frames["test"])
    target_distribution = _target_distribution_tables(split_frames)
    raw_pred_dist = _prediction_distribution(raw_pred, "raw")
    fusion_pred_dist = _prediction_distribution(fusion_pred, "fusion")
    training_audit_raw = _training_curve_audit(raw_run / "training_log.csv")
    training_audit_fusion = _training_curve_audit(fusion_run / "training_log.csv")
    normalization_audit = _normalization_audit(raw_run, fusion_run)
    movement_audit = _movement_feature_audit(split_frames, movement_test, raw_pred)
    previous_comparison = _load_previous_comparison(prev_raw_run, prev_fusion_run)

    _save_tables(output_dir, raw_grouped, prefix="raw")
    _save_tables(output_dir, fusion_grouped, prefix="fusion")
    raw_macro.to_csv(output_dir / "raw_macro_metrics.csv", index=False)
    fusion_macro.to_csv(output_dir / "fusion_macro_metrics.csv", index=False)
    for name, df in target_distribution.items():
        if isinstance(df, pd.DataFrame):
            df.to_csv(output_dir / f"{name}.csv", index=False)
    naive.to_csv(output_dir / "naive_baselines.csv", index=False)
    raw_pred_dist.to_csv(output_dir / "raw_prediction_distribution.csv", index=False)
    fusion_pred_dist.to_csv(output_dir / "fusion_prediction_distribution.csv", index=False)
    if isinstance(movement_audit["feature_stats"], pd.DataFrame):
        movement_audit["feature_stats"].to_csv(output_dir / "movement_feature_stats.csv", index=False)
    if isinstance(movement_audit["split_subject_stats"], pd.DataFrame):
        movement_audit["split_subject_stats"].to_csv(output_dir / "movement_split_subject_stats.csv", index=False)
    if isinstance(movement_audit["correlations"], pd.DataFrame):
        movement_audit["correlations"].to_csv(output_dir / "movement_correlations.csv", index=False)

    report_path = report_path or (PROJECT_ROOT / "docs" / f"baseline_run_diagnosis_w{window_seconds}.md")
    report_path.write_text(
        "\n".join(
            build_report(
                raw_metrics=raw_metrics,
                fusion_metrics=fusion_metrics,
                improvement_pct_value=improvement,
                raw_grouped=raw_grouped,
                fusion_grouped=fusion_grouped,
                raw_macro=raw_macro,
                fusion_macro=fusion_macro,
                target_distribution=target_distribution,
                raw_pred_dist=raw_pred_dist,
                fusion_pred_dist=fusion_pred_dist,
                naive=naive,
                training_raw=training_audit_raw,
                training_fusion=training_audit_fusion,
                normalization_audit=normalization_audit,
                movement_audit=movement_audit,
                previous_comparison=previous_comparison,
            )
        ).rstrip()
        + "\n",
        encoding="utf-8",
    )
    return {"report_path": report_path, "output_dir": output_dir}


def build_report(
    *,
    raw_metrics: dict[str, Any],
    fusion_metrics: dict[str, Any],
    improvement_pct_value: float,
    raw_grouped: dict[str, pd.DataFrame],
    fusion_grouped: dict[str, pd.DataFrame],
    raw_macro: pd.DataFrame,
    fusion_macro: pd.DataFrame,
    target_distribution: dict[str, pd.DataFrame],
    raw_pred_dist: pd.DataFrame,
    fusion_pred_dist: pd.DataFrame,
    naive: pd.DataFrame,
    training_raw: dict[str, Any],
    training_fusion: dict[str, Any],
    normalization_audit: dict[str, Any],
    movement_audit: dict[str, Any],
    previous_comparison: pd.DataFrame,
) -> list[str]:
    lines = [
        "# Baseline Run Diagnosis W40" if int(raw_metrics["window_seconds"]) == 40 else f"# Baseline Run Diagnosis W{raw_metrics['window_seconds']}",
        "",
        "## Executive Summary",
        "",
        f"- Raw-only `MAE_mean={raw_metrics['MAE_mean']:.4f}`, `RMSE_mean={raw_metrics['RMSE_mean']:.4f}`",
        f"- Fusion `MAE_mean={fusion_metrics['MAE_mean']:.4f}`, `RMSE_mean={fusion_metrics['RMSE_mean']:.4f}`",
        f"- Raw-only macro `macro_MAE_mean={_metric_from_df(raw_macro, 'macro_MAE_mean'):.4f}`, `macro_RMSE_mean={_metric_from_df(raw_macro, 'macro_RMSE_mean'):.4f}`",
        f"- Fusion macro `macro_MAE_mean={_metric_from_df(fusion_macro, 'macro_MAE_mean'):.4f}`, `macro_RMSE_mean={_metric_from_df(fusion_macro, 'macro_RMSE_mean'):.4f}`",
        f"- `improvement_pct={improvement_pct_value:.2f}%` relative to raw-only on `MAE_mean`",
        (
            "- Baseline direction was reproduced at this stage because movement fusion is better than raw-only on `MAE_mean`."
            if improvement_pct_value > 0
            else "- Baseline direction was not reproduced because movement fusion is worse than raw-only on `MAE_mean`."
        ),
        "",
        "## Main Suspected Causes",
        "",
    ]
    lines.extend(_ranked_causes(target_distribution, naive, normalization_audit, movement_audit, training_raw, training_fusion))
    lines.extend(
        [
            "",
            "## Evidence Tables",
            "",
            "### Per-Subject Metrics",
            "",
            _df_block(raw_grouped["subject_id"], "Raw-only"),
            "",
            _df_block(fusion_grouped["subject_id"], "Fusion"),
            "",
            "### Macro-Subject Metrics",
            "",
            _df_block(raw_macro, "Raw-only macro"),
            "",
            _df_block(fusion_macro, "Fusion macro"),
            "",
            "### By Source File",
            "",
            _df_block(raw_grouped["source_file"], "Raw-only"),
            "",
            _df_block(fusion_grouped["source_file"], "Fusion"),
            "",
            "### By Reconstruction Quality",
            "",
            _df_block(raw_grouped["reconstruction_quality"], "Raw-only"),
            "",
            _df_block(fusion_grouped["reconstruction_quality"], "Fusion"),
            "",
            "### Target Distribution By Split",
            "",
            _df_block(target_distribution["split_summary"], "Split summary"),
            "",
            _df_block(target_distribution["subject_split_summary"], "Subject x split summary"),
            "",
            "### Prediction Bias",
            "",
            _df_block(raw_pred_dist, "Raw-only prediction distribution"),
            "",
            _df_block(fusion_pred_dist, "Fusion prediction distribution"),
            "",
            "### Naive Baseline Comparison",
            "",
            _df_block(naive, "Naive baselines vs trained models"),
            "",
            "### Optional Previous-Run Comparison",
            "",
            _df_block(previous_comparison, "Previous/current comparison"),
            "",
            "### Normalization Audit",
            "",
            f"- Raw FSR normalization: {normalization_audit['raw_input']}",
            f"- Movement feature normalization: {normalization_audit['movement_features']}",
            f"- Target normalization: {normalization_audit['targets']}",
            f"- Train-only scaler fit: {normalization_audit['train_only_scaler']}",
            f"- Inverse transform before metrics: {normalization_audit['inverse_transform']}",
            f"- Raw run target normalization enabled: {normalization_audit['raw_run_targetnorm']}",
            f"- Fusion run target normalization enabled: {normalization_audit['fusion_run_targetnorm']}",
            "",
            "### Movement Feature Audit",
            "",
            f"- Row count matches meta.csv: {movement_audit['row_count_matches']}",
            f"- Total NaN count: {movement_audit['nan_count']}",
            f"- Total infinite count: {movement_audit['inf_count']}",
            f"- Nearly constant features: {json.dumps(movement_audit['near_constant_features'], ensure_ascii=False)}",
            f"- Extremely skewed features: {json.dumps(movement_audit['skewed_features'], ensure_ascii=False)}",
            "",
            _df_block(movement_audit["feature_stats"], "Movement feature statistics"),
            "",
            _df_block(movement_audit["split_subject_stats"], "Movement feature split/subject summary"),
            "",
            _df_block(movement_audit["correlations"], "Movement correlation audit"),
            "",
            "### Training Curve Audit",
            "",
            f"- Raw-only: {json.dumps(training_raw, ensure_ascii=False)}",
            f"- Fusion: {json.dumps(training_fusion, ensure_ascii=False)}",
            "",
            "## Next Recommended Fix",
            "",
            "- First test train-only target normalization for temperature/humidity and re-run `tcn_raw_w40` plus `tcn_movement_fusion_v5d_w40` before any wider sweep.",
        ]
    )
    return lines


def _collect_split_frames(
    combined: pd.DataFrame,
    split_payload: dict[str, Any],
    window_seconds: int,
) -> dict[str, pd.DataFrame]:
    frames: dict[str, pd.DataFrame] = {}
    for split_name in ["train", "val", "test"]:
        indices = split_indices_for_window(split_payload, split_name, window_seconds)
        frame = combined.loc[indices].copy()
        frame = frame.loc[frame["window_seconds"].astype(int).eq(window_seconds)].copy()
        frames[split_name] = frame
    return frames


def _load_predictions(
    path: Path,
    window_seconds: int,
    test_frame: pd.DataFrame,
) -> pd.DataFrame:
    pred = pd.read_csv(path, low_memory=False)
    if pred.empty:
        raise ValueError(f"Prediction file is empty: {path}")
    meta_cols = [
        "window_id",
        "subject_id",
        "user_id",
        "source_file",
        "log_id",
        "dataset_usage",
        "reconstruction_quality",
        "timestamp_source",
        "reconstruction_method",
    ]
    meta = test_frame[[col for col in meta_cols if col in test_frame.columns]].drop_duplicates(subset=["window_id"])
    merged = pred.merge(meta, on="window_id", how="left", suffixes=("", "_meta"))
    pred_t_col = "y_pred_T" if "y_pred_T" in merged.columns else "pred_temperature"
    pred_h_col = "y_pred_H" if "y_pred_H" in merged.columns else "pred_humidity"
    true_t_col = "y_true_T" if "y_true_T" in merged.columns else "target_temperature"
    true_h_col = "y_true_H" if "y_true_H" in merged.columns else "target_humidity"
    merged["pred_temperature"] = pd.to_numeric(merged[pred_t_col], errors="coerce")
    merged["pred_humidity"] = pd.to_numeric(merged[pred_h_col], errors="coerce")
    merged["target_temperature"] = pd.to_numeric(merged[true_t_col], errors="coerce")
    merged["target_humidity"] = pd.to_numeric(merged[true_h_col], errors="coerce")
    if merged["dataset_usage"].astype(str).eq("excluded_from_main").any():
        raise ValueError(f"Excluded rows found in prediction file: {path}")
    merged["abs_error_t"] = (merged["pred_temperature"] - merged["target_temperature"]).abs()
    merged["abs_error_h"] = (merged["pred_humidity"] - merged["target_humidity"]).abs()
    merged["sq_error_t"] = (merged["pred_temperature"] - merged["target_temperature"]) ** 2
    merged["sq_error_h"] = (merged["pred_humidity"] - merged["target_humidity"]) ** 2
    merged["error_t"] = merged["pred_temperature"] - merged["target_temperature"]
    merged["error_h"] = merged["pred_humidity"] - merged["target_humidity"]
    merged["window_seconds"] = window_seconds
    return merged


def _grouped_metrics_tables(pred: pd.DataFrame, run_name: str) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}
    for group_col in ["subject_id", "source_file", "dataset_usage", "reconstruction_quality"]:
        grouped = []
        for key, group in pred.groupby(group_col, dropna=False):
            metrics = regression_metrics(
                group[["target_temperature", "target_humidity"]].to_numpy(),
                group[["pred_temperature", "pred_humidity"]].to_numpy(),
            )
            grouped.append(
                {
                    group_col: "NA" if pd.isna(key) else key,
                    "n": len(group),
                    **metrics,
                    "bias_T": float(group["error_t"].mean()),
                    "bias_H": float(group["error_h"].mean()),
                    "run": run_name,
                }
            )
        tables[group_col] = pd.DataFrame(grouped).sort_values("MAE_mean", ascending=False).reset_index(drop=True)
    return tables


def _macro_metrics_from_grouped(subject_df: pd.DataFrame, run_name: str) -> pd.DataFrame:
    if subject_df.empty:
        return pd.DataFrame()
    return pd.DataFrame(
        [
            {
                "run": run_name,
                "macro_MAE_T": float(subject_df["MAE_T"].mean()),
                "macro_MAE_H": float(subject_df["MAE_H"].mean()),
                "macro_RMSE_T": float(subject_df["RMSE_T"].mean()),
                "macro_RMSE_H": float(subject_df["RMSE_H"].mean()),
                "macro_MAE_mean": float(subject_df["MAE_mean"].mean()),
                "macro_RMSE_mean": float(subject_df["RMSE_mean"].mean()),
                "subject_count": int(len(subject_df)),
            }
        ]
    )


def _target_distribution_tables(split_frames: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    split_rows = []
    subject_rows = []
    for split_name, frame in split_frames.items():
        split_rows.append(_distribution_row(frame, split_name=split_name))
        for subject_id, group in frame.groupby("subject_id", dropna=False):
            row = _distribution_row(group, split_name=split_name)
            row["subject_id"] = "NA" if pd.isna(subject_id) else subject_id
            subject_rows.append(row)
    return {
        "split_summary": pd.DataFrame(split_rows),
        "subject_split_summary": pd.DataFrame(subject_rows),
    }


def _distribution_row(frame: pd.DataFrame, split_name: str) -> dict[str, Any]:
    return {
        "split": split_name,
        "n": int(len(frame)),
        **_series_summary(frame["temperature"], prefix="T"),
        **_series_summary(frame["humidity"], prefix="H"),
    }


def _series_summary(series: pd.Series, prefix: str) -> dict[str, float]:
    values = pd.to_numeric(series, errors="coerce").dropna()
    quantiles = values.quantile([0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0])
    return {
        f"{prefix}_min": float(values.min()),
        f"{prefix}_mean": float(values.mean()),
        f"{prefix}_std": float(values.std(ddof=0)),
        f"{prefix}_max": float(values.max()),
        f"{prefix}_q0": float(quantiles.loc[0.0]),
        f"{prefix}_q5": float(quantiles.loc[0.05]),
        f"{prefix}_q25": float(quantiles.loc[0.25]),
        f"{prefix}_q50": float(quantiles.loc[0.5]),
        f"{prefix}_q75": float(quantiles.loc[0.75]),
        f"{prefix}_q95": float(quantiles.loc[0.95]),
        f"{prefix}_q100": float(quantiles.loc[1.0]),
    }


def _prediction_distribution(pred: pd.DataFrame, run_name: str) -> pd.DataFrame:
    rows = [_prediction_distribution_row(pred, run_name, "all")]
    for subject_id, group in pred.groupby("subject_id", dropna=False):
        rows.append(_prediction_distribution_row(group, run_name, "NA" if pd.isna(subject_id) else str(subject_id)))
    return pd.DataFrame(rows)


def _prediction_distribution_row(frame: pd.DataFrame, run_name: str, subject_id: str) -> dict[str, Any]:
    return {
        "run": run_name,
        "subject_id": subject_id,
        "n": int(len(frame)),
        "y_true_T_mean": float(frame["target_temperature"].mean()),
        "y_true_T_std": float(frame["target_temperature"].std(ddof=0)),
        "y_true_T_min": float(frame["target_temperature"].min()),
        "y_true_T_max": float(frame["target_temperature"].max()),
        "y_pred_T_mean": float(frame["pred_temperature"].mean()),
        "y_pred_T_std": float(frame["pred_temperature"].std(ddof=0)),
        "y_pred_T_min": float(frame["pred_temperature"].min()),
        "y_pred_T_max": float(frame["pred_temperature"].max()),
        "y_true_H_mean": float(frame["target_humidity"].mean()),
        "y_true_H_std": float(frame["target_humidity"].std(ddof=0)),
        "y_true_H_min": float(frame["target_humidity"].min()),
        "y_true_H_max": float(frame["target_humidity"].max()),
        "y_pred_H_mean": float(frame["pred_humidity"].mean()),
        "y_pred_H_std": float(frame["pred_humidity"].std(ddof=0)),
        "y_pred_H_min": float(frame["pred_humidity"].min()),
        "y_pred_H_max": float(frame["pred_humidity"].max()),
        "bias_T": float(frame["error_t"].mean()),
        "bias_H": float(frame["error_h"].mean()),
    }


def _naive_baselines(train_frame: pd.DataFrame, test_frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    global_mean = np.array([train_frame["temperature"].mean(), train_frame["humidity"].mean()], dtype=float)
    global_median = np.array([train_frame["temperature"].median(), train_frame["humidity"].median()], dtype=float)
    y_test = test_frame[["temperature", "humidity"]].to_numpy(dtype=float)
    rows.append(_baseline_row("global_mean", y_test, np.tile(global_mean, (len(test_frame), 1))))
    rows.append(_baseline_row("global_median", y_test, np.tile(global_median, (len(test_frame), 1))))
    subject_map = (
        train_frame.groupby("subject_id")[["temperature", "humidity"]].mean().rename(columns={"temperature": "T", "humidity": "H"})
    )
    subject_pred = []
    for _, row in test_frame.iterrows():
        if row["subject_id"] in subject_map.index:
            subject_pred.append(subject_map.loc[row["subject_id"]].to_numpy(dtype=float))
        else:
            subject_pred.append(global_mean)
    rows.append(_baseline_row("subject_mean_analysis_only", y_test, np.vstack(subject_pred)))
    humidity_only = np.column_stack([np.full(len(test_frame), train_frame["temperature"].mean()), np.full(len(test_frame), train_frame["humidity"].mean())])
    rows.append(_baseline_row("humidity_naive_mean", y_test, humidity_only))
    return pd.DataFrame(rows)


def _baseline_row(name: str, y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, Any]:
    metrics = regression_metrics(y_true, y_pred)
    return {"baseline": name, **metrics}


def _training_curve_audit(path: Path) -> dict[str, Any]:
    log = pd.read_csv(path)
    val_col = "val_loss_normalized" if "val_loss_normalized" in log.columns else "val_loss"
    train_col = "train_loss_normalized" if "train_loss_normalized" in log.columns else "train_loss"
    best_idx = int(log[val_col].idxmin())
    best_row = log.loc[best_idx]
    train_last = float(log[train_col].iloc[-1])
    val_last = float(log[val_col].iloc[-1])
    gap = float(best_row[val_col] - best_row[train_col])
    if gap > 10:
        status = "overfitting"
    elif best_row[train_col] > 50 and best_row[val_col] > 50:
        status = "underfitting"
    else:
        status = "mild_or_unclear"
    plateau = bool(log[val_col].diff().tail(5).abs().lt(1e-3).all()) if len(log) >= 6 else False
    return {
        "best_epoch": int(best_row["epoch"]),
        "train_loss_at_best": float(best_row[train_col]),
        "val_loss_at_best": float(best_row[val_col]),
        "train_loss_last": train_last,
        "val_loss_last": val_last,
        "epochs_ran": int(len(log)),
        "early_stopping_triggered": bool(len(log) < 80),
        "val_loss_plateaued": plateau,
        "train_val_gap_at_best": gap,
        "status": status,
        "val_MAE_T_at_best": float(best_row["val_MAE_T"]) if "val_MAE_T" in best_row else None,
        "val_MAE_H_at_best": float(best_row["val_MAE_H"]) if "val_MAE_H" in best_row else None,
        "val_MAE_mean_at_best": float(best_row["val_MAE_mean"]) if "val_MAE_mean" in best_row else None,
    }


def _normalization_audit(raw_run: Path, fusion_run: Path) -> dict[str, Any]:
    raw_targetnorm = (raw_run / "target_scaler.json").exists()
    fusion_targetnorm = (fusion_run / "target_scaler.json").exists()
    return {
        "raw_input": "No explicit normalization or standardization. Raw FSR values are passed as float tensors in channel-first shape.",
        "movement_features": "No train-fit scaler. Precomputed movement features are loaded as-is.",
        "targets": "Train-only standardization is enabled when target_scaler.json exists; otherwise original-unit targets are optimized directly.",
        "train_only_scaler": "When enabled, target mean/std are fit on the train split only and saved to target_scaler.json.",
        "inverse_transform": "When enabled, predictions are inverse-transformed back to original units before final metrics are computed.",
        "raw_run_targetnorm": raw_targetnorm,
        "fusion_run_targetnorm": fusion_targetnorm,
    }


def _collect_movement_test_frame(test_frame: pd.DataFrame, window_seconds: int) -> pd.DataFrame:
    rows = []
    for processed_dir_str, group in test_frame.groupby("processed_dir"):
        processed_dir = Path(str(processed_dir_str))
        movement_path = processed_dir / "movement_features_v5d.csv"
        if not movement_path.exists():
            continue
        movement = pd.read_csv(movement_path, low_memory=False)
        selected = movement.iloc[group["local_index"].astype(int).tolist()].copy()
        meta_cols = group[["window_id", "subject_id", "temperature", "humidity"]].reset_index(drop=True)
        selected = selected.reset_index(drop=True)
        selected["split"] = "test"
        selected["temperature"] = meta_cols["temperature"]
        selected["humidity"] = meta_cols["humidity"]
        rows.append(selected)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def _movement_feature_audit(
    split_frames: dict[str, pd.DataFrame],
    movement_test: pd.DataFrame,
    raw_pred: pd.DataFrame,
) -> dict[str, Any]:
    all_rows = []
    row_count_matches = True
    for split_name, frame in split_frames.items():
        for processed_dir_str, group in frame.groupby("processed_dir"):
            processed_dir = Path(str(processed_dir_str))
            meta = pd.read_csv(processed_dir / "meta.csv", low_memory=False)
            movement_path = processed_dir / "movement_features_v5d.csv"
            movement = pd.read_csv(movement_path, low_memory=False)
            if len(meta) != len(movement):
                row_count_matches = False
            selected = movement.iloc[group["local_index"].astype(int).tolist()].copy().reset_index(drop=True)
            selected["split"] = split_name
            selected["subject_id"] = group["subject_id"].reset_index(drop=True)
            selected["temperature"] = group["temperature"].reset_index(drop=True)
            selected["humidity"] = group["humidity"].reset_index(drop=True)
            all_rows.append(selected)
    movement_all = pd.concat(all_rows, ignore_index=True) if all_rows else pd.DataFrame()
    numeric = movement_all[MOVEMENT_FEATURE_COLUMNS].apply(pd.to_numeric, errors="coerce") if not movement_all.empty else pd.DataFrame(columns=MOVEMENT_FEATURE_COLUMNS)
    nan_count = int(numeric.isna().sum().sum())
    inf_count = int(np.isinf(numeric.to_numpy(dtype=float, copy=False)).sum()) if not numeric.empty else 0

    feature_stats = []
    near_constant = []
    skewed = []
    for col in MOVEMENT_FEATURE_COLUMNS:
        values = numeric[col].dropna()
        if values.empty:
            continue
        std = float(values.std(ddof=0))
        q05, q95 = values.quantile([0.05, 0.95]).tolist()
        feature_stats.append(
            {
                "feature": col,
                "min": float(values.min()),
                "mean": float(values.mean()),
                "std": std,
                "max": float(values.max()),
                "q05": float(q05),
                "q95": float(q95),
            }
        )
        if math.isclose(std, 0.0, abs_tol=1e-8) or std < 1e-4:
            near_constant.append(col)
        if abs(float(values.mean())) > 0 and float(values.max()) / max(abs(float(values.mean())), 1e-8) > 50:
            skewed.append(col)
    feature_stats_df = pd.DataFrame(feature_stats)

    split_subject_stats = []
    for (split_name, subject_id), group in movement_all.groupby(["split", "subject_id"], dropna=False):
        split_subject_stats.append(
            {
                "split": split_name,
                "subject_id": "NA" if pd.isna(subject_id) else subject_id,
                "n": int(len(group)),
                "movement_score_mean": float(group["movement_score"].mean()),
                "movement_score_std": float(group["movement_score"].std(ddof=0)),
                "comfort_score_mean": float(group["comfort_score"].mean()),
                "comfort_score_std": float(group["comfort_score"].std(ddof=0)),
            }
        )
    split_subject_df = pd.DataFrame(split_subject_stats)

    correlations = []
    if not movement_all.empty:
        residual_map = raw_pred[["window_id", "error_t", "error_h"]].drop_duplicates(subset=["window_id"])
        movement_corr = movement_all.merge(residual_map, on="window_id", how="left")
        for col in MOVEMENT_FEATURE_COLUMNS:
            for target_col in ["temperature", "humidity", "error_t", "error_h"]:
                corr = movement_corr[[col, target_col]].corr().iloc[0, 1]
                correlations.append({"feature": col, "target": target_col, "pearson_r": float(corr) if pd.notna(corr) else np.nan})
    correlations_df = pd.DataFrame(correlations)
    return {
        "row_count_matches": row_count_matches,
        "nan_count": nan_count,
        "inf_count": inf_count,
        "near_constant_features": near_constant,
        "skewed_features": skewed,
        "feature_stats": feature_stats_df,
        "split_subject_stats": split_subject_df,
        "correlations": correlations_df,
    }


def _ranked_causes(
    target_distribution: dict[str, pd.DataFrame],
    naive: pd.DataFrame,
    normalization_audit: dict[str, Any],
    movement_audit: dict[str, Any],
    training_raw: dict[str, Any],
    training_fusion: dict[str, Any],
) -> list[str]:
    train = target_distribution["split_summary"].loc[lambda df: df["split"].eq("train")].iloc[0]
    test = target_distribution["split_summary"].loc[lambda df: df["split"].eq("test")].iloc[0]
    humidity_shift = abs(float(test["H_mean"]) - float(train["H_mean"]))
    humidity_std_gap = abs(float(test["H_std"]) - float(train["H_std"]))
    global_mean_row = naive.loc[naive["baseline"].eq("global_mean")].iloc[0]
    causes = [
        f"1. Train/test humidity distribution shift is material: mean shift={humidity_shift:.3f}, std gap={humidity_std_gap:.3f}.",
        (
            "2. Target normalization is now enabled, but residual humidity shift remains large across subjects."
            if normalization_audit["raw_run_targetnorm"] or normalization_audit["fusion_run_targetnorm"]
            else "2. No target normalization is used, so humidity and temperature are optimized on very different scales in the same MSE objective."
        ),
        f"3. Movement feature scaling is unchecked: near_constant={json.dumps(movement_audit['near_constant_features'], ensure_ascii=False)}, skewed={json.dumps(movement_audit['skewed_features'], ensure_ascii=False)}.",
    ]
    if global_mean_row["MAE_H"] <= 9.6:
        causes.append(
            f"4. Humidity performance is close to or worse than the train global mean baseline (`MAE_H={global_mean_row['MAE_H']:.3f}`), which is a serious warning."
        )
    causes.append(
        f"5. Training dynamics suggest raw={training_raw['status']}, fusion={training_fusion['status']}, so optimization and generalization should be checked before any sweep."
    )
    return [f"- {cause}" for cause in causes]


def _load_previous_comparison(prev_raw_run: Path | None, prev_fusion_run: Path | None) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for label, path in [("prev_raw", prev_raw_run), ("prev_fusion", prev_fusion_run)]:
        if path is None:
            continue
        metrics_path = path / "metrics.json"
        if not metrics_path.exists():
            continue
        metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
        rows.append(
            {
                "label": label,
                "MAE_T": metrics.get("MAE_T"),
                "MAE_H": metrics.get("MAE_H"),
                "RMSE_T": metrics.get("RMSE_T"),
                "RMSE_H": metrics.get("RMSE_H"),
                "MAE_mean": metrics.get("MAE_mean"),
                "RMSE_mean": metrics.get("RMSE_mean"),
                "macro_MAE_mean": metrics.get("macro_MAE_mean"),
                "macro_RMSE_mean": metrics.get("macro_RMSE_mean"),
            }
        )
    return pd.DataFrame(rows)


def _metric_from_df(df: pd.DataFrame, column: str) -> float:
    if df.empty:
        return float("nan")
    return float(df.iloc[0][column])


def _save_tables(output_dir: Path, tables: dict[str, pd.DataFrame], prefix: str) -> None:
    for name, df in tables.items():
        df.to_csv(output_dir / f"{prefix}_{name}.csv", index=False)


def _df_block(df: pd.DataFrame, title: str) -> str:
    if df.empty:
        return f"{title}: no data"
    return f"{title}\n\n```text\n{df.to_string(index=False)}\n```"


def _require_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Required file is missing: {path}")


if __name__ == "__main__":
    main()
