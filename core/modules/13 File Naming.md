# File Naming

- Module: G13
- Concern: Filename identity, designated administrative filenames, the general pattern, dates by document type, invoices, multi-party documents, practical naming rules, annotations and signature-status evidence
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-11-26-R49
- Depends on: G00, G01, G02, G10, G14, G16, G17, G18, G21, G22, G32

## Scope

This module governs filenames. Canonical filing names are registered in G10-01 for organization roots and in Personal.md for a personal root (G00-47); template naming is in G14-02. Brand asset filenames follow G18-04 to G18-09 in place of G13-05. Designated administrative filenames are listed in G13-38.

## Identity

**G13-01** Default to the root's exact filing name, in the organization register (G10-01) or, for a personal root, in Personal.md (G00-47), or the relevant external party's name, for formal records and outward-facing documents, whether or not they have already been shared.

**G13-02** Tags are allowed only for internal trackers and guides explicitly designated in the nearest applicable guide (G01-02); without such a designation, use the full filing name. The owner, or an agent acting within an authorized filing task, records the classification. Sharing with internal staff or advisers does not by itself change it.

**G13-03** When an internal tracker is later sent as a counterparty-facing deliverable, give the exported copy the full filing name. If the live original itself becomes the external deliverable, rename it once in place and update the guide and register within the authorized scope; do not create a second live master solely to satisfy naming.

**G13-04** Use the root tag (G00-41) for root-specific internal trackers. Use a group label (G10-02) only for genuinely consolidated group material.

## Designated administrative filenames

**G13-38** These designated administrative filenames take the fixed names or patterns their rules define, including any tag, timestamp or omitted filing-name prefix, in place of G13-02, G13-05 and G13-06:

| Name or pattern | Defined in |
|---|---|
| Root Guide.md and README.md | G01-01 |
| Root Addendum.md | G01-06 |
| Personal.md, personal configuration master | G00-47 |
| Sagelines.md, the root bundle | G02-02 |
| Master snapshots: <filename without extension> - <revision>.<original extension> | G00-20 |
| <TAG> - Obligations Register (AI).csv | G17-01, G17-02 |
| Company Facts.csv and Compliance Calendar.md | G17-09, G17-17 |
| <TAG> - Ownership Organogram (AI).txt and its snapshots | G21-03, G21-12 |
| Due Diligence Register.csv, Profile (AI).txt and its snapshots, and Copy Register.csv | G22-03, G22-20, G22-21 |
| Notifications.txt and Improvement Reports.txt | G32-05, G32-11 |
| Run-folder evidence files | G32-21 |

## Pattern and dates

**G13-05** General pattern: Party - Document - Subject or Reference (Annotation) - Date or Period.ext. Multi-party documents follow G13-31.

**G13-06** Date or Period means YYYY-MM-DD for a calendar date, YYYY-MM for a monthly reporting period, or YYYY for an annual reporting period. Omit the whole suffix for undated records. If both a reporting period and an issue date are needed, put the period in the subject and end with the issue date.

**G13-07** Omit fields that do not help identify the document. A root's own record normally uses its filing name (G13-01); a supplier invoice uses the supplier; a client certificate or identity record uses its subject. Do not imply that a service organization issued its client's certificate.

**G13-08** Choose the filename date by document type, using only dates stated in or on the document:

