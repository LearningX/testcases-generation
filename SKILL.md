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
2. Read that workspace's **`AGENTS.md`** first — it contains the feature profile
   (Task ID, paths, platforms) and merges workflow + mandatory format rules.
3. Read product truth: `<workspace>/domain-spec.md`.
4. Raw story (input only): `<workspace>/story.md`.

Workspace layout:
```
<workspace>/
  AGENTS.md         # feature profile + workflow + format rules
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
1. Read workspace `AGENTS.md`; follow its rules **verbatim**.
2. Read `domain-spec.md`. If the workspace has raw `story.md` content not yet
   merged into the spec → **merge first**, run a story ↔ spec gap check, report gaps.
3. Map every `AC-*` / `REQ_*` to unique Positive / Negative / Edge cases
   (equivalence partitioning, BVA, state transition, decision tables, error guessing).
4. Assign Priority, Automation, Test Level using the AGENTS.md rules (level decision order, first match wins).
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

## DO (always)
- Read the workspace `AGENTS.md` first and follow it **exactly**
- Generate only from `domain-spec.md` (never from raw `story.md`)
- Merge new stories/ACs into `domain-spec.md` **before** touching the CSV
- Use `NA` for non-applicable test data; `TBD` + Open Questions for undefined values
- Make every step atomic (one action per row)
- Fill Requirement ID / Priority / Automation / Test Level / Status on every first row
- Run the validator and fix until it prints `OK`
- Report Added / Updated / Obsolete IDs, counts, and Open Questions

## NEVER (hard don'ts)
1. **Don't** generate test cases directly from `story.md` — always from `domain-spec.md`
2. **Don't** invent values: UI labels, API codes, messages, thresholds, option lists,
   permissions or timings that are not in `domain-spec.md` → write `TBD` instead
3. **Don't** use `N/A` or leave Test Data / Expected Result blank → use `NA`
4. **Don't** merge scenarios or combine two actions in one step
5. **Don't** renumber existing `TC_xxx` IDs during an update
6. **Don't** delete CSV rows → set `Status = Obsolete` + reason/date in `Notes/Defect ID`
7. **Don't** hand-edit the CSV without patching `domain-spec.md` first
8. **Don't** put product rules inside `AGENTS.md` / `SKILL.md` (format + process only)
9. **Don't** output markdown tables as the suite — always write the `.csv`
10. **Don't** repeat the Test Case ID on step rows or fill meta columns on step rows
    (step rows: only Test Steps, Test Data, Expected Result)
11. **Don't** assign more than one Test Level per case; use the decision order
    (System → E2E → Regression → Integration → Unit, first match wins)
12. **Don't** mark a case `E2E` unless it needs a generated result, or `System`
    unless a human must judge real output; `Automation=No` ⇒ almost always `System`
13. **Don't** use scenario labels other than `[Positive]`, `[Negative]`, `[Edge]`
14. **Don't** swap the `Test Case` (module) and `Test Scenarios` (label + title) columns
15. **Don't** skip the validator or claim done while it prints `FAILED`
16. **Don't** accept an expected result that cannot be compared with the actual result —
    subjective wording ("look good", "user friendly", "reasonable", "appropriate",
    "smooth", "satisfied") is non-comparable → mark the AC
    `Incomplete — non-comparable outcome` and write `TBD — <reason> (AC-xx)` in Expected Result
17. **Don't** invent expected outcomes for stories/ACs that state none —
    mark `Incomplete — missing expected criteria` (or `…expected criteria not defined`
    when deferred to "agreed/approved behavior"), log in Open Questions, never leave blank
18. **Don't** invent requirements, fields, steps or numbers not in `domain-spec.md`;
    report **Assumptions** (interpretations you made) and **Open Questions**
    (missing info) as two separate sections in the reply — never merge them

## Allowed enums (exact strings)
- Priority: `P1` | `P2` | `P3`
- Automation: `Yes` | `No` | `Partial`
- Test Level: `Unit` | `Integration` | `E2E` | `Regression` | `System`
- Status: `Active` | `Obsolete`
- Scenarios: `[Positive]` | `[Negative]` | `[Edge]`

## Output
Always write/update a `.csv` in the feature workspace. Validate with the workspace
copy of `scripts/validate_csv.py`.
