# Implementation

- Module: G30
- Concern: Authorized implementation: scope, baseline, by-ID operations, change logging, copying and verification, and rollback
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G21, G31, G32

## Scope

This module defines how authorized work is executed in a run that moves, renames, copies or removes Drive items (G32-22). The audit that closes every task is in G31. Run folders, notifications and improvement reports are in G32. Domain modules define what the work must achieve.

## Authority

**G30-01** Implementation requires an authorized scope (G00-04).

**G30-02** Apply this module to the operations identified in G32-22. Verify the result under G31 and keep the evidence specified in G32.

## Implementation steps

**G30-03** Capture fresh IDs, names, parents and file types. Before the first change, record the available comparison evidence for the planned operation under G30-09, G30-13 or G30-15, including binary checksums and sizes where those rules require them.

**G30-04** Start each new kind of change with a small pilot of unambiguous records.

**G30-05** Rename or move existing Drive items by ID rather than downloading and recreating them. Preserve file IDs where possible.

**G30-06** Check that the intended contents remain readable. Test shortcut behavior before broad use.

**G30-07** Log each operation in Change Log.md with the columns of core/schemas/Change Log.md, including the new ID where copying is explicitly justified.

**G30-08** Compare the result with the baseline, accounting for intentionally created guides or folders, and resolve unexpected differences before expanding the batch.

**G30-09** Review duplicates separately from structural moves. For binary duplicates, use available checksums and size; compare native Google documents through content and relevant revision evidence rather than names alone.

**G30-10** Update affected guides to describe the verified final structure.

## Copies and verification

**G30-14** Before copying an item, check its metadata. Use the provider's native copy where both locations support it; otherwise export and import, or download and upload, only where necessary, documenting any conversion or feature loss. Never assume a native copy preserves comments, revision history, signatures, embedded links or all native features. Retain the source throughout copying and verification.

**G30-15** Verify a copy in its destination's own account context: readability, account, parent and hierarchy. For binary files compare checksums and size. For native files compare content and critical structure, and state any unpreserved history, comments or other limitations. Matching names or counts alone prove nothing.

## Rollback

**G30-12** Use the log for reversal where feasible. Recheck current conditions before rolling back, since later edits or moves may have occurred. Keep unresolved matters documented and untouched until clarified.

## Conformance checks

**G30-13** Verify IDs were preserved for moves and renames (G30-05) and every intentional copy or replacement is logged (G30-07); verify each copy under G30-15. For changed binary-file locations or names, compare available pre- and post-change checksums and sizes. For native files, check available revision or modification evidence and investigate unexpected changes. Do not assume a content change was caused by this task if another collaborator edited concurrently.

## Retired identifiers

| Identifier | Successor |
|---|---|
| G30-11 | G21-01 and G21-02 govern organogram generation. |
