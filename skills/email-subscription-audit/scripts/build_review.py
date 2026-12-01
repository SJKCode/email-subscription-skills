#!/usr/bin/env python3
"""Build portable review outputs from sanitised email-audit JSON."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


ALLOWED_CLASSIFICATIONS = {
    "subscription",
    "optional-service",
    "operational",
    "suspicious",
    "prior-action",
    "other",
}

ALLOWED_METHODS = {
    "https-one-click",
    "https",
    "mailto",
    "preference-centre",
    "footer-link",
    "unknown",
}

CONFIDENCE_RANK = {"low": 1, "medium": 2, "high": 3}

OUTPUT_HEADERS = [
    "Subscription / list",
    "Decision",
    "Classification",
    "Category",
    "Observed messages",
    "Average per week",
    "Latest received",
    "Latest subject",
    "Sender names",
    "Sender emails",
    "Platform",
    "Unsubscribe methods",
    "Header verified",
    "Preference centre",
    "Confidence",
    "Action status",
    "Evidence / notes",
    "Evidence message ID",
]


class AuditInputError(ValueError):
    """Raised for invalid or unsafe normalised audit input."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build CSV, JSON, and Markdown subscription-audit outputs."
    )
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_directory", type=Path)
    return parser.parse_args()


def parse_iso_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        raise AuditInputError(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise AuditInputError(f"{field} is not a valid ISO date: {value}") from exc


def parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str):
        raise AuditInputError(f"{field} must be an ISO timestamp string")
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise AuditInputError(f"{field} is not a valid ISO timestamp: {value}") from exc
    if parsed.tzinfo is None:
        raise AuditInputError(f"{field} must include a timezone offset")
    return parsed


def reject_raw_targets(value: Any, path: str = "$") -> None:
    """Reject raw URLs and mailto targets from the normalised audit."""
    if isinstance(value, str):
        if re.search(r"(?:https?://|mailto:)", value, flags=re.IGNORECASE):
            raise AuditInputError(
                f"raw URL or mailto target found at {path}; sanitise unsubscribe evidence"
            )
    elif isinstance(value, list):
        for index, item in enumerate(value):
            reject_raw_targets(item, f"{path}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            reject_raw_targets(item, f"{path}.{key}")


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split())


