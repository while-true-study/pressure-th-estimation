from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import torch

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ContactJob:
    config: Path
    window: int
    run_name: str


JOBS = [
    ContactJob(PROJECT_ROOT / "configs" / "contact_experiments" / "tcn_w30_raw_contact.yaml", 30, "tcn_w30_raw_contact_w30_targetnorm"),
    ContactJob(PROJECT_ROOT / "configs" / "contact_experiments" / "tcn_w30_movement_contact_v5c.yaml", 30, "tcn_w30_movement_contact_v5c_w30_targetnorm"),
    ContactJob(PROJECT_ROOT / "configs" / "contact_experiments" / "tcn_w20_raw_contact.yaml", 20, "tcn_w20_raw_contact_w20_targetnorm"),
    ContactJob(PROJECT_ROOT / "configs" / "contact_experiments" / "tcn_w20_movement_contact_v5c.yaml", 20, "tcn_w20_movement_contact_v5c_w20_targetnorm"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run secondary contact experiments with bounded parallelism.")
    parser.add_argument("--parallel", type=int, default=2, choices=[1, 2])
    parser.add_argument("--device", default="cuda", choices=["cuda", "auto", "cpu"])
    parser.add_argument("--output-root", default=None)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--clean-incomplete", action="store_true")
    parser.add_argument("--job-timeout-minutes", type=float, default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_root = Path(args.output_root) if args.output_root else default_output_root(args.dry_run)
    if not output_root.is_absolute():
        output_root = PROJECT_ROOT / output_root
    run_jobs(
        output_root=output_root,
        parallel=args.parallel,
        device=resolve_device(args.device),
        force=args.force,
        dry_run=args.dry_run,
        clean_incomplete=args.clean_incomplete,
        job_timeout_minutes=args.job_timeout_minutes,
    )


def default_output_root(dry_run: bool) -> Path:
    return Path("outputs/contact_experiments_secondary_dryrun" if dry_run else "outputs/contact_experiments_secondary")


def resolve_device(device: str) -> str:
    if device == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        return "cpu"
    return device


def build_commands(output_root: Path, device: str, dry_run: bool) -> list[tuple[ContactJob, list[str]]]:
    commands = []
    for job in JOBS:
        cmd = [
            sys.executable,
            str(PROJECT_ROOT / "scripts" / "train_baseline.py"),
            "--config",
            str(job.config),
            "--window",
            str(job.window),
            "--device",
            device,
            "--output-root",
            str(output_root),
        ]
        if dry_run:
            cmd.append("--dry-run")
        commands.append((job, cmd))
    return commands


@dataclass
class RunningJob:
    job: ContactJob
    proc: subprocess.Popen[str]
    stdout_fp: object
    stderr_fp: object
    output_dir: Path
    metrics_path: Path
    start_time: float
    start_timestamp: str


def timestamp() -> str:
    return datetime.now().isoformat(timespec="seconds")


def timestamp_for_path() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def output_dir_for_job(output_root: Path, job: ContactJob, dry_run: bool) -> Path:
    return output_root / (job.run_name + ("_dryrun" if dry_run else ""))


def append_log(log_fp: object, line: str) -> None:
    print(line.rstrip())
    log_fp.write(line)
    log_fp.flush()


def _close_running(running: list[RunningJob]) -> None:
    for item in running:
        item.stdout_fp.close()
        item.stderr_fp.close()


def run_jobs(
    output_root: Path,
    parallel: int = 2,
    device: str = "cuda",
    force: bool = False,
    dry_run: bool = False,
    clean_incomplete: bool = False,
    job_timeout_minutes: float | None = None,
) -> None:
    output_root.mkdir(parents=True, exist_ok=True)
    logs_dir = output_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = output_root / "parallel_run_log.txt"
    pending = build_commands(output_root, device=device, dry_run=dry_run)
    running: list[RunningJob] = []
    exit_code = 0
    timeout_seconds = None if job_timeout_minutes is None else job_timeout_minutes * 60
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n=== contact secondary runner {timestamp()} ===\n")
        log.write("Monitor NVIDIA GPU memory with: nvidia-smi -l 1\n")
        log.write(
            f"parallel={parallel}, device={device}, dry_run={dry_run}, force={force}, "
            f"clean_incomplete={clean_incomplete}, job_timeout_minutes={job_timeout_minutes}\n"
        )
        try:
            while pending or running:
                while pending and len(running) < parallel:
                    job, cmd = pending.pop(0)
                    output_dir = output_dir_for_job(output_root, job, dry_run)
                    metrics_path = output_dir / "metrics.json"
                    output_dir_existed = output_dir.exists()
                    metrics_existed = metrics_path.exists()
                    if metrics_existed and not force:
                        append_log(
                            log,
                            (
                                f"[job] {job.run_name} status=skipped_completed start={timestamp()} "
                                f"output_dir={output_dir} output_dir_existed_before={output_dir_existed} "
                                f"metrics_existed_before={metrics_existed}\n"
                            ),
                        )
                        continue
                    if output_dir_existed and not metrics_existed:
                        append_log(log, f"[warn] {job.run_name}: Incomplete output directory found without metrics.json; rerunning.\n")
                        if clean_incomplete:
                            failed_root = output_root / "_failed_or_incomplete"
                            failed_root.mkdir(parents=True, exist_ok=True)
                            moved_to = failed_root / f"{output_dir.name}_{timestamp_for_path()}"
                            shutil.move(str(output_dir), str(moved_to))
                            append_log(log, f"[clean-incomplete] {job.run_name}: moved {output_dir} -> {moved_to}\n")
                            output_dir_existed = False
                    stdout_path = logs_dir / f"{job.run_name}.stdout.log"
                    stderr_path = logs_dir / f"{job.run_name}.stderr.log"
                    stdout_fp = stdout_path.open("w", encoding="utf-8")
                    stderr_fp = stderr_path.open("w", encoding="utf-8")
                    start_ts = timestamp()
                    start_time = time.monotonic()
                    append_log(log, f"[start] {job.run_name}: start={start_ts}\n")
                    append_log(log, f"[command] {job.run_name}: {' '.join(cmd)}\n")
                    append_log(log, f"[output_dir] {job.run_name}: {output_dir}\n")
                    append_log(log, f"[prelaunch] {job.run_name}: output_dir_existed={output_dir_existed}, metrics_existed={metrics_existed}\n")
                    proc = subprocess.Popen(cmd, cwd=PROJECT_ROOT, text=True, stdout=stdout_fp, stderr=stderr_fp)
                    append_log(log, f"[pid] {job.run_name}: pid={proc.pid}, stdout={stdout_path}, stderr={stderr_path}\n")
                    running.append(
                        RunningJob(
                            job=job,
                            proc=proc,
                            stdout_fp=stdout_fp,
                            stderr_fp=stderr_fp,
                            output_dir=output_dir,
                            metrics_path=metrics_path,
                            start_time=start_time,
                            start_timestamp=start_ts,
                        )
                    )

                time.sleep(1)
                still_running: list[RunningJob] = []
                for item in running:
                    code = item.proc.poll()
                    if code is None:
                        if timeout_seconds is not None and time.monotonic() - item.start_time > timeout_seconds:
                            item.proc.terminate()
                            try:
                                code = item.proc.wait(timeout=30)
                            except subprocess.TimeoutExpired:
                                item.proc.kill()
                                code = item.proc.wait()
                            end_ts = timestamp()
                            elapsed = time.monotonic() - item.start_time
                            item.stdout_fp.close()
                            item.stderr_fp.close()
                            append_log(
                                log,
                                (
                                    f"[end] {item.job.run_name}: status=failed_timeout exit_code={code} "
                                    f"start={item.start_timestamp} end={end_ts} elapsed_seconds={elapsed:.1f}\n"
                                ),
                            )
                            exit_code = exit_code or 124
                        else:
                            still_running.append(item)
                        continue
                    end_ts = timestamp()
                    elapsed = time.monotonic() - item.start_time
                    item.stdout_fp.close()
                    item.stderr_fp.close()
                    if code == 0 and item.metrics_path.exists():
                        status = "completed"
                    elif code == 0:
                        status = "incomplete_no_metrics"
                    else:
                        status = "failed"
                    append_log(
                        log,
                        (
                            f"[end] {item.job.run_name}: status={status} exit_code={code} "
                            f"start={item.start_timestamp} end={end_ts} elapsed_seconds={elapsed:.1f} "
                            f"metrics_exists={item.metrics_path.exists()}\n"
                        ),
                    )
                    if code != 0:
                        exit_code = exit_code or code
                running = still_running
        except KeyboardInterrupt:
            for item in running:
                item.proc.terminate()
                end_ts = timestamp()
                elapsed = time.monotonic() - item.start_time
                item.stdout_fp.close()
                item.stderr_fp.close()
                append_log(
                    log,
                    (
                        f"[end] {item.job.run_name}: status=interrupted exit_code=None "
                        f"start={item.start_timestamp} end={end_ts} elapsed_seconds={elapsed:.1f}\n"
                    ),
                )
            raise
    if exit_code != 0:
        raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
