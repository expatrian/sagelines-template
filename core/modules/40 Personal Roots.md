# Personal Roots

- Module: G40
- Concern: The folders of a personal root, where personal records belong, credentials and sensitive records
- Applies to: personal
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G13, G20, G41

## Scope

This module governs the structure of a personal root and where the owner's own records belong in it. What a personal root is, how it is kept apart from organization roots and where its configuration lives are in G00-41 and G00-44 to G00-47. Filenames, including the owner's filing name from Personal.md, are in G13, intake and the transfer-out area in G20, and retention in G41.

## Standard folders

**G40-01** The standard top-level folders of a personal root are 00 Inbox, 01 Identity, 02 Finance, 03 Legal, 04 Property, 05 Health, 06 Travel, 07 Family, 08 Projects, 09 Media, 90 Agent Records, 98 Pending Transfer and 99 Archive. 00 Inbox and 90 Agent Records are mandatory and retained even when empty; the others may be omitted until needed. Never rename or renumber them. The root holds folders only; unsorted root files go to 00 Inbox/Manual (G20-04).

**G40-02** Each standard folder holds the records below and uses these subfolders as needed. Create a subfolder when its category has records, preserve useful existing structures, and use year folders only where volume warrants them.

| Folder | Holds | Subfolders |
|---|---|---|
| 01 Identity | Passports, identity cards, residence permits, visas, civil-status records and personal certificates | Passports and IDs; Residency and Visas; Civil Records; Certificates |
| 02 Finance | Personal banking, investments, personal tax, insurance and receipts | Banking/Bank Name; Investments; Tax/Jurisdiction; Insurance; Receipts |
| 03 Legal | The owner's personal contracts, estate documents and disputes | Contracts; Estate; Disputes |
| 04 Property | Records of property and vehicles the owner holds personally | One folder per property or vehicle |
| 05 Health | Medical records, vaccinations and health correspondence | Records; Vaccinations |
| 06 Travel | Bookings, itineraries and travel records | One folder per year, or per trip where useful |
| 07 Family | Genealogy and records of family members the owner keeps | Genealogy; People/Person Name |
| 08 Projects | Personal undertakings that are not governed organizations, such as writing or research | One folder per project |
| 09 Media | Personal photographs and videos | Photos; Videos; by year where useful |
| 99 Archive | Records of closed matters kept for reference | The source folder's structure |

## Placement

**G40-03** File each personal record in the folder of its subject. A record that fits several folders goes where the owner would look first, with a shortcut elsewhere when useful; identity and residency documents stay in 01 Identity even when produced for travel or for an organization.

**G40-04** A record of a governed organization found in a personal root is reported to the owner and leaves the root only under G00-46 or into 98 Pending Transfer (G20-10). Records of an undertaking that the organization register does not list stay in 08 Projects when the owner holds it personally, and belong in 03 Work of the governed organization that holds it otherwise (G00-42). A record that fits no standard folder is routed under G20-07.

**G40-05** Review signing credentials, recovery codes and suspected passwords separately from ordinary records and report them to the owner by filename or file ID. Do not automatically relocate, revoke or delete them, and never record their contents in any record.

## Sensitive records

**G40-06** 01 Identity, 05 Health and 07 Family and their corresponding branches under 99 Archive are sensitive folders. An agent opens, reads or summarizes a record in them only when the task's scope expressly includes that folder or record; listing names and metadata for an inventory or an audit is allowed. Run evidence, notifications and improvement reports refer to a sensitive record by filename or file ID and never quote its contents.

## Conformance checks

**G40-07** Verify the standard folder names and numbering and the subfolders used (G40-01, G40-02), placement (G40-03, G40-04), that credentials were reported and not relocated (G40-05), that access for reading, metadata inventories and reporting in active and archived sensitive folders followed G40-06, and that no record in the root names an organization root beyond what G00-45 allows.
