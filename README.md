# Sagelines

Organize your Google Drive with a consistent filing structure, document names and an audit trail. Start with your personal records, a company, or both.

| Start here | What you get |
|---|---|
| [Set up Personal](starters/Personal.md) | A personal filing structure, root guide, and a retention schedule you control. |
| [Set up Company](starters/Company.md) | A company filing structure, root guide, and empty registers for compliance and due diligence. |
| [Set up both](starters/Setup.md#personal-and-company-together) | One environment and two distinct roots with their own guides and bundles. |

Open a setup link and paste its prompt into an assistant with access to your chosen Google Drive. For a copy of this project on GitHub, select **Use this template → Create a new repository**. A ZIP download also works. Preparing a draft requires only Python 3.9 or later. Use Python 3.10 or later to run the core tools.

**What is shared.** This distribution contains the Sagelines core, startup instructions and three reusable policies. [Read the defaults](starters/Policies.md): verified PDF views, expiry archiving and issued invoice conventions. The invoice convention applies across company issuers, with a separate monthly sequence for each legal company. A new environment copies the defaults once. Each subsequent run uses that owner's Drive masters and local policies. Each personal bundle additionally includes its own Personal.md.

**Updates.** Starter release 1.0.9 includes core v11.30 / 2026-11-29-R61. For a future release, compare the new core and starter defaults with the release you installed. Adopt core revisions through the normal core publication and bundle checks. Review policy changes individually, reconcile them with local edits and record accepted changes in your own ENVLOG.md. The setup tool writes only to a new local directory.

[Setup and verification](starters/Setup.md) · [Core rules and tools](core/README.md) · [License](LICENSE)
