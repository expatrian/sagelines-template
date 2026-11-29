# Intake and Transfers

- Module: G20
- Concern: 00 Inbox intake, routing of unsorted and uncertain records, same-account organization corrections, the 98 Pending Transfer transfer-out area and owner-requested outward transfers
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G11, G12, G30, G32, G40

## Scope

This module governs how records enter a root and how they move between roots and accounts. Where a record belongs is in G12. Limits on authority are in G00-04, G20-09 and G20-10.

## Intake

**G20-01** 00 Inbox contains exactly named Automatic and Manual subfolders, retained even when empty.

**G20-02** Automatic is for agent sorting during an authorized intake run: read the contents, identify the root the record belongs to, purpose, date and status, check existing records, then file by ID and verify.

**G20-03** Manual is for records the owner prefers to sort and for items needing the owner's decision. Agents may place blocked or ambiguous items there, with an explanation in the change log and completion report, but must not reclassify, rename, move out or delete Manual items without a specific owner instruction. An item the owner deliberately moves from Manual to Automatic may be processed in the next authorized run.

**G20-04** Loose files directly under 00 Inbox, and unsorted root files, go to Manual by default; never infer automation consent from their presence. Preserve content and IDs.

**G20-05** The folder names 00 Inbox, Automatic and Manual authorize no deletion, ownership change or external transfer (G00-04) and imply no background watcher (G00-36).

**G20-06** Log each intake item in the task change log with the intake columns of core/schemas/Change Log.md.

## Routing of uncertain records

**G20-07** Route records as follows, preserving IDs throughout:

- unsorted at a root or loose in 00 Inbox: 00 Inbox/Manual (G20-04), even where the correct account is uncertain;
- ambiguous intake: it may also go to 00 Inbox/Manual for an owner decision (G20-03);
- filed in a functional folder with the correct account uncertain: it stays where it is filed;
- confirmed out-of-account by the owner or the authorized task: it may be moved to 98 Pending Transfer under G20-10, not to Manual;
- an organization-held KYC or other legitimate business copy in its organization dossier: it stays there.

## Same-account organization corrections

**G20-08** Move a verified misfiled record directly between organization roots in the same Google Drive account when both roots are in the authorized reorganization scope and the correct organization is verified. Preserve its file ID and log the correction as an ordinary move. Examples include a subsidiary's invoices filed under its controller in the same account. Do not route these through 98 Pending Transfer. If the destination root is outside scope, leave the record in place and report the blocker.

## 98 Pending Transfer

**G20-09** 98 Pending Transfer is the root's transfer-out area (G20-10). Use this exact name; it may be omitted until first needed, or kept empty (G11-01, G40-01). Same-account organization corrections never pass through it (G20-08). Record the initial authorized move once in the run change log under G30-07. Once the item is there, keep no inventory, reminder, follow-up or finding about it; no guide or policy names an item as belonging there, and agents neither list, audit nor act on them unless the owner asks about a specific item.

**G20-10** An authorized reorganization of a root may move confirmed records that do not belong in its account, such as personal records in an organization root or an organization's records in a personal root, into 98 Pending Transfer as they are, keeping their names and IDs. The move authorizes nothing further (G00-04).

## Owner-requested outward transfers

**G20-17** Transfer an item out of 98 Pending Transfer only when the owner asks, for the items, destination account and folder the owner names.

**G20-18** Read source and destination file capabilities before choosing the transfer mechanism; account ownership, organizational boundaries and file type may constrain it. Do not promise an ID-preserving move; outward transfers may require copies and new IDs.

**G20-19** If a supported ID-preserving transfer is unavailable, default to copying to the requested account and folder, preserving the intended format, name and hierarchy. Follow G30-14 and G30-15 for copying, source retention and destination verification.

**G20-22** Report the result of the requested transfer to the owner in the task's reply, naming the mechanism used and whether the item kept its ID, and keep the run's evidence under G32-20. After a copy, old links keep pointing to the old item, not the new copy.

**G20-23** Remove a source only with the owner's explicit approval, after verifying the copy and resolving any meaningful loss. Prefer recoverable Trash. Never remove a source merely to simulate a move or reconcile counts.

## Conformance checks

**G20-26** Confirm same-account organization corrections went directly to the proper root rather than through 98 Pending Transfer. Do not inspect, list or report the contents of 98 Pending Transfer (G20-09).

**G20-27** Verify 00 Inbox exists with Automatic and Manual (G20-01), processed intake items are reconciled (G20-02, G20-06), unresolved items and blockers are reported, and Manual items have not been processed without an owner decision (G20-03, G20-04).

## Retired identifiers

| Identifier | Successor |
|---|---|
| G20-11 | Merged into G20-09. |
| G20-12 | Merged into G20-10. |
| G20-13 | The transfer-out area keeps no register (G20-09). |
| G20-14 | The transfer-out area keeps no register (G20-09). |
| G20-15 | The transfer-out area keeps no register (G20-09). |
| G20-16 | The transfer-out area keeps no register (G20-09). |
| G20-20 | Merged into G20-19. |
| G20-21 | Merged into G20-19. |
| G20-24 | Merged into G20-23. |
| G20-25 | G20-23. |
