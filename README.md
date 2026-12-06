# Sagelines

Organize your Google Drive with a consistent filing structure, document names and an audit trail. Start with your personal records, a company, or both.

| Start here | What you get |
|---|---|
| [Set up Personal](starters/Personal.md) | A personal filing structure, root guide, and a retention schedule you control. |
| [Set up Company](starters/Company.md) | A company filing structure, root guide, and empty registers for compliance and due diligence. |
| [Set up both](starters/Setup.md#personal-and-company-together) | One environment and two distinct roots with their own guides and bundles. |

Open a setup link and paste its prompt into an assistant with access to your chosen Google Drive. For a copy of this project on GitHub, select **Use this template → Create a new repository**. A ZIP download also works. Preparing a draft requires only Python 3.9 or later. Use Python 3.10 or later to run the core tools.

**What is shared.** This distribution contains the Sagelines core, startup instructions and three reusable policies. [Read the defaults](starters/Policies.md): verified PDF views, expiry archiving and issued invoice conventions. The invoice convention applies across company issuers, with a separate monthly sequence for each legal company. A new environment imports the defaults with their unchanged ENV-P identifiers and pinned provenance; local rules use ENV-L identifiers in NEVERTHELESS. Each subsequent run uses that owner's Drive masters and local policies. Each personal bundle additionally includes its own Personal.md.

**Updates.** Starter release 2.1.0 includes core v12.2 / 2026-12-06-R64. For a future release, compare the new core and starter defaults with the release you installed. Adopt core revisions through the normal core publication and bundle checks. Refresh imported policy blocks using core/tools/update_policies.py, preserve NEVERTHELESS, reconcile changed targets and record accepted changes in your own ENVLOG.md. Follow core/schemas/Local Rules.md; legacy installations require an explicitly approved source-qualified ID migration. The setup tool writes only to a new local directory.

[Setup and verification](starters/Setup.md) · [Core rules and tools](core/README.md) · [License](LICENSE)
