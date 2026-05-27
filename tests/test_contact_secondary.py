from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.aggregate_contact_all_representative import aggregate_all_representative, should_proceed
from scripts.aggregate_contact_secondary import aggregate_contact_secondary, build_secondary_comparisons, interpretation_label
from scripts.aggregate_contact_sweep_alpha05 import aggregate_contact_sweep_alpha05, interpretation_label as sweep_interpretation_label
from scripts.run_contact_secondary_parallel import JOBS, build_commands, run_jobs
from scripts.run_contact_sweep_alpha05 import JOBS as SWEEP_JOBS, build_commands as build_sweep_commands, run_jobs as run_sweep_jobs, validate_parallel
from scripts.suggest_commit_messages import build_report as build_commit_report


def test_secondary_contact_configs_exist() -> None:
    root = Path(__file__).resolve().parents[1] / "configs" / "contact_experiments"
    for name in [
        "tcn_w30_raw_contact.yaml",
        "tcn_w30_movement_contact_v5c.yaml",
        "tcn_w20_raw_contact.yaml",
        "tcn_w20_movement_contact_v5c.yaml",
    ]:
        text = (root / name).read_text(encoding="utf-8")
        assert "alpha: 0.5" in text
        assert "target_normalization: true" in text


def test_contact_sweep_configs_exist_for_all_jobs() -> None:
    root = Path(__file__).resolve().parents[1] / "configs" / "contact_sweep_alpha05"
    for window in [20, 30, 40]:
        for version in ["v5b", "v5c", "v5d"]:
            text = (root / f"tcn_w{window}_movement_contact_{version}.yaml").read_text(encoding="utf-8")
            assert f"window_lengths: [{window}]" in text
            assert f"movement_version: {version}" in text
            assert "feature_type: raw_plus_movement_plus_contact" in text
            assert "alpha: 0.5" in text
            assert "num_workers: 2" in text


def test_parallel_runner_builds_four_commands(tmp_path: Path) -> None:
    commands = build_commands(tmp_path, device="cuda", dry_run=False)
    assert len(commands) == 4
    assert [job.window for job, _ in commands] == [30, 30, 20, 20]
    assert all("--dry-run" not in cmd for _, cmd in commands)
    dry_commands = build_commands(tmp_path, device="cuda", dry_run=True)
    assert all("--dry-run" in cmd for _, cmd in dry_commands)


def test_contact_sweep_runner_builds_nine_commands(tmp_path: Path) -> None:
    commands = build_sweep_commands(tmp_path, device="cuda", dry_run=False)
    assert len(commands) == 9
    assert len(SWEEP_JOBS) == 9
    assert [job.window for job, _ in commands] == [20, 20, 20, 30, 30, 30, 40, 40, 40]


def test_contact_sweep_runner_parallel_policy() -> None:
    assert validate_parallel(2) is None
    try:
        validate_parallel(3)
    except ValueError as exc:
        assert "allow-unsafe-parallel" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
    assert validate_parallel(3, allow_unsafe_parallel=True) is None


def test_parallel_runner_skips_completed_runs(tmp_path: Path) -> None:
    for job in JOBS:
        out = tmp_path / job.run_name
        out.mkdir(parents=True)
        (out / "metrics.json").write_text("{}", encoding="utf-8")
    run_jobs(output_root=tmp_path, parallel=2, device="cpu", force=False, dry_run=False)
    log = (tmp_path / "parallel_run_log.txt").read_text(encoding="utf-8")
    assert log.count("status=skipped_completed") == 4
    assert "parallel=2" in log


def test_contact_sweep_runner_skips_completed_runs(tmp_path: Path) -> None:
    for job in SWEEP_JOBS:
        out = tmp_path / job.run_name
        out.mkdir(parents=True)
        (out / "metrics.json").write_text("{}", encoding="utf-8")
    run_sweep_jobs(output_root=tmp_path, parallel=2, device="cpu", force=False, dry_run=False)
    log = (tmp_path / "sweep_run_log.txt").read_text(encoding="utf-8")
    assert log.count("status=skipped_completed") == 9


