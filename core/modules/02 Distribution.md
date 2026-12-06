# Distribution

- Module: G02
- Concern: How the masters reach each root: bundles, manifests, synchronization checkpoints and the distribution register
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-12-06-R62
- Depends on: G00, G01

## Scope

This module governs the generated copies of the set that onboarded roots hold and how they are kept current. Where the masters sit is in G00-02 and G00-33; editing and versioning them is in G00-15 to G00-22 and G00-35. Root addenda are in G01.

## Masters and bundles

**G02-02** Each onboarded root, meaning each governed root in the distribution register (G02-08), keeps 90 Agent Records/Guidelines/Sagelines.md, a generated bundle of the set. Keep this exact unprefixed filename and its stable file ID. The bundle is a synchronized reference copy, not an independently editable master.

**G02-04** The bundle begins with a manifest giving the core version and revision, the environment revision and, for a personal root, the Personal.md revision, the generation UTC timestamp and the generating agent, and, for each part, its ID, filename, master file ID, last-changed revision and the SHA-256 of the master file. The parts are every core module in module-ID order, then Environment.md and Policies.md and, for a personal root, Personal.md (G00-47), each reproduced complete and unchanged: no summaries and no root-specific changes. Approved root differences belong only in Root Addendum.md. The manifest format is in core/schemas/Bundle Manifest.md.

## Synchronization checkpoints

**G02-05** After a master change, use the distribution register to identify bundles whose parts or manifest would change, disregarding generation time and agent. Regenerate those bundles and populate any new or relocated destinations. Verify coverage before reporting distribution complete.

**G02-06** Before each run, the executing agent compares the bundle manifest with the current core and configuration masters, regenerates a stale bundle in place, and records the check. Compare full text by hash, not a version or revision label; never infer freshness from the version, filenames or a previous run.

**G02-07** Before building, validate environment policy provenance, namespaces and operations under G00-48 and G00-49; before marking a destination current, validate its addendum and reconcile its guides under G01-13. After generating a bundle, recheck the masters for concurrent edits and regenerate if a master changed; then verify the destination's complete content, file ID and path. A partial rollout records each destination separately and does not permit work under an unverified mixture of revisions.

**G02-08** Roots.md holds the distribution register of onboarded roots (ENV-09), with kind, account, Guidelines-folder and guide links and, for a personal root, the Personal.md link. Onboarding adds a destination; retiring one needs an explicit owner decision.

**G02-09** Record each destination's verification in run evidence. If master verification or a destination refresh fails or is blocked, report the root, master and bundle revisions and the blocker in Notifications.txt and the completion response; pause work that depends on uncertain rules and do not claim all bundles are current.

## Conformance checks

**G02-12** Verify each affected bundle against the current master text and its manifest (G02-04 to G02-07), and verify distribution-register coverage (G02-08).

## Retired identifiers

| Identifier | Successor |
|---|---|
| G02-01 | Merged into G00-02. |
| G02-03 | Merged into G02-02. |
| G02-10 | Merged into G02-09. |
| G02-11 | Merged into G00-36. |
