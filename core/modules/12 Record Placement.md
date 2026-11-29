# Record Placement

- Module: G12
- Concern: Which organization and which folder a record belongs in: attribution, personal records, what each standard folder holds, category placement, contracts, invoices and payments, group material, copies, archiving and credentials
- Applies to: organization
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G10, G11, G18, G20, G22, G32

## Scope

This module decides where a record belongs: the organization, the standard folder and the subfolder. Folder names and depth are in G11. Moving records between organizations, accounts and the intake folders is in G20. Due-diligence evidence is in G22; brand assets are in G18.

## Entity attribution

**G12-01** File each record with the organization that issues it, owns the relevant asset, bears the obligation, or legitimately maintains the dossier. A record made for an organization without legal personality is filed in that organization's root rather than in its holder's root, though its holder (G10-01) is the issuer or party named in it. Verify context rather than relying on the current path or filename.

**G12-02** Where one governed organization owns an asset and another operates it, the ownership records belong with the owner and the operating records with the operator. Use the same asset code in both organizations. The operator's invoices remain in its Finance, not inside asset dossiers as duplicate originals.

**G12-03** A register covering all managed units, including third-party assets, is the operator's record, named with the operator's tag, for example ACME-s - Property Register. Any separate register kept by the owning organization is limited to the assets it owns and must state that narrower scope, for example ACME-c - Owned Property Register.

**G12-04** Group-level records may sit in the controller's Corporate or Planning folder and use the group name the environment defines (G10-02) in their names.

## Personal records

**G12-05** File personal records in the owner's personal Drive, using its governed personal root where one exists (G00-41). Keep legitimate organization-held copies for KYC, employment, transactions or other business obligations in their dossiers. Copies taken from a personal root follow G00-46. Confirmed misfiled personal records may enter 98 Pending Transfer under G20-10. Environment policies may identify confirmed personal matters.

## Standard folder contents

**G12-25** The standard top-level folders (G11-02) hold:

- 00 Inbox: intake (G20-01 to G20-06).
- 01 Corporate (company): formation, ownership, governance, licenses, compliance, and registered-office records.
- 01 Governance (project): the project's charter, ownership and rights, decisions and compliance records.
- 02 Finance: invoices, banking, accounting, tax, payments, and loans.
- 03 Work: clients, projects, properties, domains, and investments.
- 04 Operations: procedures, people, providers, and administration.
- 05 Brand: logos, brand guidelines, applied brand materials and their source files (G18-01).
- 06 Planning: strategy, broad research, prospects, business plans, and management or investor commentary.
- 90 Agent Records: records of agents' work on the organization (G32-01, G32-20).
- 98 Pending Transfer: the transfer-out area for records that do not belong in the organization's account; its contents are outside the set (G20-09).
- 99 Archive: retired material and closed matters (G12-21).

**G12-26** The 01 Corporate subfolders (G11-10) hold:

- Formation: original incorporation and constitutional records. Preserve combined original packages rather than splitting them solely to fit categories (G12-10).
- Ownership: registers, share or membership certificates, beneficial ownership, ownership changes, and holdings records.
- Resolutions: board, shareholder, and member resolutions.
- Compliance: licenses, permits, good-standing and incumbency certificates, economic-substance filings, annual returns and similar regulatory filings, and organization KYC submissions, including those requested by registered agents.
- Registered Office: registered-agent appointment and service agreements, registered-office arrangements, and registered-address evidence.

**G12-29** The 01 Governance subfolders (G11-21) hold:

- Charter: the records that set the project up and define its purpose, scope and participants, such as a charter, concept or founding memorandum.
- Ownership: who owns the project and its rights, including intellectual-property assignments, licences granted to its holder for the project, and contributor agreements.
- Decisions: the owner's or participants' recorded decisions on the project.
- Compliance: licences, permits, regulatory filings and KYC submissions made for the project.

**G12-27** The 02 Finance subfolders (G11-11) hold:

- Invoices/Issued: invoices issued by this organization, or by its holder for it (G12-01).
- Invoices/Received: supplier invoices addressed to this organization, or to its holder for it (G12-01).
- Banking/Bank Name: account documents, statements, and banking correspondence.
- Accounting: financial statements, bookkeeping exports, reconciliations, and accounting reports.
- Tax: tax registrations, returns, calculations, filing evidence, and tax correspondence.
- Loans/Counterparty: loan agreements, balances, schedules, and repayment evidence.
- Receipts: payment evidence without a more appropriate invoice or obligation location.