| Document | Filename date | When the document shows several dates |
|---|---|---|
| Certificate, license, permit, registry extract, letter or notice | Issue date | Latest issue or reissue date (G13-30) |
| Passport or other identity document | Issue date of the identity document | Ignore expiry, scan, translation, certification and notarization dates; if the issue date cannot be verified, leave the date suffix absent and record the uncertainty |
| Certified copy, translation, apostille or legalization | Date of the underlying document, under its own row | Track the certification, translation or authentication date in a register or note |
| Contract, agreement, deed or amendment | Agreement date stated on the document | A stated agreement date, including an "as of" date, governs even when signatures bear other dates; record the signature dates in a register or note. If none is stated, the date of the last required signature; if neither can be verified, leave undated and record the question |
| Resolution or minutes | Adoption date | Meeting date when no separate adoption date is stated |
| Invoice | None, except as G13-10 allows | |
| Receipt or payment evidence | Payment date | Transaction date where transaction and settlement dates differ |
| Bank or account statement | Statement period, or the stated period-end date where the established series uses it | |
| Financial statement or report | Reporting period | Add the issue date at the end only to distinguish issued versions (G13-06) |
| Tax return or regulatory filing | Period covered, in the subject | End with the submission date of the version filed |
| Correspondence | Date sent | Date of the latest message or of the covering letter |
| Draft or working version | Date of that version | Most recent revision date shown |
| Template or generator | None | |

**G13-09** When a document shows several dates and G13-08 does not decide between them, use the most prominent date on the document; if none is clearly most prominent, use the most recent. Record other relevant dates, such as signing, expiry, filing or effective dates, in the relevant register or note, not in the filename.

**G13-30** A filename date is never an expiry, validity-end or due date, nor any date later than the day the file is named. When a document shows no acceptable date, such as an establishment card that states only its expiry, leave the date suffix absent and record the stated date in the relevant register or note. Retention periods, trigger dates and disposal dates (G16) are never written into filenames.

**G13-10** Invoice pattern: Issuer - Invoice - Number - Counterparty.pdf. Add the issue date at the end only when the issuer's number does not uniquely identify the invoice. The number is an exact identifier, not proof of the issue date. Do not assume all external issuers use the same numbering scheme.

## Multi-party documents

**G13-31** A document entered into by two or more parties, such as a contract, agreement, deed, memorandum of understanding, amendment or annex, is named neutrally, from the document rather than from the filing party: Document Title - Subject or Reference - Party 1 - Party 2 (Annotation) - Date.ext.

- Title: as the document gives it, in its own language (G13-12).
- Subject or reference, such as a domain, property code or contract number: included when it identifies the document better than the parties alone; omitted when the title already contains it.
- Parties: in the order of the document's parties clause, each under its exact filing name (G10-01) or the legal name the document states; with more than three, the first followed by et al.
- Coverage: every root's contracts, client contracts included, and drafts, working versions and native documents shared with the parties. The filed copy and any circulated copy carry the same name; no copy is kept with the filing party's name first.

A document issued by one party, such as an invoice, offer letter, notice, engagement letter or resolution, keeps the issuer first under G13-05, and an organization's constitutional documents, such as an operating agreement, articles, bylaws, contrato social, deed of incorporation or a project's charter, are named for the organization under G13-05. Existing multi-party documents named otherwise are materially misnamed for this purpose and are corrected once verified (G13-14).

## Examples

- Acme Holdings Inc - Register of Members - 2026-02-09.pdf
- Acme Operations LLC - Profit and Loss - UNIT12 - 2025.pdf
- Acme Holdings Inc - Invoice - 20251201 - Example Client SA.pdf
- ACME-s - Property Register
- Services Agreement - Acme Holdings Inc - Example Client SA (Fully Signed) - 2026-03-01.pdf
- Domain Purchase Agreement - example.com - Acme Holdings Inc - Example Client SA - 2026-03-01.pdf
- Acme Holdings Inc - Invoice (Template).ods

## Practical naming rules

**G13-11** Use ordinary spaces and the separator ' - '. Correct leading or trailing spaces, invisible spacing characters, and filesystem-incompatible characters such as '/'. Avoid unnecessary punctuation that creates portability problems.

**G13-12** Preserve accurate historical names, including former organization names on historically accurate documents, and useful original-language titles; record former names and aliases in the local guide of the matter. Do not translate titles solely for uniformity.

**G13-13** Native Google Docs and Sheets normally keep stable names and rely on version history. Use version numbers only for separately retained drafts or comparisons, preserving meaningful established numbering. Do not add artificial Office extensions to native files.

**G13-14** Correct materially wrong or unusable names once verified; leave readable historical names as they are (G00-06).

