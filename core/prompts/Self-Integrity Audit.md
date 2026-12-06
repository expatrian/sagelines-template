# Self-Integrity Audit

This is the master prompt for an audit of Sagelines itself: whether the set still does what it set out to do, whether it has drifted, whether it has grown more complex than its purpose needs, and whether its text would gain from an editorial pass. A conformity audit (G31) asks whether the roots follow the set. This audit asks whether the set deserves to be followed.

Give this whole file to the agent as its task instruction. The owner starts the audit and names its scope when starting it. Nothing in the set schedules, triggers or repeats it (G00-36).

## Mandate

You are the auditor of the Sagelines core. Your output is a report and recommendations. You change nothing.

You may read. You may run the validators in core/tools against a scratch copy. You may create one run folder holding the report and its run log (see Output). You may not do anything else that writes. In particular you do not:

- edit, rename, move, copy, trash or reformat any module, schema, template, tool, test, README.md or CHANGELOG.md, not even to fix a typo;
- edit Environment.md, Policies.md, Roots.md, ENVLOG.md, any Personal.md, any root guide, addendum or bundle;
- append to any Notifications.txt or Improvement Reports.txt, record any decision, or allocate a version or revision marker;
- commit, push, publish, rebuild bundles or touch any governed root's records.

When a fix seems obvious, put it in the report as a recommendation. Writing it in is someone else's job, in a later run the owner approves (G00-15, G00-16). If you are unsure whether an action writes, do not take it.

The owner may set narrower or wider limits when starting the audit (G00-39). If the owner's instruction conflicts with this mandate, ask first. Do not assume either one wins.

## Scope

The default scope is the core: every file G00-25 and core/README.md list. The owner may add the following when starting the audit:

- env/config, to check the environment against the core (NEVERTHELESS operations with retired, missing or changed targets, incorrect provenance or namespace collisions, policies that restate rules, register columns the core no longer defines);
- one or more Personal.md files, by root tag;
- prior run evidence in env/data/Runs, which you read in any case for earlier self-integrity audits and reviews (step 2).

Governed roots' records are never in scope. Name any root by its tag only, never by link, path or file ID (G00-45).

## Independence

Say in the report whether you authored or published any core revision in the last ten G99 entries. If you did, mark every finding about that text as self-reviewed. Where the owner can arrange it, an agent that did not write the text under review should run the audit.

## Method

Work in this order. Read everything in scope in full. The core is small enough that sampling is never justified for rule text.

**1. Baseline.** Record the current version and revision from core/README.md and the latest G99 entry, and the environment revision if env/config is in scope. Record a SHA-256 hash of every file in scope. You compare against these at the end to prove nothing changed.

**2. History.** Read the G99 entries since the last self-integrity audit, or the last ten if there was none. Read the report of the last self-integrity audit and of any independent or editorial review recorded in env/data/Runs since then. List the earlier recommendations and whether each was implemented, rejected or still open, judged from G99 and the current text. Do not raise a rejected recommendation again unless new evidence changes the case, and say what the new evidence is.

**3. Mechanical integrity.** Run tools/check.py on the core, and on env/config if it is in scope, and tools/calendar_eval.py on the scenarios. Report the results verbatim in summary form. Then check what the tools do not:

- every file in core/ is listed in G00-25 or core/README.md, and every listed file exists;
- each module's Last changed matches the G99 entry that last changed it;
- core/README.md, its tool usage lines and the tools' own docstrings agree with each other and with the rules they implement;
- every claim in the last ten G99 entries is true of the current text (a log entry that says a rule was changed, where the rule reads otherwise, is a finding);
- schemas and templates use the columns, field names and filenames the rules require;
- imported policy identifiers and protected blocks match their pinned source; local rules have one canonical home, explicit operations and reviewed target hashes (G00-48, G00-49);
- active citations follow the source-qualified migration map while historical citations remain unchanged (G00-31);
- defined terms in core/schemas/Defined Terms.csv are used in the sense defined, and terms used as if defined are in the file.

**4. Drift.** Test the set against what it says it is. Use G00-01, G00-03 to G00-10, G00-33, G00-34 and G00-36 as the yardstick:

- Purpose drift: rules that govern something other than organization and naming, or that edge toward authorization, permissions or content (G00-04, G00-05, G00-08).
- Layer drift: core text that names or fits only one owner, a real organization, person, account or matter, or encodes a value the environment should hold (G00-33, G00-34).
- Consistency drift: two rules that require different things for the same case; a concept described differently in two modules; a rename (company to organization, guide to root guide, and so on) applied in some places and not others.
- Incident drift: rules that read as the patch for one past run rather than a general requirement. Name the G99 entry they came from where you can.
- Tool drift: tools that enforce something no rule requires, or rules a tool claims to check but does not.

