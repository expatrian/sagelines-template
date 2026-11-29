# Due Diligence

- Module: G22
- Concern: The shared KYC/KYB collection in the environment: dossiers, Due Diligence Register.csv, central evidence custody and Copy Register.csv, company submission packages, freshness, review and warnings
- Applies to: organization of type company
- Set: Sagelines
- Last changed: 2026-11-24-R33
- Depends on: G00, G10, G12, G13, G16, G17, G21, G30, G32

## Scope

This module governs due-diligence records and their maintenance. Which parties the collection covers is set by G22-27. Setting up folders and a register is not completion of KYC/KYB or verification of all parties.

## Shared collection

**G22-01** Maintain the shared due-diligence collection at env/data/Due Diligence in the Sagelines folder. These are business records kept as environment data, not agent execution records. Use People and Entities as exact subfolder names, with one dossier per distinct person or legal entity. Use the verified full name, adding a non-sensitive distinguishing suffix only for genuine name collisions; folder names must not expose passport or identity numbers. A person's dossier is reused across roles and companies, not duplicated for each relationship.

**G22-27** Scope of the collection. The companies in scope are the governed organizations of type company in the environment's organization register (G10-01). The collection identifies and keeps records of their shareholders, individual or corporate, to the extent that information is available, together with the intermediaries and natural persons reached by tracing ownership under G22-14. Individual dossiers are kept for every in-scope person. Entity dossiers are kept only for external entities, meaning entities not in the environment's organization register. A governed company that holds shares in another governed company is traced in the ownership organograms (G21), but it has no dossier here: its documents live only in its own Drive. A party is in scope only as a direct or indirect shareholder; no other relationship with a governed company, such as client, counterparty, lender, employee, service provider or holder of a non-equity instrument, brings it into scope. Records of out-of-scope parties stay where the business keeps them, in the company's or client's own folders (G12, G22-07). A dossier whose party has ceased to be a shareholder is kept as a historical record, marked former in the register. Removing an existing out-of-scope dossier requires owner authorization and follows G16-14.

**G22-02** Each party dossier contains Profile (AI).txt, Evidence and History. The profile records the identity or legal name, relevant roles and company relationships, the authoritative evidence location, sources, review scope, verification limitations and outstanding questions. Evidence holds current available supporting records; History holds superseded evidence and dated prior profiles. People evidence may include identity, address and authority records; entity evidence may include formation, registry, license, ownership and control, and signatory-authority records. Collect only relevant available records, and do not imply completeness or verified KYC/KYB merely because copies are held. Beneficial owners, corporate intermediaries, directors, signatories and representatives are distinct roles.

**G22-03** Keep one Due Diligence Register.csv at the collection root. It indexes parties and evidence locations, per-purpose requirements, document freshness, review dates, affected companies, actions and linked issues. Its name, like Profile (AI).txt and README.md, is a designated administrative filename (G13-38), without an organization prefix. Edit it only under G00-29, and create no competing editable register. Its fields and maintenance are in G22-15 and G22-16.

## Central evidence custody

**G22-04** Every identified KYC and KYB document of a party in scope under G22-27, the owner included, must have a substantive file copy in that party's dossier, wherever the original is held; a source link alone does not meet this requirement. Originals and company submission packages stay where they are unless separately instructed; copying authorizes no deletion and no change of original ownership. Cross-account copies into this collection need the owner authorization recorded in Policies.md.

**G22-05** The central copy is the centrally maintained due-diligence reference; the original issued or signed document remains the evidentiary source. Never mark an unavailable or blocked copy as present. Copying, mapping and verification follow G22-21 to G22-25.

**G22-06** Unavailable source material or uncertain relevance is reported for resolution, not a reason to guess. Evidence freshness and source changes are checked during authorized tasks (G22-09). Do not create conflicting, independently edited legal originals.

## Company submission packages

**G22-07** Companies retain their own legitimate KYC/KYB submission evidence under 01 Corporate/Compliance. When a submission package needs its own folder, use KYC Submissions/YYYY-MM-DD - Recipient - Purpose with the actual submission date, adding a short reference to separate same-day packages. These dated packages preserve what was submitted and are historical evidence, not competing live masters. Client submission records stay in the client dossier's corresponding path. Never relabel an unsent package as submitted.

