# Sagelines

Sagelines (in full, the Drive Organization Guidelines) is a rule set for keeping the Google Drive records of a group of organizations, and of their owner's personal root, organized, consistently named and auditable by AI agents and people alike. It works like an operating system for a filing structure: a fixed core of rules, and an environment that describes one owner's organizations, accounts and policies (G00-33).

Current core: Sagelines v12.4, revision 2026-12-07-R66.

## Layout

```
Sagelines/                       top-level folder, outside every governed root
  core/                          environment-neutral; this directory
    README.md                    this index
    CHANGELOG.md                 revision log of the core (G99)
    modules/                     the rules, 00 to 41 (G00-25); 40 and 41 apply to personal roots
    schemas/                     CSV headers, fact keys, defined terms, the brand vocabulary, the change log format and the bundle manifest format
    templates/                   starting files for guides, addenda, profiles, organograms, the environment and a personal root's Personal.md, and the notification entry layout (G32-05)
    prompts/                     task instructions the owner gives an agent to start a run: Self-Integrity Audit.md, a read-only audit of the set itself
    tools/                       validators, the G17 reference evaluator and bundle builder
    tests/                       G17 scenarios for the evaluator
  env/                           one owner's environment; never published
    config/                      Environment.md, Policies.md, Roots.md (the root register, carried by no bundle), ENVLOG.md
    data/                        the records the modules designate (G00-33): the Due Diligence collection (G22-01), History (G00-20), Runs of work on the set or the environment (G32-20), Company Facts.csv (G17-09) and Compliance Calendar.md (G17-17)
```

## Supporting files

The core's supporting files (G00-25) are exactly these; tools/check.py reports any file in core/ that neither this list nor the module register names, and any listed file that is missing. It skips only the .git and __pycache__ folders a local copy may hold; run it with python3 -B to write no bytecode.

- README.md
- prompts/Self-Integrity Audit.md
- schemas/Brand Vocabulary.csv
- schemas/Bundle Manifest.md
- schemas/Local Rules.md
- schemas/Change Log.md
- schemas/Company Fact Keys.csv
- schemas/Company Facts.csv
- schemas/Copy Register.csv
- schemas/Defined Terms.csv
- schemas/Due Diligence Register.csv
- schemas/Obligations Register.csv
- templates/ENVLOG.md
- templates/Environment.md
- templates/Notification Entry.txt
- templates/Ownership Organogram (AI).txt
- templates/Personal.md
- templates/Policies.md
- templates/Profile (AI).txt
- templates/Root Addendum.md
- templates/Root Guide.md
- templates/Roots.md
- tests/G17 Scenarios.json
- tests/test_validators.py
- tests/test_policies.py
- tools/build_bundle.py
- tools/calendar_eval.py
- tools/policy_model.py
- tools/update_policies.py
- tools/check.py
- tools/check_brand.py

## Reading order

Read 00 Constitution.md first. Its reading matrix (G00-26) lists what a task needs, always including the environment's Environment.md and Policies.md. Edit masters and the plain-text registers only as plain text (G00-29).

## Setting up an environment

1. Copy the files in templates/ named Environment.md, Policies.md, Roots.md and ENVLOG.md into env/config and fill them in: owner, host account, organization register (G10-01), group labels, excluded organizations, accounts, brand names and locations in Environment.md, and every governed root in the Roots.md root register (ENV-09).
2. Record imported policies with their unchanged identifiers and pinned provenance. Put environment-origin Additions, Replacements and Non-applications in the final NEVERTHELESS section of Policies.md (G00-12, G00-13, G00-48). Never overwrite an existing policy document with a starter.
3. Create env/data with Due Diligence (G22-01), History (G00-20) and Runs (G32-20).
4. For each onboarded root, create 90 Agent Records with Root Guide.md, README.md, Notifications.txt and Improvement Reports.txt, and 90 Agent Records/Guidelines with Root Addendum.md and the bundle Sagelines.md built by tools/build_bundle.py (G02).
5. For a personal root, also create 90 Agent Records/Guidelines/Personal.md from the template in that root, never in env/config, and record its link in ENV-09 (G00-41, G00-47).

## Tools

