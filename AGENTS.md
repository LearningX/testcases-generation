# {{FEATURE_NAME}} — Test Case Agent (single source: AGENTS.md)

Use this file with the shared skill **`feature-testcase-agent`** (template skill: `SKILL.md` in this folder).  
This file merges **feature profile + agent workflow + IEEE 829 / ISTQB format rules**. Do not use a separate format file.

**IEEE 829 scope:** this agent covers the *test case specification* clause only. Test plan, test log, incident report and summary are out of scope.

## Feature profile (fill once, never hardcode elsewhere)
| Key | Value |
|---|---|
| Feature name | {{FEATURE_NAME}} |
| Workspace | {{WORKSPACE}} |
| Story file (raw input, read-only) | `story.md` |
| Product truth (generation source) | `domain-spec.md` |
| Test suite CSV | `{{FEATURE_SLUG}}_TestCases_IEEE829.csv` |
| Task ID | `{{TASK_ID}}` |
| TC ID pattern | `TC_001`, `TC_002`, ... (local to this CSV) |
| Platforms & scope | {{PLATFORMS}} |
| Validator | `scripts/validate_csv.py` (workspace copy) |

Validate:
```bash
nix-shell -p python312 --run 'python3 {{WORKSPACE}}/scripts/validate_csv.py {{WORKSPACE}}/{{FEATURE_SLUG}}_TestCases_IEEE829.csv'
```

## How to prompt
- `Generate full {{FEATURE_NAME}} test cases from domain-spec using AGENTS.md`
- `Update test cases:` then paste the requirement change
- `Add cases for <feature>` / `Mark obsolete TC_0xx because <reason>`

## Sources of truth (strict chain)
1. `story.md` — raw user story / ACs, **immutable input**. Never generate test cases directly from it.
2. `domain-spec.md` — distilled, testable product truth + AC list + `REQ_*` catalog. **The only generation source.**
3. `AGENTS.md` (this file) — process + format only; **contains zero product rules**.
4. CSV — derived artifact; regenerable from `domain-spec.md`, never hand-edited without patching the spec first.

When new user stories / acceptance criteria arrive:
1. Merge them into `domain-spec.md` **first** (keep the AC IDs).
2. Run a **story ↔ spec gap check** and report missing ACs / uncovered requirements as **Open Questions**.
3. Run an **expected-outcome quality check**: every AC must have a comparable outcome — mark non-comparable/missing ones `Incomplete — …` (see Generate/update hard rules).
4. Get sign-off before regenerating the CSV.

## Update protocol
1. Update `domain-spec.md` first (product truth; merge any new story / AC content)
2. Patch CSV (add / update / obsolete) — **do not renumber** unrelated IDs
   - Obsolete = set `Status` to `Obsolete` and record the reason + date in `Notes/Defect ID`; **never delete rows**
3. Re-validate CSV
4. Reply with Added / Updated / Obsolete IDs, counts by scenario + Automation + Test Level + Priority, and an **Open Questions** list (one entry per `TBD` used)

## Defaults
- Task ID: `{{TASK_ID}}`
- IDs: `TC_001`, `TC_002`, ... when no story ID exists; `TC_[STORY_ID]_[NNN]` (e.g. `TC_AUTH_001`) when a story ID is provided
- Requirement ID: `AC-xx` when the story defines it, else `REQ_<NAME>` from `domain-spec.md`; multiple IDs separated by `;`
- Priority: `P1` | `P2` | `P3`
- Status: `Active` | `Obsolete`
- Automation: `Yes` | `No` | `Partial`
- Test Level: `Unit` | `Integration` | `E2E` | `Regression` | `System`
- Scenario labels only: `[Positive]` `[Negative]` `[Edge]`

## Generate / update hard rules
- Do **NOT** hallucinate UI labels, API codes, permissions, or timings not in `domain-spec.md`
- **Missing-info fallback:** if `domain-spec.md` does not define a value, label, limit, message or option list, write `TBD` in that cell (never invent a value) and list the gap under **Open Questions** in the reply
- **Don't invent requirements, fields, steps or numbers** — everything in the CSV must trace to `domain-spec.md`. In the reply, list **Assumptions** (interpretations you made) and **Open Questions** (missing info needing an answer) as two separate sections — never merge them
- **Comparable expected results only:** an expected outcome is acceptable only if a tester can decide **pass/fail deterministically** by comparing it with the actual result (exact string, count, list, state, visible position). Reject and **mark**:
  - `Incomplete — missing expected criteria` — the story/AC states no outcome
  - `Incomplete — non-comparable outcome` — subjective wording: "look good", "user friendly", "reasonable", "appropriate", "nice", "smooth", "satisfied", "enhance quality"
  - `Incomplete — expected criteria not defined` — deferred wording: "subject to agreed/approved/TBD behavior"
  Handling: mark it in the `domain-spec.md` AC table, add it to **Open Questions**, and in the CSV write `TBD — <reason> (AC-xx)` in Expected Result. **Never invent an outcome, never leave Expected Result blank.**
- Concrete test data only; when a step has no data use `NA` (not blank, not `N/A`)
- One atomic action per Test Steps row; do not merge scenarios
- Always write/update `.csv` (never markdown tables as the suite)
- After write: run validator and fix until OK