def test_contact_sweep_runner_detects_incomplete_jobs(tmp_path: Path, monkeypatch: Any) -> None:
    job = SWEEP_JOBS[0]
    out = tmp_path / job.run_name
    out.mkdir(parents=True)

    class FakePopen:
        def __init__(self, cmd: list[str], cwd: Path, text: bool, stdout: Any, stderr: Any) -> None:
            self.pid = 99
            (out / "metrics.json").write_text("{}", encoding="utf-8")

        def poll(self) -> int:
            return 0

    monkeypatch.setattr("scripts.run_contact_sweep_alpha05.build_commands", lambda output_root, device, dry_run: [(job, ["python", "fake.py"])])
    monkeypatch.setattr("scripts.run_contact_sweep_alpha05.subprocess.Popen", FakePopen)
    run_sweep_jobs(output_root=tmp_path, parallel=1, device="cpu")
    log = (tmp_path / "sweep_run_log.txt").read_text(encoding="utf-8")
    assert "Incomplete output directory found without metrics.json; rerunning." in log
    assert "status=completed" in log


def test_parallel_runner_reruns_incomplete_output_dir(tmp_path: Path, monkeypatch: Any) -> None:
    job = JOBS[-1]
    out = tmp_path / job.run_name
    out.mkdir(parents=True)
    calls: list[list[str]] = []

    class FakePopen:
        def __init__(self, cmd: list[str], cwd: Path, text: bool, stdout: Any, stderr: Any) -> None:
            calls.append(cmd)
            self.pid = 1234
            (out / "metrics.json").write_text("{}", encoding="utf-8")
            stdout.write("fake stdout\n")
            stderr.write("fake stderr\n")

        def poll(self) -> int:
            return 0

    monkeypatch.setattr("scripts.run_contact_secondary_parallel.build_commands", lambda output_root, device, dry_run: [(job, ["python", "fake.py"])])
    monkeypatch.setattr("scripts.run_contact_secondary_parallel.subprocess.Popen", FakePopen)
    run_jobs(output_root=tmp_path, parallel=1, device="cpu")
    log = (tmp_path / "parallel_run_log.txt").read_text(encoding="utf-8")
    assert calls == [["python", "fake.py"]]
    assert "Incomplete output directory found without metrics.json; rerunning." in log
    assert "status=completed" in log


def test_parallel_runner_clean_incomplete_moves_before_rerun(tmp_path: Path, monkeypatch: Any) -> None:
    job = JOBS[-1]
    out = tmp_path / job.run_name
    out.mkdir(parents=True)
    (out / "partial.txt").write_text("partial", encoding="utf-8")

    class FakePopen:
        def __init__(self, cmd: list[str], cwd: Path, text: bool, stdout: Any, stderr: Any) -> None:
            self.pid = 1234
            out.mkdir(parents=True, exist_ok=True)
            (out / "metrics.json").write_text("{}", encoding="utf-8")

        def poll(self) -> int:
            return 0

    monkeypatch.setattr("scripts.run_contact_secondary_parallel.build_commands", lambda output_root, device, dry_run: [(job, ["python", "fake.py"])])
    monkeypatch.setattr("scripts.run_contact_secondary_parallel.subprocess.Popen", FakePopen)
    run_jobs(output_root=tmp_path, parallel=1, device="cpu", clean_incomplete=True)
    moved = list((tmp_path / "_failed_or_incomplete").glob(f"{job.run_name}_*"))
    assert len(moved) == 1
    assert (moved[0] / "partial.txt").exists()
    assert (out / "metrics.json").exists()


