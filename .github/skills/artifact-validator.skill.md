# Skill Name: Artifact Validator Skill

## Description

A reusable procedural skill for checking generated artifact files before an agent marks a phase complete. It validates Markdown structure, meaningful content, and traceability to the sources or requirements used to create the artifact.

## When to Use

Use this skill before marking any phase that produces or updates an artifact as complete. Validate each generated Markdown artifact in the phase.

## Validation Procedure

1. Identify every artifact file generated or updated during the current phase and confirm each expected file exists at its intended path.
2. Read each artifact in full and check its Markdown structure:
   - Include a clear top-level heading (`#`) that identifies the artifact.
   - Use descriptive section headings (`##` and, where needed, `###`) in a logical hierarchy.
   - Keep heading levels sequential; do not skip levels for visual styling.
3. Check every content block under a heading:
   - It must contain meaningful, non-whitespace content.
   - Do not leave empty sections, placeholder text, or unresolved markers such as `TODO` or `TBD`.
   - If a section does not apply, state that explicitly instead of leaving it blank.
4. Check trace references:
   - Identify the source material, requirements, issue, files, or other evidence used to create the artifact.
   - Include clear references in the artifact, such as a ticket key and URL, source file paths, or a `## References` section with source links.
   - Confirm each reference is specific enough for another agent to locate and verify the source.
   - Do not invent references. If the source is unavailable, state that limitation and report the missing traceability.
5. If any check fails, report the artifact path and specific issue, correct it when authorized and possible, then rerun the validation.
6. Mark the phase complete only after all generated artifacts pass validation. Provide a brief validation summary listing the checked files and any remaining limitations.

## Completion Criteria

An artifact passes only when it exists at the intended path, has readable and properly nested Markdown headings, has no empty or unresolved content blocks, and includes verifiable trace references. A failed check or unresolved limitation must be surfaced and must not be reported as a successful validation.
