# Domain spec — {{FEATURE_NAME}} (source of truth)

> Derived from `story.md`. Update this file when product rules change (or a new
> story / AC list arrives), then regenerate/patch the CSV.
> **Never write test cases from the raw story — only from this file.**

## Platforms & test scope
- Mobile app: **iOS + Android** (adjust)
- Tests: **UI + E2E**
- Automation direction: {{PLATFORMS}}

## Phase relationship / preconditions
- Describe what must exist before this feature can run (prerequisites, upstream phases).

## <Functional area 1>
- One rule per bullet. Concrete values only — no "should be fast", use numbers.
- Keep dropdown / enum values as tables so boundary tests can be derived.

## <Functional area 2>
- ...

## Acceptance criteria (paste from story, keep original IDs)
| AC | Statement | Status |
|---|---|---|
| AC-01 | _paste verbatim_ | Verified / Gap |
| AC-01A | _paste verbatim_ | Verified / Gap |

Gap-check rule: every AC must map to ≥1 `REQ_*`/test case; report any AC with no
test coverage and any story requirement with no AC as **Open Questions**.

## Requirement IDs (for CSV traceability)
Every `REQ_*` below maps to a section of this file; every ID must be used by ≥1 test case.

| ID | Source section |
|---|---|
| REQ_{{FEATURE_SLUG}}_001 | <Functional area 1> |
| REQ_{{FEATURE_SLUG}}_002 | <Functional area 2> |

## Out of scope
- Explicit exclusions (so negative tests are not written for them).

## Open Questions / TBD log
- TBD items block test-data accuracy; list every `TBD` cell source here until resolved.

## Default IDs for CSV
- Task ID: `{{TASK_ID}}`
- Test Case ID pattern when no Jira story: `TC_001`, `TC_002`, ...
