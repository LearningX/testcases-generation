---
name: feature-testcase-agent
description: >-
  Generates and updates IEEE 829 / ISTQB Excel-compatible CSV test cases for a
  feature workspace (15-column schema with Requirement ID traceability,
  Priority, Status, Test Level, Automation). Use when the user asks for test
  cases for a feature, asks to update test cases after a requirement or user
  story change, or provides new acceptance criteria that must be merged into the
  source of truth before regenerating a suite.
disable-model-invocation: true
---

# Feature Test Case Agent (dispatcher — shared, no product content)

This skill owns **process + format only**. Product truth lives in each feature workspace.

## Resolve the feature first
1. Determine which feature workspace the request is about (ask if ambiguous).
2. Read that workspace's **`AGENT.md`** first — it contains the feature profile
   (Task ID, paths, platforms) and merges workflow + mandatory format rules.
3. Read product truth: `<workspace>/domain-spec.md`.
4. Raw story (input only): `<workspace>/story.md`.

Workspace layout:
```
<workspace>/
  AGENT.md          # feature profile + workflow + format rules
  story.md          # raw user story — immutable input
  domain-spec.md    # distilled testable truth + AC list + REQ catalog
  <slug>_TestCases_IEEE829.csv
  scripts/validate_csv.py
```

## When to use
- Generate a full CSV suite from `domain-spec.md`
- Update a suite after a **requirement / user story change**
- Enforce the mandatory 15-column CSV structure, traceability and no-hallucination rules

## Inputs to collect (if missing)
1. **Mode:** `generate` (new suite) or `update` (delta on existing CSV/spec)
2. **Feature workspace** path
3. Story / change source (`story.md` or pasted change notes)
4. Task ID / Story ID (from the workspace profile; never invent Jira IDs)

## Workflow

### A) Generate (new suite)
1. Read workspace `AGENT.md`; follow its rules **verbatim**.
2. Read `domain-spec.md`. If the workspace has raw `story.md` content not yet
   merged into the spec → **merge first**, run a story ↔ spec gap check, report gaps.
3. Map every `AC-*` / `REQ_*` to unique Positive / Negative / Edge cases
   (equivalence partitioning, BVA, state transition, decision tables, error guessing).
4. Assign Priority, Automation, Test Level using the AGENT.md rules (level decision order, first match wins).
5. Write the CSV (15 columns, multi-row atomic steps, `NA` for non-applicable data).
6. Run `python3 <workspace>/scripts/validate_csv.py <csv>` and fix until OK.
7. Report counts by scenario + Automation + Test Level + Priority,
   Requirement-ID coverage, and an **Open Questions** list (every `TBD` used).

### B) Update (requirement / story change)
1. Read the user's change description.
2. Update `domain-spec.md` first (merge ACs, keep IDs); gap-check against the story.
3. Patch CSV — add / update / obsolete; **do not renumber** unrelated IDs.
4. Obsolete = set `Status = Obsolete` + reason/date in `Notes/Defect ID`; never delete rows.
5. Re-validate CSV.
6. Report Added / Updated / Obsolete IDs, counts, Open Questions.

## Hard rules (never violate)
Follow the workspace `AGENT.md` exactly. Summary:
- No product knowledge beyond `domain-spec.md`; missing value → `TBD` + Open Questions
- `NA` for non-applicable test data (not `N/A`, not blank)
- Atomic steps; no merged scenarios; no markdown tables as the suite
- Requirement ID / Priority / Automation / Test Level / Status mandatory on every first row
- Enums: Priority `P1|P2|P3` · Automation `Yes|No|Partial` ·
  Test Level `Unit|Integration|E2E|Regression|System` · Status `Active|Obsolete` ·
  Scenarios `[Positive]|[Negative]|[Edge]`

## Output
Always write/update a `.csv` in the feature workspace. Validate with the workspace
copy of `scripts/validate_csv.py`.