def test_parallel_runner_writes_per_job_logs_and_end_status(tmp_path: Path, monkeypatch: Any) -> None:
    job = JOBS[0]
    out = tmp_path / job.run_name

    class FakePopen:
        def __init__(self, cmd: list[str], cwd: Path, text: bool, stdout: Any, stderr: Any) -> None:
            self.pid = 4321
            out.mkdir(parents=True, exist_ok=True)
            (out / "metrics.json").write_text("{}", encoding="utf-8")
            stdout.write("child stdout\n")
            stderr.write("child stderr\n")

        def poll(self) -> int:
            return 0

    monkeypatch.setattr("scripts.run_contact_secondary_parallel.build_commands", lambda output_root, device, dry_run: [(job, ["python", "fake.py"])])
    monkeypatch.setattr("scripts.run_contact_secondary_parallel.subprocess.Popen", FakePopen)
    run_jobs(output_root=tmp_path, parallel=1, device="cpu")
    log = (tmp_path / "parallel_run_log.txt").read_text(encoding="utf-8")
    assert (tmp_path / "logs" / f"{job.run_name}.stdout.log").read_text(encoding="utf-8") == "child stdout\n"
    assert (tmp_path / "logs" / f"{job.run_name}.stderr.log").read_text(encoding="utf-8") == "child stderr\n"
    assert "[start]" in log
    assert "exit_code=0" in log
    assert "status=completed" in log


def test_interpretation_labels() -> None:
    assert interpretation_label(1.0, 1.0) == "accuracy_improvement"
    assert interpretation_label(-1.0, 1.0) == "robustness_oriented"
    assert interpretation_label(1.0, -1.0) == "micro_only"
    assert interpretation_label(-1.0, -1.0) == "not_useful"
    assert sweep_interpretation_label(1.0, 1.0) == "accuracy_and_robustness"
    assert sweep_interpretation_label(-1.0, 1.0) == "robustness_only"
    assert sweep_interpretation_label(1.0, -1.0) == "accuracy_only"
    assert sweep_interpretation_label(-1.0, -1.0) == "not_useful"


def test_secondary_comparison_toy_metrics() -> None:
    summary = pd.DataFrame(
        [
            {"window": 20, "condition": "raw", "MAE_mean": 6.0, "macro_MAE_mean": 7.0},
            {"window": 20, "condition": "raw_plus_movement_v5c", "MAE_mean": 5.5, "macro_MAE_mean": 6.5},
            {"window": 20, "condition": "raw_plus_contact", "MAE_mean": 5.8, "macro_MAE_mean": 6.8},
            {"window": 20, "condition": "raw_plus_movement_contact_v5c", "MAE_mean": 5.4, "macro_MAE_mean": 6.2},
        ]
    )
    comparison = build_secondary_comparisons(summary)
    assert len(comparison) == 4
    row = comparison.loc[comparison["comparison_name"].eq("Raw + Movement + Contact vs Raw + Movement")].iloc[0]
    assert row["interpretation"] == "accuracy_improvement"


def _write_run(run_dir: Path, mae: float, macro: float) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "metrics.json").write_text(
        json.dumps(
            {
                "MAE_T": 1.0,
                "MAE_H": 2.0,
                "MAE_mean": mae,
                "RMSE_T": 1.2,
                "RMSE_H": 2.2,
                "RMSE_mean": 1.7,
                "macro_MAE_mean": macro,
                "macro_RMSE_mean": macro + 1,
            }
        ),
        encoding="utf-8",
    )


def test_contact_sweep_aggregation_reuses_representative_outputs(tmp_path: Path, monkeypatch: Any) -> None:
    movement_root = tmp_path / "movement"
    contact_root = tmp_path / "contact"
    representative = tmp_path / "representative"
    for window in [20, 30, 40]:
        for version in ["v5b", "v5c", "v5d"]:
            _write_run(movement_root / f"tcn_movement_fusion_{version}_targetnorm_subjectbalanced_sqrt_w{window}_targetnorm", 6.0, 7.0)
            if not (window == 20 and version == "v5c"):
                _write_run(contact_root / f"tcn_w{window}_movement_contact_{version}_w{window}_targetnorm", 5.5, 6.5)
    _write_run(representative, 5.0, 6.0)
    monkeypatch.setitem(__import__("scripts.aggregate_contact_sweep_alpha05", fromlist=["REPRESENTATIVE_RUNS"]).REPRESENTATIVE_RUNS, (20, "v5c"), representative)
    result = aggregate_contact_sweep_alpha05(
        movement_root=movement_root,
        contact_root=contact_root,
        report_path=tmp_path / "report.md",
    )
    summary = pd.read_csv(result["summary_path"])
    reused = summary.loc[(summary["window"].eq(20)) & (summary["movement_version"].eq("v5c"))].iloc[0]
    assert reused["movement_contact_source"] == "representative"


