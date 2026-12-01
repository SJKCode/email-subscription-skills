#!/usr/bin/env python3
"""Deterministic tests for the unsubscribe plan builder."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_plan.py"
FIXTURE = ROOT / "evals" / "review-selections.csv"


def run_builder(source: Path, output: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(BUILDER), str(source), str(output), *extra],
        capture_output=True,
        text=True,
        check=False,
    )


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    with tempfile.TemporaryDirectory() as temp:
        temp_path = Path(temp)
        output = temp_path / "plan.json"
        result = run_builder(FIXTURE, output)
        assert result.returncode == 0, result.stderr

        plan = json.loads(output.read_text(encoding="utf-8"))
        assert plan["selected_count"] == 2
        assert plan["automatic_count"] == 1
        assert plan["manual_count"] == 1
        assert len(plan["confirmation_fingerprint"]) == 16
        assert plan["items"][0]["list_name"] == "Morning Brief"
        assert plan["items"][0]["handling"] == "eligible-one-click"
        assert plan["items"][1]["handling"] == "manual-required"
        serialised = json.dumps(plan).casefold()
        assert "http://" not in serialised
        assert "https://" not in serialised
        assert "mailto:" not in serialised

        rows = read_rows(FIXTURE)
        rows[0]["Evidence / notes"] = "private target https://example.test/token"
        unsafe = temp_path / "unsafe.csv"
        write_rows(unsafe, rows)
        unsafe_result = run_builder(unsafe, temp_path / "unsafe.json")
        assert unsafe_result.returncode == 2
        assert "raw unsubscribe target" in unsafe_result.stderr

        rows = read_rows(FIXTURE)
        rows[0]["Classification"] = "operational"
        prohibited = temp_path / "prohibited.csv"
        write_rows(prohibited, rows)
        prohibited_result = run_builder(prohibited, temp_path / "prohibited.json")
        assert prohibited_result.returncode == 2
        assert "prohibited classification" in prohibited_result.stderr

        rows = read_rows(FIXTURE)
        for index in range(11):
            copy = dict(rows[0])
            copy["Subscription / list"] = f"List {index}"
            copy["Evidence message ID"] = f"batch-{index}"
            rows.append(copy)
        oversized = temp_path / "oversized.csv"
        write_rows(oversized, rows)
        oversized_result = run_builder(oversized, temp_path / "oversized.json")
        assert oversized_result.returncode == 2
        assert "limit is 10" in oversized_result.stderr

    print("All email-unsubscribe-executor self-tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