## Freshness, review and warnings

**G22-08** Due diligence is an ongoing duty. Distinguish explicit document expiry, a recipient's requirement for recently issued evidence, and periodic or event-triggered review of facts. Proof of address has no universal expiry: record the actual recipient or use requirement. An incorporation certificate does not expire with age, and an unexpired document may still be superseded or unsuitable for a particular use. Track missing, conflicting, unreadable and inaccessible evidence explicitly, retain historical records, and keep changing freshness status out of filenames.

**G22-09** During every authorized company task other than a run whose only work is the compliance calendar (G17), review the relevant registered issues, due dates and evidence freshness, and any material evidence found in scope, within the available records. State the coverage, inaccessible evidence and what was not inspected. Reviews happen only within authorized tasks (G00-36).

**G22-10** Warnings and resolutions:

- Use one stable issue ID for each party, evidence or requirement problem, with references to the affected companies.
- Record a minimally sensitive notice in each affected onboarded root's Notifications.txt (G32-05), linking to the detailed record and the shared issue ID. Keep detailed sensitive evidence in its dossier and the shared coordination record in the collection.
- Severity distinguishes impending expiry, actual expiry or overdue, missing information and conflicting evidence. Name the required action and responsible person only when known.
- Each run's entry lists in full every open issue within its scope, with its ID and status (G32-05, G32-06); an issue is not left out because an earlier entry raised it.
- A clean current run does not close earlier issues. Close an issue only after verifying that the new evidence is suitable, updating all affected requirement rows, and appending a resolution linked to the original issue.
- Owner-approved root addenda may impose purpose-specific requirements; they do not rewrite shared historical evidence or another company's requirements.

**G22-11** Root guides link the shared register and relevant party dossiers, identify authoritative custody locations and submission-package paths within the root or the Sagelines folder (G00-45), and state any review limitations. If a link or guide update is blocked, record that implementation gap rather than treating the system as fully populated.

## Setup and maintenance procedure

**G22-12** Before creating a party dossier, confirm that the party is in scope under G22-27, then search the collection for an existing record and aliases, and establish identity from evidence rather than name similarity. Assign a stable, non-sensitive party_id. Record the authoritative account or folder and the company relationships, including role, evidence date and any intended-versus-completed ownership distinction. Preserve personal originals; G22-04 also requires a verified central copy. Record unavailable locations as unlocated, not verified.

**G22-13** Keep the central index minimal: no identity numbers, home addresses or unnecessary private content in indexes or notifications. Record the evidence location and any unavailable source material.

**G22-14** Inspect relevant available evidence. Record issue, expiry, certification and effective dates separately; unknown dates stay empty with a reason. Distinguish possession, content review and independent source authentication. Trace available corporate ownership and control through intermediaries to natural persons, disclose every unavailable branch, and keep organograms (G21) consistent. Do not equate a directory name, directorship or application proposal with legal ownership.

**G22-15** Due Diligence Register.csv has the columns of the core schema of that name, in its order; G22-16 gives their rows and values.

**G22-16** Register rows and values:

- One Party row per party and one Evidence row per document and use requirement; record_type is Party or Evidence. Reuse party_id across rows and preserve record_id. Distinct requirements for the same document get distinct rows referencing the same evidence ID.
- party_type: Person or Entity.
- evidence_status: Held, Missing, Inaccessible, Unreadable or Superseded.
- freshness_status: Not reviewed, Current for stated purpose, Due soon, Expired, Review overdue, Unknown or Historical.
- verification_basis describes the actual method and its limitations; no status asserts general regulatory compliance.
- Unknown values stay empty with notes; do not invent responsible people or evidence links. Dates use YYYY-MM-DD and timestamps UTC ISO 8601. Quote CSV values correctly.
- Preserve IDs and existing rows; read freshly, detect concurrent changes and verify each write.

