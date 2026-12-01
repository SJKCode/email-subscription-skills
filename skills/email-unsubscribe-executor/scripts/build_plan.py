#!/usr/bin/env python3
"""Build a fail-closed, sanitised unsubscribe execution plan from audit CSV."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path


REQUIRED_COLUMNS = {
    "Subscription / list",
    "Decision",
    "Classification",
    "Sender names",
    "Platform",
    "Unsubscribe methods",
    "Header verified",
    "Confidence",
    "Action status",
    "Evidence message ID",
}

ALLOWED_CLASSIFICATIONS = {"subscription", "optional-service"}
RAW_TARGET = re.compile(r"(?:https?://|mailto:)", re.IGNORECASE)


class PlanError(ValueError):
    """Raised when the input cannot safely produce a plan."""


def clean(value: str | None) -> str:
    return (value or "").strip()


def split_methods(value: str) -> list[str]:
    parts = re.split(r"[;,]", value)
    return sorted({part.strip().casefold() for part in parts if part.strip()})


def reject_raw_targets(row: dict[str, str], row_number: int) -> None:
    for column, value in row.items():
        if RAW_TARGET.search(clean(value)):
            raise PlanError(
                f"row {row_number} contains a raw unsubscribe target in {column!r}"
            )


def build_plan(input_path: Path, batch_limit: int) -> dict[str, object]:
    if batch_limit < 1 or batch_limit > 50:
        raise PlanError("batch limit must be between 1 and 50")

    with input_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = set(reader.fieldnames or [])
        missing = sorted(REQUIRED_COLUMNS - columns)
        if missing:
            raise PlanError("missing required column(s): " + ", ".join(missing))

        items: list[dict[str, object]] = []
        seen_lists: set[str] = set()
        seen_evidence: set[str] = set()

        for row_number, row in enumerate(reader, start=2):
            reject_raw_targets(row, row_number)
            if clean(row.get("Decision")).casefold() != "unsubscribe":
                continue

            list_name = clean(row.get("Subscription / list"))
            classification = clean(row.get("Classification")).casefold()
            confidence = clean(row.get("Confidence")).casefold()
            evidence_id = clean(row.get("Evidence message ID"))
            action_status = clean(row.get("Action status"))
            methods = split_methods(clean(row.get("Unsubscribe methods")))
            header_verified = clean(row.get("Header verified")).casefold() in {
                "yes",
                "true",
                "verified",
                "1",
            }

            if not list_name:
                raise PlanError(f"row {row_number} has no list identity")
            if classification not in ALLOWED_CLASSIFICATIONS:
                raise PlanError(
                    f"row {row_number} selects prohibited classification {classification!r}"
                )
            if not evidence_id:
                raise PlanError(f"row {row_number} has no evidence message ID")
            if action_status:
                raise PlanError(
                    f"row {row_number} already has action status {action_status!r}"
                )

            list_key = list_name.casefold()
            if list_key in seen_lists:
                raise PlanError(f"duplicate selected list identity at row {row_number}")
            if evidence_id in seen_evidence:
                raise PlanError(f"duplicate evidence message ID at row {row_number}")
            seen_lists.add(list_key)
            seen_evidence.add(evidence_id)

            reasons: list[str] = []
            if confidence != "high":
                reasons.append("automatic execution requires high confidence")
            if not header_verified:
                reasons.append("list headers were not verified during audit")
            if "https-one-click" not in methods:
                reasons.append("no verified RFC 8058 method recorded")

            handling = "manual-required" if reasons else "eligible-one-click"
            items.append(
                {
                    "list_name": list_name,
                    "classification": classification,
                    "platform": clean(row.get("Platform")),
                    "sender_names": clean(row.get("Sender names")),
                    "method_types": methods or ["unknown"],
                    "evidence_message_id": evidence_id,
                    "handling": handling,
                    "reasons": reasons,
                }
            )

    if not items:
        raise PlanError("no rows are marked Unsubscribe")

    automatic_count = sum(
        item["handling"] == "eligible-one-click" for item in items
    )
    if automatic_count > batch_limit:
        raise PlanError(
            f"automatic batch contains {automatic_count} items; limit is {batch_limit}"
        )

    fingerprint_input = json.dumps(items, sort_keys=True, separators=(",", ":"))
    fingerprint = hashlib.sha256(fingerprint_input.encode("utf-8")).hexdigest()[:16]

    return {
        "schema_version": "1.0",
        "source_file": input_path.name,
        "selected_count": len(items),
        "automatic_count": automatic_count,
        "manual_count": len(items) - automatic_count,
        "batch_limit": batch_limit,
        "confirmation_fingerprint": fingerprint,
        "items": items,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a sanitised unsubscribe execution plan."
    )
    parser.add_argument("subscriptions_csv", type=Path)
    parser.add_argument("plan_json", type=Path)
    parser.add_argument("--max-batch", type=int, default=10)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        plan = build_plan(args.subscriptions_csv, args.max_batch)
        args.plan_json.parent.mkdir(parents=True, exist_ok=True)
        args.plan_json.write_text(
            json.dumps(plan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    except (OSError, csv.Error, PlanError) as exc:
        print(f"Unsubscribe plan error: {exc}", file=sys.stderr)
        return 2

    print(
        json.dumps(
            {
                "status": "ok",
                "selected": plan["selected_count"],
                "automatic": plan["automatic_count"],
                "manual": plan["manual_count"],
                "fingerprint": plan["confirmation_fingerprint"],
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
