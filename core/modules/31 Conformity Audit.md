# Conformity Audit

- Module: G31
- Concern: The mandatory final audit of every authorized task: method, cross-cutting checks, evidence and coverage, check classification, completion gate and final report
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G02, G30, G32

## Scope

This module defines how a completed task is audited and reported. The checks specific to each concern are the Conformance checks sections of the other modules; this module adds the cross-cutting checks and the method that applies to all of them.

## Method

**G31-01** Audit the entire authorized scope against the set, each applicable module's Conformance checks and the local guides. For operations under G30, read the resulting Drive state afresh and compare it with the pre-task baseline and change log. For records-only work, verify each written file by fresh readback against its intended content and mark inventory reconciliation (G31-02) Not applicable. A standalone audit run examines the current state of the roots named by the owner and corrects findings only under G31-08. G32-22 identifies the evidence and final report for each case.

## Cross-cutting checks

**G31-02** Inventory reconciliation: account for every baseline item in the affected scope by ID, whether unchanged, moved, renamed, copied or trashed with authorization. Reconcile created guides and folders separately. Count equality alone is insufficient; resolve unexplained missing items, extra copies or unlogged changes.

**G31-03** Links: verify that affected shortcuts and recorded Drive links resolve to the intended records. Review external references where observable, and distinguish tested link behavior from assumptions.

**G31-04** Registers and logs: verify that the relevant registers and change logs were updated within the authorized scope.

## Evidence and coverage

**G31-06** Check all changed items and affected folder boundaries, using metadata wherever possible and content-level or visual verification for claims that require it, such as signature completion and template cleanliness. Record the coverage and method of each check. If sampling is used for a suitable secondary check, identify the sample and its limitation; never present a sampled result as complete verification.

**G31-07** Classify each check as Passed, Failed, Unverified or Not applicable. Record supporting IDs or links and concise evidence, without copying unnecessary sensitive content into the report.

**G31-08** Correct findings that fall within the existing authorization, then recheck the affected items and related boundaries. Leave matters needing new authorization or missing evidence untouched and report them explicitly (G00-04).

## Completion gate and report

**G31-09** Do not declare a task fully complete or fully conformant until all applicable checks pass. If any check remains Failed or Unverified, report the work as completed with specified exceptions, or as partially completed. An accepted exception must cite the owner's decision and is never relabeled as a passed check.

**G31-10** The final report states the roots and scope handled; the set, identified as G00-21 requires; changes made; inventory reconciliation; audit results and coverage; preserved content and IDs; link results and bundle synchronization results (G02-09); outstanding exceptions or unresolved records; and the change-log or rollback reference. It links Notifications.txt and identifies actionable notifications and synchronization or addendum blockers.

**G31-11** State explicitly which checks could not be performed and what evidence or user action would resolve them. Do not imply document authenticity or signature completeness beyond what was actually observed.

## Conformance checks

This module's requirements are themselves the audit; there are no separate checks.

## Retired identifiers

| Identifier | Successor |
|---|---|
| G31-05 | Retired without successor. |
