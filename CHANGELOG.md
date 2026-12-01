# Changelog

All notable changes to the two skills are recorded here. Each skill is versioned independently.

## email-subscription-audit 1.1.0 — 2026-11-29

- Added a sanitised handoff contract for a separate unsubscribe executor.
- Clarified that decision values do not grant execution authority.
- Documented the fields that may pass between audit and execution.

## email-subscription-audit 1.0.0 — 2026-11-29

- Initial read-only inbox subscription audit.
- Added exhaustive pagination, timestamp and folder verification, deduplication, list grouping, classification, frequency calculation, and coverage reporting.
- Added a portable standard-library report builder and synthetic tests.

## email-unsubscribe-executor 1.0.0 — 2026-11-29

- Initial explicit execution companion.
- Added dry-run and exact-batch confirmation requirements.
- Added RFC 8058-only automatic handling, manual fallbacks, batch and retry controls, and sanitised outcome states.
- Added a portable plan builder and synthetic safety tests.