## Corporate records

**G12-07** Classify Registered Office records by document purpose, not by the sender: registered-agent KYC questionnaires, beneficial-owner checks, and KYC submission packages belong in Compliance. Agent invoices belong in Finance/Invoices/Received; standalone ownership registers belong in Ownership.

**G12-08** Client corporate documents belong in the client's dossier under 03 Work, not in the service organization's Corporate folder.

**G12-09** Annual returns and similar regulatory filings, with their submission evidence, belong in Corporate/Compliance, or for a project in Governance/Compliance (G12-29). Supporting ledgers, calculations, and ordinary financial statements belong in Finance/Accounting. Keep the submitted return in one authoritative location; use a link when another category needs access. Treat mixed packages by their primary purpose, keep them intact, and document the choice.

**G12-10** An original formation package may remain complete even if it contains initial resolutions or tax-related attachments. Separate continuing records follow the normal category rules.

## Finance records

**G12-11** Centralize the organization's invoices in Finance, including property rent invoices and client-engagement invoices. Use a matter-folder shortcut when useful rather than an unnecessary second authoritative copy.

**G12-12** Invoices addressed to the organization belong in its Invoices/Received even if they concern a client. Invoices addressed to the client remain in the client dossier. Resolve uncertain addressees and agency arrangements from the document and accounting context.

**G12-13** Payment evidence:

- Payment for one invoice: keep its receipt beside the invoice, using the same reference.
- Payment against an obligation without an invoice: keep evidence with the contract or obligation.
- Consolidated payment covering several invoices: file once in Finance/Receipts and record allocations and links in the accounting register.
- Small expenses without another supporting record: Finance/Receipts.

**G12-15** Financial statements, bookkeeping, and tax calculations belong in Finance. Management commentary, strategy, and investor presentations belong in Planning. Matter-specific operating reports belong in Work.

## Work records and contracts

**G12-16** Keep client-issued financial records in the client's dossier under 03 Work. G12-08 covers client corporate records.

**G12-17** There is no mandatory central Contracts folder. File agreements with their subject:

- Client service agreement: client dossier.
- Domain agreement: domain dossier.
- Investment agreement: venture dossier.
- Property-management agreement: relevant property dossier.
- Loan agreement: Finance/Loans.
- Provider engagement: Operations/Providers.
- Registered-agent agreement: Corporate/Registered Office.

**G12-18** Use a lightweight contract register when useful for renewals, counterpart copies, signature status, and document links. Do not create a register solely for a handful of easily located agreements.

## Operations, Planning, Agent Records and Archive

**G12-19** An organization's agent filing-system maintenance and execution records belong in its 90 Agent Records, not in Operations; records of work on the set or the environment belong in env/data/Runs (G32-20). Do not move business documents into 90 Agent Records merely because AI created them: ownership organograms remain in Corporate/Ownership, financial outputs in Finance and other deliverables with their business subject.

**G12-20** Research specific to an existing matter belongs in Work.

**G12-21** 99 Archive holds deliberately retired material and closed matters. Neither age nor paused activity justifies archiving: establish that a matter is closed or deliberately retired. Bank statements, tax filings and corporate history generally remain in their chronological series.

## Copies and shortcuts

**G12-22** Use shortcuts or register links where helpful. Separate copies may be justified by independent KYC obligations, complete transaction packages, or other legitimate recordkeeping needs. Identical bytes do not automatically make a copy unnecessary.

## Credentials

**G12-28** Review signing credentials and suspected passwords separately from ordinary records. Do not automatically relocate, revoke, or delete them. Resolve affected storage decisions before dependent moves; unrelated low-risk work need not stop.

## Conformance checks

**G12-23** Verify the correct organization and authorized scope (G12-01 to G12-05), including client-held records (G12-16) and business-held personal or KYC copies (G12-05), category placement against G12-25 to G12-27 and G12-29, and that credentials were reviewed separately and not relocated, revoked or deleted automatically (G12-28).

**G12-24** Confirm business records were not moved into agent records merely because AI created them (G12-19).

## Retired identifiers

| Identifier | Successor |
|---|---|
| G12-14 | Covered by G12-11 and G12-17. |
| G12-06 | G12-05. |
