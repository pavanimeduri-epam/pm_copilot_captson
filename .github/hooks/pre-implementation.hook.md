# Hook Name: Pre-Implementation Quality Gate Hook

## Purpose

An automated or procedural verification gate that runs immediately after Phase 4 (Implementation Planning) and before Phase 5 (Implementation) begins. It ensures that no production code is written until all required upstream SDLC artifacts are present and structurally valid.

## Mandatory Upstream Artifacts Checked

Replace `JIRA-ID` with the Jira issue key for the current workflow. Verify the existence and non-zero content of:

1. `artifacts/JIRA-ID/requirements.md`
2. `artifacts/JIRA-ID/architecture.md`
3. `artifacts/JIRA-ID/design-review.md`
4. `artifacts/JIRA-ID/impl-plan.md`

## Structural Heading Checks

Each artifact must contain a non-empty top-level heading and the following required section headings:

| Artifact | Required headings |
|---|---|
| `requirements.md` | `#`, `## Functional Requirements`, `## Non-Functional Requirements` |
| `architecture.md` | `#`, `## Components and Responsibilities`, `## Data Flow`, `## Requirements Traceability` |
| `design-review.md` | `#`, `## Findings`, `## Open Questions and Residual Risks` |
| `impl-plan.md` | `#`, `## Data Models`, `## Core Logic`, `## Interfaces`, `## Tests`, `## Blocked Work Summary` |

Heading text may be followed by a descriptive suffix after a colon or em dash. Do not treat a file as valid merely because it contains headings: verify that required sections contain meaningful, non-whitespace content and no unresolved placeholders.

## Execution Procedure (Instructions for Agent / Orchestrator)

When the pipeline reaches the pre-implementation gate, execute the following protocol:

1. **File Check:** Inspect `artifacts/JIRA-ID/` and confirm all four mandatory files exist.
2. **Content Validation:** Confirm each file is greater than zero bytes, has a meaningful top-level heading, contains its required structural headings, and has non-empty content under each required section.
3. **Placeholder Check:** Confirm none of the required files contains unresolved markers such as `TODO`, `TBD`, or an unreplaced `JIRA-ID`.
4. **Decision Gate:**
   - **PASS:** If every artifact passes all checks, log: `[HOOK PASSED] Pre-implementation quality gate cleared. Proceeding to Phase 5: Implementation.`
   - **FAIL — missing or empty file:** Halt execution immediately, log: `[HOOK FAILED] Missing mandatory artifact: [filename]. Implementation blocked until resolved.`, and prompt the user to complete the missing upstream phase.
   - **FAIL — invalid structure or unresolved placeholder:** Halt execution immediately, identify the file and failed check, and prompt the user to resolve the upstream artifact before implementation.

## Constraints

- Do not write or modify production code before this gate passes.
- Do not infer approval from the mere presence of an artifact; validate its structure and content.
- Report the exact missing file or failed validation check. Do not claim a pass if any required check fails.