## Traceability rules (Requirement ID)
- Every test case carries **at least one** `Requirement ID`: an AC ID from the story (`AC-01`, `AC-07A`, ...) or a `REQ_*` ID from `domain-spec.md`
- Every requirement / AC listed in `domain-spec.md` must map to **at least one** test case
- Multiple IDs in one cell, separated by `;` (e.g. `AC-16;REQ_MULTI_SELECT`)
- The validator rejects an empty `Requirement ID` on a first row

## Priority rules
| Priority | Meaning | Assign when |
|---|---|---|
| **P1** | Release blocker | Core path or data integrity: happy path save, gating, persistence guarantees, access control, platform smoke |
| **P2** | Core functional | Covers an AC / requirement's main positive or negative behaviour; run every cycle |
| **P3** | Edge / polish | Boundary values, enumeration coverage, optional metadata, conditional-scope features |

## Test Level rules (why this level)

Assign **exactly one primary level** per test case using this decision order — **first match wins**:

1. **`System`** — pass/fail is a **human visual judgement of real model / backend output** (placement, rendering, content quality on generated output).
   *Why:* the assertion is whole-system behaviour of an external engine, not a UI state → `Automation = No`.
2. **`E2E`** — the expected result requires a **generated artefact or persisted end-to-end result** to verify (full journey incl. backend round trip).
   *Why:* the assertion crosses UI → service → persistence; it cannot pass on screen state alone.
3. **`Regression`** — the case is on the **approved release smoke / critical-path list** (login gate, core save, primary gating, data integrity, platform smoke).
   *Why:* local convention — Regression is an ISTQB test *type*, not a test level; it is used only to flag must-run release gates. Override the natural level (1/2/4/5) **only** when the primary purpose of the case is the release gate. The gate list needs Product/QA sign-off.
4. **`Integration`** — multi-screen flow **inside the app with no backend round trip** (navigation, dropdowns, validation pop-ups, local edits, empty states, search).
   *Why:* screens integrate with each other, but no generated result is needed for the expected result to pass.
5. **`Unit`** — isolated pure logic exercised without navigation (rare in mobile UI suites; e.g. a single option-filtering function).
   *Why:* component-level only; never assign to a UI journey.

Anti-patterns (reject on review):
- Do **not** mark a tab / dropdown / validation case `E2E` merely because it sits in the same feature.
- Do **not** mark a visual-quality case `System` unless pass/fail genuinely needs the real generated output.
- Do **not** assign `System` to anything expecting a deterministic UI string — those are `Integration`.
- `Automation = No` ⇒ level is almost always `System`; `Automation = Yes` ⇒ almost never `System`.

## Scenario labels
- `[Positive]` — valid input; expected behaviour works
- `[Negative]` — invalid input, blocked action, missing permission, system error
- `[Edge]` — boundary values (min/max), one-per-category limits, low-confidence / ambiguous states, state transitions, exact label / enumeration checks

## Coverage checklist
- Positive flows (valid behaviour)
- Negative flows (invalid / missing / unauthorised / system errors)
- Edge + boundary values
- Failure handling
- 100% requirements traceability to `domain-spec.md` via `Requirement ID`
- Apply test design techniques: **equivalence partitioning**, **boundary value analysis**, **state transition**, **decision tables**, **error guessing**

---

# Test case design following IEEE 829 and ISTQB standards

## Output Format (MANDATORY — Excel/CSV Compatible)

### Column Structure (STRICT ORDER — 15 columns)

Test Case ID, Task ID, Requirement ID, Test Scenarios, Test Case, Test Case Description, Pre Condition, Test Steps, Test Data, Expected Result, Priority, Automation, Test Level, Status, Notes/Defect ID

Notes:
- **Requirement ID**: at least one value; `;` separated; `AC-xx` or `REQ_*`.
- **Priority** allowed values: `P1`, `P2`, `P3`.
- **Status** allowed values: `Active`, `Obsolete`.
- **Automation** allowed values: `Yes`, `No`, `Partial`.
- **Test Level** allowed values: `Unit`, `Integration`, `E2E`, `Regression`, `System` (exactly one primary value per test case; assign by the Test Level rules above).
- **Notes/Defect ID**: free text; blank allowed for `Active` cases; **required content** when `Status = Obsolete` (reason + date) or when a defect ID is linked.

### CSV Formatting Rules (CRITICAL)

#### 1. Multi-row Test Case Structure
- One test case spans **multiple rows**
- First row → contains all test case metadata + Step 1
- Subsequent rows → represent Steps 2, 3, etc.

#### 2. Step Rows Rules
For all rows after the first row of a test case:
- Leave these columns **blank** (empty string, no spaces):
  Test Case ID, Task ID, Requirement ID, Test Scenarios, Test Case, Test Case Description,
  Pre Condition, Priority, Automation, Test Level, Status, Notes/Defect ID
- Only fill:
  - Test Steps
  - Test Data
  - Expected Result

#### 3. Additional Constraints
- Do NOT repeat Test Case ID in step rows
- Each step must be **atomic (one action per row)**
- Do NOT combine multiple actions in one step
- No merged cells / nested formatting / markdown tables in output
- Wrap any field containing a comma inside double quotes (e.g., "Enter first name, last name")
- Email addresses and URLs must be plain text — no markdown link formatting
- `Requirement ID`, `Priority`, `Automation`, `Test Level` and `Status` are **mandatory** on every first row
