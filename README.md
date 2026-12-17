# testcase-agent-template

Reusable template for creating **per-feature test-case agent workspaces**.
Standalone — it does **not** modify the existing Cursor skill
`~/.cursor/skills/ieee829-istqb-testcases/` (that skill keeps working as-is for
the accessories project).

## Contents
| File | Purpose |
|---|---|
| `AGENTS.md` | Feature profile + workflow + IEEE 829/ISTQB 15-column format rules (template with `{{...}}` placeholders) |
| `domain-spec.md` | Product-truth skeleton: functional areas, AC table, `REQ_*` catalog, Open Questions |
| `story.md` | Raw user story container — **read-only input, never generated from** |
| `SKILL.md` | Shared dispatcher skill (**new** skill name: `feature-testcase-agent`) — process/format only, no product content |
| `scripts/validate_csv.py` | 15-column validator (copy of the current standard) |
| `csv-header.csv` | Pre-seeded 15-column CSV header |
| `bootstrap.sh` | Creates a new feature workspace from this template |

## Source-of-truth chain (enforced)
```
story.md (raw, immutable input)
   ↓  extract ACs + rules → gap check → sign-off
domain-spec.md  = single product truth (only generation source)
   ├─ AC list (original IDs kept)
   ├─ REQ_* catalog (traceability contract)
   └─ enums / test data
   ↓  every AC/REQ → ≥1 TC
<slug>_TestCases_IEEE829.csv  (derived, regenerable)
```
Rules: AGENT/SKILL files hold **zero** product rules; the CSV is an output and
must never be hand-edited without patching `domain-spec.md` first.
**Expected outcomes must be comparable** with the actual result — subjective
("look good", "user friendly") or deferred ("subject to agreed behavior")
outcomes are marked `Incomplete — …` in the AC table and written as
`TBD — <reason> (AC-xx)` in the CSV, never invented.

## Bootstrap a new feature
```bash
/home/deepak/testcase-agent-template/bootstrap.sh <slug> <TASK_ID> "<Feature Name>"
# e.g.
/home/deepak/testcase-agent-template/bootstrap.sh checkout CHK "Checkout"
```
Creates `<template-parent>/<slug>-tests/` with all files substituted.

## Install the shared skill (optional, adds a NEW skill)
```bash
mkdir -p ~/.cursor/skills/feature-testcase-agent/scripts
cp /home/deepak/testcase-agent-template/SKILL.md ~/.cursor/skills/feature-testcase-agent/
cp /home/deepak/testcase-agent-template/scripts/validate_csv.py ~/.cursor/skills/feature-testcase-agent/scripts/
```
Do **not** overwrite `~/.cursor/skills/ieee829-istqb-testcases/`.

## Bootstrap checklist per feature
1. Run `bootstrap.sh`
2. Paste raw story into `story.md`
3. Distil into `domain-spec.md` (functional areas + AC table + `REQ_*` catalog)
4. Story ↔ spec gap check (report missing ACs / uncovered requirements → Open Questions)
5. Human sign-off on `domain-spec.md`
6. Generate CSV (15 cols, atomic steps, `NA`/`TBD` rules)
7. Validate: `python3 scripts/validate_csv.py <csv>` → fix until `OK`
8. Reply: Added/Updated/Obsolete IDs + counts (scenario/Automation/Level/Priority) + Open Questions

## Shared vs per-feature
| Shared (edit once, in template/SKILL) | Per feature (workspace) |
|---|---|
| 15-col schema, CSV mechanics, `NA`/`TBD` rules | `domain-spec.md` product truth |
| Test Level decision tree, Priority, Status lifecycle | enums / taxonomy / test data |
| Scenario labels, design techniques, no-hallucination | Task ID, TC ID pattern, platforms |
| Validator, update protocol | `story.md`, Open Questions log |
