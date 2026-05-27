from pathlib import Path

import pandas as pd

from scripts.export_timestamp_issue_evidence import REPLACEMENT_FORMAT, export_timestamp_issue_evidence


def test_export_timestamp_issue_evidence_generates_summary_only(tmp_path: Path) -> None:
    raw_dir = tmp_path / "data" / "raw" / "user02"
    raw_dir.mkdir(parents=True, exist_ok=True)
    (tmp_path / "data" / "raw" / "user03").mkdir(parents=True, exist_ok=True)
    csv_path = raw_dir / "user2_20251008_log.csv"
    csv_path.write_text(
        "\n".join(
            [
                "TS(YYYY-MM-DD HH:MM),FSR1(A0),FSR2(A1),FSR3(A2),FSR4(A3),FSR5(A4),FSR6(A5),Temp(℃),Hum(%),Event",
                "2025-10-09 0:16,0,0,0,0,0,0,28,47,자리비움",
                "2025-10-09 0:16,0,0,0,0,0,0,28,47,자리비움",
                ",0,0,0,0,0,0,28,47,자리비움",
                "2025-10-09 09,0,0,0,0,0,0,28,47,자리비움",
            ]
        )
        + "\n",
        encoding="utf-8-sig",
    )

    report_path, csv_paths = export_timestamp_issue_evidence(tmp_path)

    assert report_path.exists()
    report = report_path.read_text(encoding="utf-8")
    assert REPLACEMENT_FORMAT in report
    assert "cannot defensibly support `w20`, `w30`, `w40`" in report

    for path in csv_paths:
        assert path.exists()
    summary = pd.read_csv(csv_paths[0])
    assert "FSR1(A0)" not in summary.columns
    assert "Event" not in summary.columns
    assert "reconstruction_quality" in summary.columns
    assert summary.loc[0, "file_name"] == "user2_20251008_log.csv"