**G22-17** Calculate explicit-expiry warnings at 90 and 30 calendar days before expiry and on expiry or overdue, dating them as G00-37 states; show the exact date and use the earliest applicable recipient deadline. Recipient deadlines and approved addenda may require different milestones. If a document gives only a month and year, or its boundary is ambiguous, flag the uncertainty rather than invent a day. For age-based acceptance, calculate the deadline only from a recorded requirement and its date semantics. Certificates without a stated expiry need the applicable recipient rule or an approved review policy, not an assumed expiry. Where a review interval is needed but none has been approved, record Review interval not set and request a policy decision; do not invent one. Changed ownership, address, authority, identity or recipient requirements, or new contradictory evidence, trigger a review before the next scheduled date.

**G22-20** Preserve old evidence in the dossier's History within its existing authorized account, and preserve legitimate submitted packages unchanged. Before replacing a profile substantively, archive the prior profile in the dossier's History as Profile (AI) - YYYY-MM-DDTHHmmssZ.txt, preserving the current file ID and checking that the timestamp is unique; its name is a designated administrative filename (G13-38). Do not alter signed or issued source content or delete superseded evidence under this process.

## Central-copy implementation

**G22-21** For each verified in-scope evidence item, create or reuse a central copy under the subject dossier, preserving the original: byte-identical for binary evidence, and for native evidence equivalent in content and critical structure, with its coverage and limits recorded (G22-22, G30-15); a copy from a personal root is made under G00-46. Maintain Copy Register.csv at the collection root, edited only under G00-29, with the columns of the core schema of that name. Source account and ID plus hash or revision form the idempotency key. Before copying, check for existing mappings and identical destination content; map identical bytes to one retained central copy without deleting source duplicates, and keep new versions and history explicitly linked. Edit the register with fresh-read and concurrent-change checks and preserve its ID. Its name is a designated administrative filename (G13-38).

**G22-22** A changed provider version, modification time, name or path of a native document is a reason to assess the source, not proof that its content changed, that a central copy is stale or that anything is verified. For a known metadata-only operation, record the old and new provider version, modification metadata, name and parents, separately from content changes. Compare the source with the last content-verified snapshot by the content and critical structure its type supports, such as text, tables and material formatting for documents, or sheets, cell values, formulas and structure for spreadsheets, and state the coverage and limits; a filename, timestamp, size or provider version alone is insufficient.

**G22-23** After the comparison of G22-22:

- content equivalent: reuse the central copy, record the comparison and its metadata-only cause, and update the observed source verification reference, making no redundant copy;
- material content change: preserve the prior evidence and history, create or refresh the central copy, and record its lineage and verification under G22-21;
- comparison blocked, incomplete or inconclusive: record Unverified with the reason and the observed provider version in notes or run evidence, and keep the last content-verified source revision or hash and copy, neither replacing them nor treating the new version as verified.

Metadata-only changes never authorize a content correction or a deletion.

**G22-24** Check source metadata, copy under G30-14 and verify under G30-15, with these differences. Size is compared where available. The owner-authorized download and upload route is used only for binary evidence. Do not convert formats, do not silently convert native sources to PDF or claim metadata or history equivalence, and avoid unnecessary sensitive tool output. After copying, recheck the original's content and parent. Log copy status Verified - Source Retained only after these checks pass. A central-copy failure remains an actionable notification; never work around a rejected export.

**G22-25** Register central copy IDs in Due Diligence Register.csv and source links in Copy Register.csv. Where broader discovery or inspection is blocked, enumerate the precise reviewed scope and pending sources; do not claim that all evidence has been centralized.

## Conformance checks

**G22-26** Verify exact paths, authoritative-location links where accessible, CSV fields and stable IDs, unknowns versus verified claims, expiry calculations and warning milestones, profile and organogram consistency, preserved historical evidence, one stable issue ID per problem with every open issue listed with its ID and status in each run's entry (G22-10), and resolution history. Report unpopulated dossiers, unreviewed addenda and unavailable accounts separately. Follow the end-of-run improvement review and notification requirements in G32. Confirm that every dossier is in scope under G22-27.

## Retired identifiers

| Identifier | Successor |
|---|---|
| G22-18 | Merged into G22-09. |
| G22-19 | Merged into G22-10. |