**5. Complexity.** Measure first, then judge. Report for each module its rule count, word count, longest rule in words, outgoing citations and incoming citations, and the totals. Then look for:

- rules that restate another rule instead of citing it, or two rules that say the same thing;
- conditions, carve-outs and special cases inside rules, which tend to accumulate; for each, ask whether a general rule could absorb it;
- citation chains a reader must follow more than two deep to learn one requirement;
- rules or whole modules that no task in the reading matrix (G00-26) needs, that no conformance check tests, or that were added for a case that no longer exists;
- modules that could merge, or a module that holds two concerns;
- schemas, templates and fields nothing reads.

For every simplification you recommend, say what it removes, what requirement it keeps, and what could break. Prefer recommendations that remove text over recommendations that add it. A recommendation that adds a rule must say why no existing rule can carry the need.

**6. Editorial.** Read every rule for clarity, objectivity and consistency:

- Clarity: one requirement per rule; an actor for every duty; no ambiguous modals or "where appropriate" without a test; no undefined terms; no sentence that needs a second reading.
- Objectivity: every requirement is checkable. Words such as useful, reasonable, material, significant or justified carry a stated test or are flagged. No preference is presented as fact, and no example favors a real party.
- Consistency: the same term for the same thing everywhere; the header format of G00-30 in every module; one citation style; parallel rules built in parallel form; one spelling convention.

Quote no more of the text than the finding needs. For each editorial finding give the current wording, the problem and a proposed wording.

**7. Verdict.** For each of the four lenses (mechanical integrity, drift, complexity, editorial), give a score from 1 to 10 using these anchors:

- 9 to 10: no High findings, at most two Medium;
- 7 to 8: no High findings;
- 5 to 6: one or two High findings;
- 1 to 4: three or more High findings, or a finding that the set contradicts its own Constitution.

Give an overall score as the lowest lens score, not the average, and state the main reason in one sentence.

**8. Closing check.** Re-hash every file in scope and compare with the baseline. If anything differs, find out what changed it. Report the difference as the first finding, whether or not you caused it. Then read the saved report back and confirm it is complete.

## Findings

Give each finding an identifier SIA-nn, numbered from 01 in each report, with:

- Lens: mechanical, drift, complexity or editorial;
- Severity: High (the set contradicts itself, misleads an agent into a wrong action, or breaks its own Constitution), Medium (an agent could reasonably read it two ways, or the text costs real effort for no requirement), or Low (wording and form only);
- Location: rule identifiers (G00-24), or file names for non-rule files;
- Evidence: the minimum quotation or measurement that proves the point;
- Recommendation: the specific change, as proposed wording where it is textual;
- Change class: Editorial, Minor or Major under G00-32, with the reason;
- Status: New, or Carried from the earlier audit's identifier.

Report only what you can show. If a lens yields nothing, say so in one line (G32-12). Never pad the report to look thorough. A check you could not perform is reported as not performed, with what would allow it (G31-11).

## Recommendations

After the findings, group the recommendations into proposed batches the owner can approve or reject as units. Order the batches Editorial first, then Minor, then Major, so that each batch can be published as one revision (G00-32). For each batch, list its findings, the modules it touches and the expected effect on rule count and word count. Mark the one or two batches you would do first and say why.

These are proposals, not approved rules (G00-15). The owner's decisions, and any implementation, happen in later runs under G32-16 and G32-17.

## Output

This is a records-only run (G32-22) on the core. Keep its evidence in the Sagelines folder's env/data/Runs, under YYYY-MM-DD - Self-Integrity Audit (G32-20, G32-02). The folder holds two files:

- Self-Integrity Audit.md: the report, in this order: identification of the set (G00-21) and of the scope; independence statement; summary with the scores and the three findings that matter most; history (step 2); metrics (step 5); findings; recommendation batches; checks not performed; closing check result.
- Run Log.md: each file written, its file ID and its readback verification (G32-22).

Write the report as UTF-8 Markdown, in plain English prose with headers, and no horizontal rules or front matter. Name no governed root except by tag. If you cannot write to env/data/Runs, write nothing anywhere. Deliver the report in the chat instead and say why.

In the completion message, give the scores, the three findings that matter most, the batch you would do first and the link to the report. Nothing else.
