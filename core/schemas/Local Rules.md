# Local rule format

This format implements G00-12, G00-13, G00-23, G00-48 and G00-49. It records provenance separately from local applicability. It authorizes no operation by itself.

## Document layout

Policies.md and each Root Addendum.md carry these header fields, in addition to their normal revision and approval headers:

- Rule format: nevertheless-1
- Template repository: an HTTPS repository URL
- Template path: its relative file path
- Template commit: the exact 40-character Git commit SHA
- Template SHA-256: the SHA-256 of the UTF-8 bytes between the template-rule markers
- Adoption approval: the actual owner decision reference and date

The Template rules section encloses the imported text between `<!-- BEGIN TEMPLATE RULES -->` on its own line and `<!-- END TEMPLATE RULES -->`. The bytes begin immediately after the first marker's newline and end immediately before the second marker. Preserve those bytes, including whitespace. An empty block is `None.` followed by a newline. Source verification means retrieving the specified file at the recorded commit and comparing its block; a self-reported matching hash alone does not establish provenance.

Retirement tables and decision history go before the final NEVERTHELESS section. Retired local IDs appear in a table with Identifier and Successor columns; a reason may replace a successor. Source-qualified legacy mappings belong in migration history and run evidence, never as ambiguous global aliases. Historical records retain the original citations and wording.

## Local entries

Every entry starts with its bold identifier and title. Contiguous metadata lines follow immediately. A blank line separates metadata from policy prose. For an Addition, Targets, Reviewed targets and Reviewed revision are all `None`.

```text
**ENV-L01** Descriptive title
- Operation: Addition
- Targets: None
- Scope: *
- Rationale: Why this local requirement is needed.
- Owner approval: Owner decision and reference, YYYY-MM-DD.
- Effective: YYYY-MM-DD
- Status: Active
- Reviewed targets: None
- Reviewed revision: None

The additional requirement.
```

An environment Scope is `*` for the governed environment, including shared evidence where the policy applies, or a comma-separated list of registered root tags. A root entry's Scope is exactly its own tag. Further record-specific conditions stay in the prose and must be reviewed semantically. Scope cannot enlarge the applicability of a core module.

Replacement and Non-application use the same fields. Targets is a comma-separated list of exact lower-layer rule IDs. Reviewed targets contains `ID=sha256` pairs separated by semicolons. Each hash covers the exact target rule block from its bold identifier to before the next rule or second-level heading, with surrounding whitespace stripped and one final newline. Reviewed revision identifies the core and/or policy revision actually compared. Replacement prose states the substitute requirement and which part is replaced; unchanged portions remain effective. Non-application prose states the target's non-application and its precise conditions. A target at the same or higher layer is invalid. No local operation can target G00 or G99.

Multiple operations at the same layer may not overlap the same target and registered scope; consolidate their conditions into one approved operation. A root operation may narrow an environment operation for that root. Unknown, changed or retired targets require review. Proposals and unapproved entries belong in Improvement Reports, not in the active section. Future effective dates must be respected by the executing agent; the validator checks date validity and does not decide whether a task occurs within the policy's temporal or substantive scope.

## Canonical homes and other templates

ENV-P identifiers belong only to the imported block of Policies.md. ENV-L identifiers belong only to its NEVERTHELESS section. Root-origin policies use the root tag and -L sequence in Root Addendum.md; any root-template policies use that same tag and -P sequence. Reserve namespaces and keep retired IDs; do not close numbering gaps. Legacy migrations require the specific approval and mapping described in G00-23.

Environment.md, Roots.md, Personal.md and Root Guide.md may end with a NEVERTHELESS pointer to the canonical policy home; they do not hold duplicate policy entries. Their schema-defined fields and tables remain editable. Personal rules and retention facts remain inside the personal root. Append-only logs, generated bundles, business-document templates and code do not become policy homes.

## Refresh and validation

1. Obtain the old installed document and approved proposed template, with pinned source and file hashes. Verify the proposed source before merging.
2. Use tools/update_policies.py with the expected installed-file hash. It emits only a new candidate and preserves the local tail and history; it refuses changed or removed imported targets that still have local operations. Reconcile those operations explicitly before retrying. It does not merge core targets or configuration fields.
3. Review added and removed imported rules, substantive policy equivalence, approval and effective dates. Update the adoption record and appropriate revision log. Validate against the proposed core with tools/check.py and tools/policy_model.py, supplying each addendum and its active guides.
4. Preserve old masters under G00-20. Recheck live sources for concurrent changes. Publish the verified source changes, refresh the installed configuration, then regenerate bundles. Validate each root's addendum and active citations before marking that destination current. Confirm full content, stable IDs and parents under G02.
5. Record a per-destination deployment journal and blockers. A rollback restores the matching core, policies, guides, addenda and bundles together; it never erases append-only run evidence. Repeating an unchanged merge yields identical candidate bytes. A repeated deployment skips already verified matching files.

The validator checks structure, namespaces, metadata, explicit targets, target hashes, overlapping declared scopes and active citations. It cannot infer arbitrary prose contradictions, actual owner authorization, source authenticity, legal validity or semantic scope. Those require review and source verification. Block only affected decisions; never report unresolved destinations as current.
