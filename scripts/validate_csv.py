#!/usr/bin/env python3
"""Validate IEEE 829 / ISTQB multi-row test case CSV structure (15-column schema)."""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

REQUIRED = [
    "Test Case ID",
    "Task ID",
    "Requirement ID",
    "Test Scenarios",
    "Test Case",
    "Test Case Description",
    "Pre Condition",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Priority",
    "Automation",
    "Test Level",
    "Status",
    "Notes/Defect ID",
]

META_BLANK_ON_STEPS = [
    "Test Case ID",
    "Task ID",
    "Requirement ID",
    "Test Scenarios",
    "Test Case",
    "Test Case Description",
    "Pre Condition",
    "Priority",
    "Automation",
    "Test Level",
    "Status",
    "Notes/Defect ID",
]

META_REQUIRED_ON_FIRST = [
    "Task ID",
    "Requirement ID",
    "Test Scenarios",
    "Test Case",
    "Test Case Description",
    "Pre Condition",
    "Priority",
    "Automation",
    "Test Level",
    "Status",
]

ALLOWED_AUTO = {"Yes", "No", "Partial"}
ALLOWED_LEVEL = {"Unit", "Integration", "E2E", "Regression", "System"}
ALLOWED_PRIORITY = {"P1", "P2", "P3"}
ALLOWED_STATUS = {"Active", "Obsolete"}
SCENARIO_PREFIXES = ("[Positive]", "[Negative]", "[Edge]")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python validate_csv.py <file.csv>")
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        return 1

    errors: list[str] = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != REQUIRED:
            errors.append(
                f"Header mismatch.\nExpected: {REQUIRED}\nActual:   {reader.fieldnames}"
            )

        rows = list(reader)
        if not rows:
            errors.append("CSV has no data rows")

        current_id = None
        seen_ids: set[str] = set()
        counts = {"Positive": 0, "Negative": 0, "Edge": 0}
        levels: Counter[str] = Counter()
        priorities: Counter[str] = Counter()
        statuses: Counter[str] = Counter()
        requirements: set[str] = set()

        for i, row in enumerate(rows, start=2):
            tc_id = (row.get("Test Case ID") or "").strip()
            steps = (row.get("Test Steps") or "").strip()
            data = row.get("Test Data")
            expected = (row.get("Expected Result") or "").strip()

            if tc_id:
                if tc_id in seen_ids:
                    errors.append(f"L{i}: duplicate Test Case ID {tc_id}")
                seen_ids.add(tc_id)
                current_id = tc_id

                scenario = (row.get("Test Scenarios") or "").strip()
                if not scenario.startswith(SCENARIO_PREFIXES):
                    errors.append(
                        f"L{i}: Test Scenarios must start with [Positive]/[Negative]/[Edge]"
                    )
                else:
                    if scenario.startswith("[Positive]"):
                        counts["Positive"] += 1
                    elif scenario.startswith("[Negative]"):
                        counts["Negative"] += 1
                    elif scenario.startswith("[Edge]"):
                        counts["Edge"] += 1

                for col in META_REQUIRED_ON_FIRST:
                    if not (row.get(col) or "").strip():
                        errors.append(f"L{i}: first row of {tc_id} missing {col}")

                prio = (row.get("Priority") or "").strip()
                if prio and prio not in ALLOWED_PRIORITY:
                    errors.append(
                        f"L{i}: Priority must be P1|P2|P3, got {prio!r}"
                    )
                elif prio:
                    priorities[prio] += 1

                status = (row.get("Status") or "").strip()
                if status and status not in ALLOWED_STATUS:
                    errors.append(
                        f"L{i}: Status must be Active|Obsolete, got {status!r}"
                    )
                elif status:
                    statuses[status] += 1
                    if status == "Obsolete" and not (
                        row.get("Notes/Defect ID") or ""
                    ).strip():
                        errors.append(
                            f"L{i}: Obsolete {tc_id} must record reason in Notes/Defect ID"
                        )

                auto = (row.get("Automation") or "").strip()
                if auto and auto not in ALLOWED_AUTO:
                    errors.append(f"L{i}: Automation must be Yes|No|Partial, got {auto!r}")

                level = (row.get("Test Level") or "").strip()
                if level and level not in ALLOWED_LEVEL:
                    errors.append(
                        f"L{i}: Test Level must be Unit|Integration|E2E|Regression|System, got {level!r}"
                    )
                elif level:
                    levels[level] += 1

                req = (row.get("Requirement ID") or "").strip()
                if req:
                    if req.upper() == "N/A":
                        errors.append(f"L{i}: use requirement IDs, not N/A")
                    for token in req.split(";"):
                        token = token.strip()
                        if token:
                            requirements.add(token)

                module = (row.get("Test Case") or "").strip()
                if scenario and module and scenario == module:
                    errors.append(
                        f"L{i}: Test Case and Test Scenarios must not be interchangeable/same"
                    )
            else:
                if current_id is None:
                    errors.append(f"L{i}: step row before any Test Case ID")
                for col in META_BLANK_ON_STEPS:
                    val = row.get(col, "")
                    if val not in ("", None):
                        errors.append(
                            f"L{i}: step row must leave {col} blank, got {val!r}"
                        )

            if not steps:
                errors.append(f"L{i}: Test Steps is required")
            if data is None or str(data).strip() == "":
                errors.append(f"L{i}: Test Data must be NA or concrete value (not blank)")
            elif str(data).strip().upper() == "N/A":
                errors.append(f"L{i}: use NA not N/A")
            if not expected:
                errors.append(f"L{i}: Expected Result is required")

        if not errors:
            print("OK")
            print(f"Test cases: {len(seen_ids)}")
            print(
                f"Positive={counts['Positive']} Negative={counts['Negative']} Edge={counts['Edge']}"
            )
            print("Priority:", dict(sorted(priorities.items())))
            print("Status:", dict(sorted(statuses.items())))
            print("Test Level:", dict(levels))
            print(f"Distinct Requirement IDs used: {len(requirements)}")
            return 0

    print(f"FAILED ({len(errors)} issues)")
    for e in errors[:50]:
        print(f"- {e}")
    if len(errors) > 50:
        print(f"... and {len(errors) - 50} more")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
