from __future__ import annotations

import subprocess
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

GROUPS = [
    ("data policy / dataset QA", ["src/data/", "scripts/build_dataset.py", "scripts/check_dataset", "docs/dataset", "docs/data_", "tests/test_dataset", "tests/test_loader", "tests/test_splits", "tests/test_windowing", "tests/test_labels"]),
    ("baseline training infra", ["src/training/", "src/models/", "src/eval/", "scripts/train_baseline.py"]),
    ("baseline experiments", ["scripts/run_tcn_baseline_sweep.py", "scripts/aggregate_tcn_baseline_sweep.py", "outputs/tcn_baseline", "docs/tcn_baseline", "docs/baseline"]),
    ("contact model support", ["src/data/contact_features.py", "src/models/fusion.py", "scripts/check_contact", "scripts/build_movement_features.py"]),
    ("contact experiments", ["configs/contact_", "scripts/aggregate_contact", "scripts/run_contact_sweep", "docs/contact_", "outputs/contact_"]),
    ("runner/logging recovery", ["scripts/run_contact_secondary_parallel.py"]),
    ("docs/reports", ["docs/"]),
    ("tests", ["tests/"]),
]

MESSAGES = {
    "data policy / dataset QA": "data(policy): document and validate baseline dataset usage",
    "baseline training infra": "perf(train): add dataloader options for cuda training",
    "baseline experiments": "exp(baseline): record alpha05 TCN baseline results",
    "contact model support": "feat(contact): support contact feature fusion inputs",
    "contact experiments": "exp(contact): add alpha05 movement-contact sweep runner",
    "runner/logging recovery": "fix(runner): recover incomplete parallel contact jobs safely",
    "docs/reports": "docs(results): summarize contact robustness findings",
    "tests": "test(contact): cover contact sweep runners and aggregation",
}


def main() -> None:
    status = subprocess.check_output(["git", "status", "--short", "--untracked-files=all"], cwd=PROJECT_ROOT, text=True, encoding="utf-8")
    report_path = PROJECT_ROOT / "docs" / "commit_message_suggestions.md"
    report_path.write_text(build_report(status), encoding="utf-8")
    print(report_path)


def build_report(status_text: str) -> str:
    files = parse_status(status_text)
    grouped = classify_files(files)
    lines = [
        "# Commit Message Suggestions",
        "",
        "Warning: do not commit raw data, processed data, model checkpoints, predictions, or large outputs unless intentionally tracked.",
        "",
        "## Recommended Commit Order",
        "",
    ]
    order = [name for name, _ in GROUPS if grouped.get(name)]
    for idx, group in enumerate(order, start=1):
        paths = grouped[group]
        lines.extend(
            [
                f"### {idx}. `{MESSAGES[group]}`",
                "",
                "Files:",
                "",
                *[f"- `{path}`" for path in paths],
                "",
                "Commands:",
                "",
                "```powershell",
                f"git add {' '.join(paths)}",
                f"git commit -m \"{MESSAGES[group]}\"",
                "```",
                "",
            ]
        )
    if not order:
        lines.append("No changed files detected.")
    return "\n".join(lines).rstrip() + "\n"


def parse_status(status_text: str) -> list[str]:
    paths = []
    for line in status_text.splitlines():
        if not line.strip():
            continue
        path = line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        paths.append(path.replace("\\", "/"))
    return paths


def classify_files(paths: list[str]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for path in paths:
        for group, prefixes in GROUPS:
            if any(path.startswith(prefix) for prefix in prefixes):
                grouped[group].append(path)
                break
        else:
            grouped["docs/reports" if path.startswith("README") else "baseline training infra"].append(path)
    return {group: sorted(values) for group, values in grouped.items()}


if __name__ == "__main__":
    main()