def clean_list(value: Any, field: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise AuditInputError(f"{field} must be a list")
    return [clean_text(item) for item in value if clean_text(item)]


def require_message(message: Any, index: int) -> dict[str, Any]:
    if not isinstance(message, dict):
        raise AuditInputError(f"messages[{index}] must be an object")
    required = [
        "id",
        "received_at",
        "sender_email",
        "subject",
        "stream_key",
        "stream_name",
        "classification",
    ]
    missing = [field for field in required if not clean_text(message.get(field))]
    if missing:
        raise AuditInputError(
            f"messages[{index}] is missing required fields: {', '.join(missing)}"
        )
    classification = clean_text(message["classification"]).lower()
    if classification not in ALLOWED_CLASSIFICATIONS:
        raise AuditInputError(
            f"messages[{index}].classification is invalid: {classification}"
        )
    methods = clean_list(
        message.get("unsubscribe_methods", []),
        f"messages[{index}].unsubscribe_methods",
    )
    invalid_methods = [method for method in methods if method not in ALLOWED_METHODS]
    if invalid_methods:
        raise AuditInputError(
            f"messages[{index}] has invalid unsubscribe methods: "
            + ", ".join(invalid_methods)
        )
    confidence = clean_text(message.get("confidence", "low")).lower()
    if confidence not in CONFIDENCE_RANK:
        raise AuditInputError(
            f"messages[{index}].confidence must be low, medium, or high"
        )
    if message.get("folder_verified") is False:
        raise AuditInputError(
            f"messages[{index}] is not in the verified target folder"
        )
    return message


def consolidate(messages: list[dict[str, Any]], inclusive_days: int) -> list[dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for message in messages:
        groups[clean_text(message["stream_key"])].append(message)

    rows: list[dict[str, Any]] = []
    for stream_key, members in groups.items():
        parsed_members = sorted(
            members,
            key=lambda item: parse_timestamp(item["received_at"], "received_at"),
            reverse=True,
        )
        latest = parsed_members[0]
        classifications = {
            clean_text(item["classification"]).lower() for item in parsed_members
        }
        if len(classifications) != 1:
            raise AuditInputError(
                f"stream {stream_key!r} mixes classifications: "
                + ", ".join(sorted(classifications))
            )
        classification = next(iter(classifications))
        stream_names = {
            clean_text(item["stream_name"]) for item in parsed_members
        }
        if len(stream_names) != 1:
            raise AuditInputError(
                f"stream {stream_key!r} has inconsistent stream names"
            )

        methods = sorted(
            {
                method
                for item in parsed_members
                for method in clean_list(
                    item.get("unsubscribe_methods", []),
                    f"stream {stream_key}.unsubscribe_methods",
                )
            }
        )
        confidences = [
            clean_text(item.get("confidence", "low")).lower()
            for item in parsed_members
        ]
        confidence = max(confidences, key=lambda item: CONFIDENCE_RANK[item])
        notes = sorted(
            {
                clean_text(item.get("notes"))
                for item in parsed_members
                if clean_text(item.get("notes"))
            }
        )
        statuses = sorted(
            {
                clean_text(item.get("action_status"))
                for item in parsed_members
                if clean_text(item.get("action_status"))
            }
        )
        categories = sorted(
            {
                clean_text(item.get("category"))
                for item in parsed_members
                if clean_text(item.get("category"))
            }
        )
        platforms = sorted(
            {
                clean_text(item.get("platform"))
                for item in parsed_members
                if clean_text(item.get("platform"))
            }
        )
        sender_names = sorted(
            {
                clean_text(item.get("sender_name"))
                for item in parsed_members
                if clean_text(item.get("sender_name"))
            }
        )
        sender_emails = sorted(
            {clean_text(item["sender_email"]).lower() for item in parsed_members}
        )

        decision = (
            "Review"
            if classification in {"subscription", "optional-service"}
            else "Excluded"
        )
        count = len(parsed_members)
        rows.append(
            {
                "Subscription / list": next(iter(stream_names)),
                "Decision": decision,
                "Classification": classification,
                "Category": "; ".join(categories),
                "Observed messages": count,
                "Average per week": round(count * 7 / inclusive_days, 3),
                "Latest received": latest["received_at"],
                "Latest subject": clean_text(latest["subject"]),
                "Sender names": "; ".join(sender_names),
                "Sender emails": "; ".join(sender_emails),
                "Platform": "; ".join(platforms) or "Unknown",
                "Unsubscribe methods": "; ".join(methods) or "unknown",
                "Header verified": "Yes"
                if any(bool(item.get("header_verified")) for item in parsed_members)
                else "No",
                "Preference centre": "Yes"
                if any(bool(item.get("preference_center")) for item in parsed_members)
                else "No",
                "Confidence": confidence.title(),
                "Action status": "; ".join(statuses),
                "Evidence / notes": "; ".join(notes),
                "Evidence message ID": clean_text(latest["id"]),
            }
        )

    return sorted(
        rows,
        key=lambda row: (-int(row["Observed messages"]), row["Subscription / list"]),
    )


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_HEADERS)
        writer.writeheader()
        writer.writerows(rows)


def markdown_escape(value: Any) -> str:
    return clean_text(value).replace("|", "\\|")


def write_summary(
    path: Path,
    audit: dict[str, Any],
    coverage: dict[str, Any],
    review_rows: list[dict[str, Any]],
) -> None:
    lines = [
        "# Email subscription audit",
        "",
        f"- Folder: {clean_text(audit.get('folder', '')) or 'Unspecified'}",
        f"- Window: {coverage['start_date']} through {coverage['end_date']} inclusive",
        f"- Timezone: {coverage['timezone']}",
        f"- Unique messages: {coverage['unique_messages']}",
        f"- Pagination complete: {'Yes' if coverage['pagination_complete'] else 'No'}",
        f"- Review streams: {coverage['review_streams']}",
        f"- Operational streams: {coverage['operational_streams']}",
        f"- Suspicious streams: {coverage['suspicious_streams']}",
        f"- Prior-action streams: {coverage['prior_action_streams']}",
        "",
        "## Highest-frequency review items",
        "",
        "| Subscription / list | Messages | Avg/week | Method | Confidence | Decision |",
        "| --- | ---: | ---: | --- | --- | --- |",
    ]
    for row in review_rows[:15]:
        lines.append(
            "| "
            + " | ".join(
                [
                    markdown_escape(row["Subscription / list"]),
                    str(row["Observed messages"]),
                    f"{float(row['Average per week']):.1f}",
                    markdown_escape(row["Unsubscribe methods"]),
                    markdown_escape(row["Confidence"]),
                    markdown_escape(row["Decision"]),
                ]
            )
            + " |"
        )
    limitations = audit.get("limitations") or []
    lines.extend(["", "## Limitations", ""])
    if limitations:
        lines.extend(f"- {clean_text(item)}" for item in limitations)
    else:
        lines.append(
            "- Counts cover messages available in the audited folder; deleted, moved, junked, archived, or unavailable messages are outside coverage."
        )
    if not coverage["pagination_complete"]:
        lines.append("- Pagination did not reach an explicit end; coverage is partial.")
    if coverage["unverified_folder_messages"]:
        lines.append(
            f"- Folder membership could not be independently verified for {coverage['unverified_folder_messages']} messages."
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(input_path: Path, output_directory: Path) -> dict[str, Any]:
    try:
        payload = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditInputError(f"cannot read input JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise AuditInputError("input root must be an object")

    reject_raw_targets(payload)

    audit = payload.get("audit")
    raw_messages = payload.get("messages")
    if not isinstance(audit, dict):
        raise AuditInputError("audit must be an object")
    if not isinstance(raw_messages, list):
        raise AuditInputError("messages must be a list")

    start_date = parse_iso_date(audit.get("start_date"), "audit.start_date")
    end_date = parse_iso_date(audit.get("end_date"), "audit.end_date")
    if end_date < start_date:
        raise AuditInputError("audit.end_date must be on or after audit.start_date")
    inclusive_days = (end_date - start_date).days + 1

    timezone_name = clean_text(audit.get("timezone"))
    if not timezone_name:
        raise AuditInputError("audit.timezone is required")
    try:
        local_zone = ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise AuditInputError(f"unknown timezone: {timezone_name}") from exc

    messages: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    duplicates_detected = 0
    unverified_folder_messages = 0
    timestamps: list[datetime] = []

    for index, raw_message in enumerate(raw_messages):
        message = require_message(raw_message, index)
        message_id = clean_text(message["id"])
        if message_id in seen_ids:
            duplicates_detected += 1
            continue
        seen_ids.add(message_id)

        timestamp = parse_timestamp(
            message["received_at"], f"messages[{index}].received_at"
        )
        local_date = timestamp.astimezone(local_zone).date()
        if not (start_date <= local_date <= end_date):
            raise AuditInputError(
                f"messages[{index}] is outside the inclusive local-date window"
            )
        if message.get("folder_verified") is not True:
            unverified_folder_messages += 1
        timestamps.append(timestamp)
        messages.append(message)

    rows = consolidate(messages, inclusive_days)
    by_classification = Counter(
        clean_text(message["classification"]).lower() for message in messages
    )

    review_rows = [
        row
        for row in rows
        if row["Classification"] in {"subscription", "optional-service"}
    ]
    operational_rows = [
        row for row in rows if row["Classification"] == "operational"
    ]
    suspicious_rows = [
        row for row in rows if row["Classification"] == "suspicious"
    ]
    prior_action_rows = [
        row for row in rows if row["Classification"] == "prior-action"
    ]
    other_rows = [row for row in rows if row["Classification"] == "other"]

    pagination_complete = bool(audit.get("pagination_complete"))
    coverage = {
        "account": clean_text(audit.get("account")),
        "folder": clean_text(audit.get("folder")),
        "folder_id": clean_text(audit.get("folder_id")),
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "inclusive_days": inclusive_days,
        "timezone": timezone_name,
        "pages_scanned": int(audit.get("pages_scanned") or 0),
        "pagination_complete": pagination_complete,
        "pagination_gaps": audit.get("pagination_gaps") or [],
        "input_messages": len(raw_messages),
        "unique_messages": len(messages),
        "duplicates_detected": duplicates_detected,
        "duplicates_removed_before_input": int(audit.get("duplicates_removed") or 0),
        "unverified_folder_messages": unverified_folder_messages,
        "earliest_received": min(timestamps).isoformat() if timestamps else "",
        "latest_received": max(timestamps).isoformat() if timestamps else "",
        "message_classification_counts": dict(sorted(by_classification.items())),
        "review_streams": len(review_rows),
        "operational_streams": len(operational_rows),
        "suspicious_streams": len(suspicious_rows),
        "prior_action_streams": len(prior_action_rows),
        "other_streams": len(other_rows),
        "limitations": audit.get("limitations") or [],
    }

    output_directory.mkdir(parents=True, exist_ok=True)
    write_csv(output_directory / "subscriptions.csv", review_rows)
    write_csv(output_directory / "operational.csv", operational_rows)
    write_csv(output_directory / "suspicious.csv", suspicious_rows)
    write_csv(output_directory / "prior-actions.csv", prior_action_rows)
    write_csv(output_directory / "other.csv", other_rows)
    (output_directory / "coverage.json").write_text(
        json.dumps(coverage, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    write_summary(
        output_directory / "summary.md",
        audit,
        coverage,
        review_rows,
    )
    return coverage


def main() -> int:
    args = parse_args()
    try:
        coverage = build(args.input_json, args.output_directory)
    except AuditInputError as exc:
        print(f"Audit input error: {exc}", file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "status": "ok",
                "unique_messages": coverage["unique_messages"],
                "review_streams": coverage["review_streams"],
                "pagination_complete": coverage["pagination_complete"],
                "output_directory": str(args.output_directory.resolve()),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