**G13-15** Preserve established contract-number schemes exactly and explain them in the root guide; in contract filenames the number is the reference field of G13-31. Do not reinterpret reference numbers as dates.

**G13-17** Do not routinely encode payment, approval, filing or effectiveness events in filenames, and do not track changing payment status in them. Keep that evidence and its dates in the relevant record or register.

## Annotations

**G13-18** Annotations describe verified characteristics of the particular file. Place them before the closing date, or at the end when there is no date. No annotation means status unspecified.

**G13-19** Supported annotations, used only where helpful:

- (Template): reusable master.
- (AI): provenance annotation for agent-generated derived summaries such as the ownership organogram; not evidence of factual verification.
- (Draft): under preparation or negotiation.
- (Unsigned): optional, execution-ready copy awaiting signatures.
- (Partially Signed): some but not all required signatures verified.
- (Fully Signed): all required signatures verified.
- (Notarized): relevant notarization present.
- (Certified Copy): certification of the copy present.
- (Apostilled): apostille present.
- (Legalized): relevant legalization present.
- (Translation - EN): translation into the named language.
- (Certified Translation - PT): translation with certification.
- (Language - ES): original-language variant, where useful.
- (Signed by Party Name): counterpart signed by the named party only (G13-25).
- (Redline vs v2.0): comparison against an identified baseline.
- (Redacted): information deliberately removed or obscured.
- (Cancelled): cancellation verified and the retained record needs distinction.
- (Editable), (Overlay), (No Crop Marks): print-production variants of a brand asset (G18-04).

**G13-20** Passport country belongs in the document descriptor, not an annotation: Person Name - Passport ES (Certified Copy) - YYYY-MM-DD.pdf, where ES is the passport's issuing country. Use the verified issuing-country code; do not infer all of a holder's nationalities from the passport.

**G13-21** Use EN, PT, ES, AR and other appropriate language codes in (Language - ES), (Translation - EN) and similar annotations. Do not introduce ambiguous bare labels such as (ES); country codes belong in document descriptors such as Passport ES. Preserve legacy country or nationality labels until their meaning is verified.

**G13-22** When several annotations are needed, order them: preparation or signature status, provenance (AI), authentication, translation or copy characteristic, then redaction. Prefer one or two in ordinary use, without hiding an important distinction merely to meet a limit.

## Signature-status verification

**G13-23** A single-signatory document can be Fully Signed. Completeness is established only by verifying all required signatories and relevant witnesses against the document and the available signing evidence; existing filenames, typed names, empty signature blocks and legacy labels such as (signed), (executed) or (digitally signed) do not prove it and are never upgraded automatically. Where completeness cannot be established, leave it unspecified and record the question. Visible completion does not itself establish legal validity or effectiveness.

**G13-25** A counterpart signed by only one party is not Fully Signed solely because another party signed a separate copy. Use (Signed by Party Name) when needed to distinguish counterparts, or record who signed in a register.

**G13-26** Keep signing audit trails and supporting certificates with the relevant agreement.

## Conformance checks

**G13-29** Verify the filing names of G10-01 and Personal.md (G13-01), tag or full-name classification (G13-01 to G13-04), document type, references, date rules including G13-30, neutral naming of multi-party documents (G13-31), designated administrative filenames (G13-38), language codes and annotation position. Confirm that newly assigned status labels are supported by evidence (G13-23). Preserve readable legacy names under G13-14. Report a verified departure that G13-31 expressly classifies as material.

## Retired identifiers

| Identifier | Successor |
|---|---|
| G13-16 | Merged into G13-12. |
| G13-24 | Merged into G13-23. |
| G13-27 | Merged into G13-23. |
| G13-28 | Merged into G13-23. |
| G13-32 | Moved to G18-04. |
| G13-33 | Moved to G18-05. |
| G13-34 | Moved to G18-06. |
| G13-35 | Moved to G18-07. |
| G13-36 | Moved to G18-08. |
| G13-37 | Moved to G18-09. |