- tools/check.py validates the core and, optionally, an environment: release-marker agreement and adjacent environment sequence transitions (G00-18, G00-35), presence of all four files in a supplied env/config, headers including the literal none for G00 dependencies, the module register (G00-25), identifier sequences and Retired identifiers tables (G00-23), retired and unresolved citations, conformance checks that cite rules, the word exception in active text, CSV schema and ENV-03 organization row widths, required organization identity and role fields, unique ENV-09 destination identities across tags (G02-08), separate registered account identifiers for personal and organization roots (G00-44), the obligations catalogue including its required columns and values, unique full obligation IDs, nonnegative whole-day lead times (a number alone or followed by day or days), mapped evidence types and environment-defined legal forms and dates on Verified entries, event triggers, conditions and variants (G17-03 to G17-06), defined terms, horizontal rules and front matter, and runs the G17 scenarios; files in prompts/ are checked for citations, the word exception, horizontal rules and front matter; and every file in core/ is checked against the module register and the Supporting files list. ENV-13 accepts a catalogue-wide date in “Verified YYYY-MM-DD by …”, a dated override written “OB-XX-01 verified YYYY-MM-DD” in the same introduction, or a Verification date column. A nonblank row date takes precedence. Usage: python3 check.py <core dir> [<env config dir>]
- tools/calendar_eval.py applies G17 to the scenarios in tests/G17 Scenarios.json and reports any result that differs from the expected one or that the text does not decide. For a fixed or digit-selected day in a month after period end, use day_in_month_after_end with months and either day or the digit_key and calendar fields. Event register rows need their full date, type and sequence label (G17-02). Unknown record types, non-text periods and period labels that do not fit the entry appear in register_issues with the row and expected form. Valid rows still count, including valid periods outside the current window when they become relevant. The coverage window uses effective due dates, including extensions. Reference-period lookup uses the unextended due date (G17-03). Verified entries need a usable verification date. Event entries require triggers. Supplying the optional event_types list also checks the triggers against the catalogue vocabulary. Ranked records need a usable evidence_url and an observation date on or before the calculation date. The same date boundary applies to events, handled instructions and recorded assignments. An assignment needs a named party and an effective period of the entry’s type. An extension can set a future due date. Individual extensions and handled rows also need the grant or instruction in detail. Incomplete evidence and individual extensions appear in register_issues and leave the remaining records to decide the item. General extension dates come from the sourced catalogue. Supply the facts of one company, with either the standing start or the period populated. Corrections compare recorded instants. Conflicting latest values at one instant are unresolved across equivalent periods. The caller verifies each document against the specific obligation milestone. Usage: python3 calendar_eval.py [<scenarios file>]
- tools/check_brand.py checks 05 Brand folders and filenames against G18-01, G18-02 and G18-04 to G18-09, including vocabulary and guide terms (G18-05), qualifier and colour order where the roles are known, rendition by file type (G18-06), and ambiguous bare language annotations (G18-07, G13-21). In the brand list, optional extra_qualifiers and extra_colours identify the roles of terms added by the guide. In the file listing, set unchanged_legacy to 1 only for a verified readable historical name left unchanged. With 0, a blank value or no column, the checker applies naming checks. Folder and placement checks still apply. Supply asset_type from the vocabulary when the depicted asset cannot be identified from the historical filename. The brand archive (G18-03) is outside the check. Usage: python3 check_brand.py <Brand Vocabulary.csv> <listing.csv> <brands.csv>
- tools/build_bundle.py builds a root bundle from the core, Environment.md and Policies.md, adding Personal.md for a personal root (G00-47); it checks the README release, latest G99 entry and G99 header against one another, checks the environment marker against ENVLOG.md when supplied and the personal marker against its dated Revisions entries, verifies module IDs and filenames against G00-25, requires the masters link and a distinct source ID for each part, and hashes each master's bytes unchanged. The output may refresh an existing Sagelines.md. A separate staging directory may use a new personal.md. That name is reserved in source locations and is never used to replace an existing file. A path or filesystem alias to an input master or the ID map is rejected before changing its contents. Usage: python3 build_bundle.py <core dir> <env config dir> <ids.json> <output file> <generated by> <masters link> [<Personal.md path>]

Run the policy regressions with python3 -B tests/test_policies.py. The policy tools validate explicit metadata and target hashes; semantic review remains necessary for prose conflicts and applicability. Run the focused validator regressions with python3 -B tests/test_validators.py from the core directory. They exercise catalogue columns, mandatory values, obligation identities, variant overlap, lead times and brand language annotations on synthetic inputs.

## Versioning

The core uses vMAJOR.MINOR with a revision marker YYYY-MM-DD-Rnn (G00-17, G00-18); an environment uses its own marker E-YYYY-MM-DD-nn (G00-35), and a personal root's Personal.md the marker P-YYYY-MM-DD-nn (G00-47). A core upgrade and an environment change are therefore traceable independently, and each root bundle states the core and environment revisions and, for a personal root, the Personal.md revision.

## Local rule validation and template refresh

The schema and update procedure are in schemas/Local Rules.md (G00-48, G00-49). check.py and build_bundle.py validate the environment policy document. Check each root addendum separately before publishing its bundle:

```sh
python3 -B tools/policy_model.py <core dir> <env config dir> --addendum <Root-Addendum.md> --tag <TAG> --guide <Root-Guide.md>
python3 -B tools/update_policies.py <installed.md> <new-template.md> <candidate.md> --expected-sha256 <installed-file-hash> --repository <repository-url> --path <template-path> --commit <commit-sha>
```

The refresh tool writes only a new candidate file, preserving the local tail and history. It makes no network requests and approves nothing. Verify the supplied template against the pinned source, review the candidate and any changed targets, validate it with the core and environment, record the adoption and revisions, snapshot the old masters, then publish under G02. Never publish a candidate merely because the merge succeeded.