def test_commit_suggestion_report_from_status_text() -> None:
    report = build_commit_report(
        "\n".join(
            [
                " M src/training/train.py",
                "?? scripts/run_contact_sweep_alpha05.py",
                "?? tests/test_contact_secondary.py",
            ]
        )
    )
    assert "perf(train): add dataloader options for cuda training" in report
    assert "exp(contact): add alpha05 movement-contact sweep runner" in report
    assert "test(contact): cover contact sweep runners and aggregation" in report
    assert "git commit -m" in report


def test_all_representative_combines_toy_tables(tmp_path: Path) -> None:
    primary_summary = pd.DataFrame(
        [
            {"condition": "raw", "run_dir": "a", "MAE_T": 1, "MAE_H": 2, "MAE_mean": 6, "RMSE_T": 1, "RMSE_H": 2, "RMSE_mean": 3, "macro_MAE_mean": 7, "macro_RMSE_mean": 8},
            {"condition": "raw_plus_movement_v5d", "run_dir": "b", "MAE_T": 1, "MAE_H": 2, "MAE_mean": 5.5, "RMSE_T": 1, "RMSE_H": 2, "RMSE_mean": 3, "macro_MAE_mean": 6.5, "macro_RMSE_mean": 7.5},
        ]
    )
    primary_comparison = pd.DataFrame(
        [
            {"comparison": "Raw + Movement + Contact vs Raw + Movement", "baseline": "raw_plus_movement_v5d", "candidate": "raw_plus_movement_contact_v5d", "baseline_MAE_mean": 5.5, "candidate_MAE_mean": 5.6, "micro_improvement_pct": -1, "baseline_macro_MAE_mean": 6.5, "candidate_macro_MAE_mean": 6.3, "macro_improvement_pct": 3, "label": "robustness_oriented_improvement"}
        ]
    )
    secondary_summary = pd.DataFrame(
        [
            {"window": 20, "condition": "raw", "run_dir": "c", "MAE_T": 1, "MAE_H": 2, "MAE_mean": 6, "RMSE_T": 1, "RMSE_H": 2, "RMSE_mean": 3, "macro_MAE_mean": 7, "macro_RMSE_mean": 8},
            {"window": 20, "condition": "raw_plus_movement_contact_v5c", "run_dir": "d", "MAE_T": 1, "MAE_H": 2, "MAE_mean": 5, "RMSE_T": 1, "RMSE_H": 2, "RMSE_mean": 3, "macro_MAE_mean": 6, "macro_RMSE_mean": 7},
        ]
    )
    secondary_comparison = pd.DataFrame(
        [
            {"window": 20, "comparison_name": "Raw + Movement + Contact vs Raw + Movement", "baseline_condition": "raw_plus_movement_v5c", "candidate_condition": "raw_plus_movement_contact_v5c", "baseline_MAE_mean": 5.5, "candidate_MAE_mean": 5.0, "micro_improvement_pct": 9, "baseline_macro_MAE_mean": 6.5, "candidate_macro_MAE_mean": 6.0, "macro_improvement_pct": 8, "interpretation": "accuracy_improvement", "movement_version": "v5c"}
        ]
    )
    paths = {}
    for name, frame in {
        "primary_summary": primary_summary,
        "primary_comparison": primary_comparison,
        "secondary_summary": secondary_summary,
        "secondary_comparison": secondary_comparison,
    }.items():
        path = tmp_path / f"{name}.csv"
        frame.to_csv(path, index=False)
        paths[name] = path
    result = aggregate_all_representative(
        primary_summary=paths["primary_summary"],
        primary_comparison=paths["primary_comparison"],
        secondary_summary=paths["secondary_summary"],
        secondary_comparison=paths["secondary_comparison"],
        report_path=tmp_path / "report.md",
        summary_path=tmp_path / "summary.csv",
        comparison_path=tmp_path / "comparison.csv",
    )
    assert result["report_path"].exists()
    combined = pd.read_csv(result["comparison_path"])
    assert should_proceed(combined) is True
