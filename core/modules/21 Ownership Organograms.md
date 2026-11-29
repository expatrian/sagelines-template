# Ownership Organograms

- Module: G21
- Concern: The AI-generated ownership organogram each company keeps: trigger, location, content, ASCII diagram, tracing, sources, snapshots and checks
- Applies to: organization of type company
- Set: Sagelines
- Last changed: 2026-11-23-R23
- Depends on: G00, G12, G13, G22, G32

## Scope

This module governs the ownership organogram, a derived internal summary that is not a statutory register. Ownership records themselves are placed under G12; due-diligence evidence is in G22.

## Requirement and trigger

**G21-01** A company's AI-generated ownership organogram is generated when the company is first brought under the set through an authorized reorganization or ownership-record review, and retained. Until then the company has an outstanding requirement, not a generated file; record it as outstanding.

**G21-02** For an implemented company, refresh the organogram whenever an authorized task discovers a verified ownership change or relevant new evidence. This is task-triggered maintenance (G00-36).

**G21-03** Maintain the file at 01 Corporate/Ownership/<TAG> - Ownership Organogram (AI).txt; create 01 Corporate/Ownership if needed.

**G21-04** The organogram's filename is fixed by G21-03 and needs no designation under G13-02. Record its path, current file ID, link and source-review date in the root guide. (AI) is a permitted provenance annotation (G13-19).

**G21-05** With incomplete evidence, create a clearly marked partial summary that discloses its gaps; when unavailable source material prevents even an appropriate partial file, report the requirement as blocked. Never represent an inaccessible or unimplemented file as present or verified, or a partially evidenced file as fully verified.

## Content

**G21-06** The organogram shows the subject company, every direct shareholder or member, each intermediate owning entity, and every ownership branch up to the ultimate natural-person owners, with sourced facts and explicit gaps. It identifies beneficial ownership or control established by the records separately from registered legal ownership, and does not stop at the immediate parent. For trusts, nominees, foundations, listed companies and other structures that do not reduce to a simple shareholder chain, describe the documented arrangement and roles and state where the trace ends or remains unresolved; never invent a natural-person owner.

**G21-07** The file begins with AI GENERATED — SOURCE-BASED OWNERSHIP SUMMARY, followed by the subject company's full name, tag, jurisdiction, ownership-as-of date, generation or last-review timestamp, generating agent and completeness status, and a statement that it is a derived summary, not a statutory register, certified statement or independent legal determination.

**G21-08** Structure the file as a readable indented text organogram covering all branches, followed by concise ownership and control notes and a source register. For every ownership link record:

- the owner and the owned entity;
- shares or units, and class, where available;
- the issued or outstanding denominator, where known;
- the direct economic percentage, and the voting percentage or rights if different;
- the effective date;
- supporting source IDs or Drive links.

Distinguish documented from calculated percentages; write Unknown where figures are unavailable rather than assume equal ownership. Exclude passport numbers, national identity numbers, home addresses and unrelated sensitive data.

**G21-09** Include an ASCII ownership diagram in the same .txt file: ordinary characters such as +, -, |, > and v, spaces rather than tabs, and a layout readable in a monospaced font. Place owners above owned entities or show arrow direction explicitly, and label each edge with its percentage or Unknown and its source reference. The diagram covers the same branches and distinctions as G21-06 and stays consistent with the sourced narrative; qualifications stay in the notes. Do not substitute an image or a Mermaid diagram.

**G21-10** For each ultimate natural person, show the documented chain, and the effective indirect economic percentage only where the chain supports a reliable calculation. For proportional ownership, multiply the percentages along each path and sum distinct paths without double-counting, stating assumptions; this method is not used for circular ownership, differing economic rights, nominee arrangements or control rights that need separate analysis. Keep voting and control conclusions separate from economic ownership, and never infer beneficial ownership from a role as director, signatory, account administrator or folder owner. List every traced ultimate owner without silently applying a statutory reporting threshold, and keep any source-reported beneficial-owner designation with its source and context.

**G21-11** Cite supporting documents by title, file ID or link, document date and ownership effective date where known. Prefer current ownership registers and legally operative transfer or issuance records, reconciled with certificates and beneficial-ownership declarations; incorporation records alone may be stale. Inspect upstream entities' available records within the authorized scope. Show conflicting evidence, inaccessible upstream records, unknown percentages and incomplete branches explicitly, and date partial chains accurately. Apply any owner-designated source precedence recorded in the root addendum, keeping conflicting source records and identifying the owner's instruction separately from documentary verification. Owner confirmations are dated and identified as owner statements, and resolved discrepancies are recorded without implying that the underlying issued document has been corrected.

## Preservation and snapshots

**G21-12** Preserve the current file's filename and Drive ID when updating. Before each substantive ownership or evidence change, save the previous text under 01 Corporate/Ownership/History as <TAG> - Ownership Organogram (AI) - YYYY-MM-DDTHHmmssZ.txt, for example ACME-s - Ownership Organogram (AI) - 2026-11-17T143025Z.txt. The UTC timestamp marks when the previous text was archived, not an ownership effective date; the original as-of and generation metadata stay inside it. Ensure the timestamp is unique before creating the snapshot. Its name is a designated administrative filename (G13-38). Naming-only changes do not need an ownership-evidence snapshot.

**G21-13** Record each snapshot in the run's log (G32-22) with the snapshot columns of core/schemas/Change Log.md. Avoid duplicate snapshots of unchanged content. Do not overwrite a verified branch with weaker evidence without describing the conflict. Retain the underlying legal records.

## Conformance checks

**G21-14** For every company within a reorganization or ownership-review scope, verify the file exists at the standard path and is linked from the root guide, and audit both its presence and its factual completeness against G21-06 to G21-11. Reconcile direct-holding totals where the source denominators permit and inspect all calculated paths; flag unexplained shortfalls, overlaps or totals above 100%. Verify the current file ID and prior snapshots were preserved (G21-12).

**G21-15** A clearly disclosed partial file can meet the documentation requirement (G21-05), but its unresolved branches remain Unverified in the audit; never present the ownership chain, or any uncertain ownership, as verified.

**G21-16** Verify the ASCII diagram is present, legible in monospace, and matches every entity, branch, percentage, uncertainty and source in the narrative. Verify that owner confirmations and resolved discrepancies are recorded as G21-11 requires.
