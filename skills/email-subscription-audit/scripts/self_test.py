#!/usr/bin/env python3
"""Run deterministic tests for the portable audit report builder."""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_review.py"
FIXTURE = ROOT / "evals" / "synthetic-mailbox.json"


def run_builder(input_path: Path, output_path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(BUILDER), str(input_path), str(output_path)],
        check=False,
        capture_output=True,
        text=True,
    )


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="email-audit-test-") as temp_name:
        temp = Path(temp_name)
        output = temp / "output"
        result = run_builder(FIXTURE, output)
        if result.returncode != 0:
            raise AssertionError(result.stderr or result.stdout)

        coverage = json.loads((output / "coverage.json").read_text(encoding="utf-8"))
        assert coverage["unique_messages"] == 12
        assert coverage["review_streams"] == 3
        assert coverage["operational_streams"] == 2
        assert coverage["suspicious_streams"] == 1
        assert coverage["prior_action_streams"] == 1
        assert coverage["message_classification_counts"] == {
            "operational": 3,
            "optional-service": 2,
            "prior-action": 1,
            "subscription": 5,
            "suspicious": 1,
        }

        subscriptions = read_csv(output / "subscriptions.csv")
        operational = read_csv(output / "operational.csv")
        suspicious = read_csv(output / "suspicious.csv")
        prior = read_csv(output / "prior-actions.csv")
        assert len(subscriptions) == 3
        assert len(operational) == 2
        assert len(suspicious) == 1
        assert len(prior) == 1
        assert subscriptions[0]["Subscription / list"] == "Morning Brief"
        assert subscriptions[0]["Observed messages"] == "3"
        assert subscriptions[0]["Decision"] == "Review"

        combined = "\n".join(
            path.read_text(encoding="utf-8-sig")
            for path in output.iterdir()
            if path.is_file()
        ).lower()
        assert "https://" not in combined
        assert "http://" not in combined
        assert "mailto:" not in combined

        payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
        payload["messages"][0]["notes"] = "https://secret.example/unsubscribe?token=x"
        unsafe_input = temp / "unsafe.json"
        unsafe_input.write_text(json.dumps(payload), encoding="utf-8")
        unsafe_result = run_builder(unsafe_input, temp / "unsafe-output")
        assert unsafe_result.returncode != 0
        assert "raw URL or mailto target" in unsafe_result.stderr

        payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
        payload["messages"][0]["received_at"] = "2025-12-31T23:59:00Z"
        outside_input = temp / "outside.json"
        outside_input.write_text(json.dumps(payload), encoding="utf-8")
        outside_result = run_builder(outside_input, temp / "outside-output")
        assert outside_result.returncode != 0
        assert "outside the inclusive local-date window" in outside_result.stderr

    print("All email-subscription-audit self-tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
