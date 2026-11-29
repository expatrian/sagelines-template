# Agent Records and Reporting

- Module: G32
- Concern: Contents of 90 Agent Records, run folders, Notifications.txt, Improvement Reports.txt and the proposal decision lifecycle
- Applies to: all roots
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G01, G02, G11, G12, G13, G17, G21, G22, G30, G31, G40

## Scope

This module governs the records agents keep about their own work and how they report outcomes and proposals. The 90 Agent Records slot is defined in G11-02 and G40-01; business documents created by AI are placed under G12-19.

## 90 Agent Records

**G32-01** Directly inside 90 Agent Records keep Root Guide.md and README.md (G01-01), Notifications.txt and Improvement Reports.txt. Keep the root bundle (G02-02) and Root Addendum.md in 90 Agent Records/Guidelines.

**G32-20** Keep each run's evidence under Runs/YYYY-MM-DD - Short Task Description where the run's scope lives: in the root's 90 Agent Records/Runs for work on that root, and in the Sagelines folder's env/data/Runs for work on the core, env/config or env/data, including the Due Diligence collection, Company Facts.csv and compliance calendar runs, and for a run that moves or copies records between a personal root and an organization root (G00-46). A run on the core or the environment that also changes records in a root keeps its evidence in env/data/Runs, and each affected root's notification links to it. In a run that crosses between a personal root and an organization root, each root's notification and reports name the other root's items by filename only and link only the evidence in env/data/Runs (G00-45).

**G32-02** Use the run's start date (G00-37). If the same date and title recur, add ' - 02', ' - 03' and so on to keep run folders distinct. A resumed run uses its existing folder. Run folders need no filing-name prefix.

**G32-03** Create the run folder before recording the run's first evidence, then keep that run's evidence together. Keep existing names and IDs when migrating older run evidence; verify every moved evidence ID and hash or size, and record old and new parents for reversal.

**G32-21** Use the fixed administrative filenames in G32-22 without a filing-name prefix, date or annotation (G13-38). The folder identifies the run. Give other evidence short descriptive names in the same style.

**G32-22** Classify a run by what it does. A records-only run creates or updates records in place. A snapshot under G00-20, G21-12 or G22-20 counts as a record created in place. Use G31-01 to verify the result.

| What the run does | Evidence in its run folder | Final report |
|---|---|---|
| Moves, renames, copies or removes any Drive item, including during a mixed run or a standalone conformity audit | Follow G30. Keep Baseline.json, Plan.md, Change Log.md and Conformity Audit.md. | Conformity Audit.md |
| Conducts a standalone conformity audit without any of those operations | Run Log.md and Conformity Audit.md | Conformity Audit.md |
| Otherwise creates or updates records in place only | Run Log.md | Run Log.md |

In every Run Log.md, record each written file, its ID and its fresh readback verification. For a self-integrity audit (G00-39), follow its prompt and keep Self-Integrity Audit.md with Run Log.md.

**G32-04** Historical audit and baseline contents remain historical and need not be rewritten to reflect later moves. Evidence files created before G32-21 keep their names.

## Notifications.txt

**G32-05** Every authorized run, including failed, partial and blocked runs, appends a concise entry to 90 Agent Records/Notifications.txt in each affected root. Keep this exact UTF-8 filename and stable ID. Each entry gives:

- a unique notification ID (root tag, UTC timestamp and sequence);
- the agent or provider and available session, and the timestamp;
- the task or run ID and link, the root and the set, identified as G00-21 requires;
- the outcome: Completed, Completed with exceptions, Partial or Blocked;
- its types, one or more of: change record (the run changed records), report (it changed no records other than Notifications.txt, the calendar view of G17-17 and its own run evidence), warning (it raised an issue) and resolution (it resolved one); the affected records; and warnings, errors or inconsistencies;
- the action taken, unresolved items or owner decision needed, and the next responsible party when known;
- links to detailed evidence.

The entry lists in full what is open within the run's scope: a run whose only work is the compliance calendar lists the items of G17-16; every other run's entry for a root lists the open due-diligence issues that G22-09 reviews for it, and also the items of G17-16 when the run includes calendar work. No entry is summarized against an earlier one. Every entry follows the layout of core/templates/Notification Entry.txt.

**G32-06** A run with nothing open in its scope lists nothing; its outcome follows G31-09. An issue that outlives a run, such as a due-diligence warning (G22-10), carries a stable issue ID and a status: Open, Awaiting owner, Resolved or Informational. Do not invent assignees or copy sensitive contents unnecessarily.

**G32-07** Notifications.txt and Improvement Reports.txt are append-only and keep their file IDs. Read the file immediately before appending, preserve every previous byte, check for concurrent changes and verify the saved result; if concurrent edits are detected or preservation cannot be verified, stop and report the append as blocked rather than overwrite another agent's work. If a notification cannot be recorded, report that failure in the completion response and run evidence; the next authorized agent able to write records a clearly marked retrospective entry with the actual run and recording dates.

**G32-08** A resolution update references the issue ID and the entry that first raised it, and records who, when, the action, evidence and remaining limitations; never erase the original warning.

**G32-09** Keep operational findings in Notifications.txt and rule-change proposals in Improvement Reports.txt, cross-referencing them when one finding produces both. Link the notifications file and highlight actionable issues in the chat completion. Historical audit exceptions remain historical; when carrying one forward, identify its source and that it was not reverified.

## Improvement Reports.txt

**G32-10** After every successful authorized task under the set, assess whether the work revealed a useful adaptation of an existing rule or a new rule. If so, append an improvement report to 90 Agent Records/Improvement Reports.txt in each affected root and report the findings and file link to the owner in the completion response.

**G32-11** This exact UTF-8 plain-text filename is a designated administrative filename (G13-38), without filing-name prefix or annotation. Create and retain the file when a root is implemented, even without proposals.

**G32-12** Do not manufacture suggestions: if there are none, say so briefly in the completion response; no empty proposal is required. A task completed with exceptions must say so honestly; useful findings may also be recorded during partial or blocked work without calling the task successful.

**G32-13** Each entry contains:

- a unique entry ID (root tag plus UTC timestamp, and a sequence if needed);
- the agent name or provider, the available run or session identifier, and the UTC timestamp;
- the root tags, the task and its outcome (G32-05), and the set, identified as G00-21 requires;
- the finding and relevant evidence or Drive IDs;
- the affected rule identifier, or New rule;
- the proposed wording or concrete change, its rationale, benefit and trade-offs, and its scope;
- the proposed change class (G00-32);
- status Proposed, and the owner decision or approval reference when known.

Do not invent unavailable identifiers.

**G32-14** Before appending a proposal, check for an existing equivalent entry; append it under G32-07.

**G32-15** Do not put sensitive document contents in a report when a source reference suffices. Keep proposal status distinct from current binding rules; an approved change follows normal revision tracking (G00-18 to G00-22, G00-35) and reconciliation of affected guides.

## Proposal decisions

**G32-16** The agent receiving the owner's acceptance, rejection or deferral records it before closing its task, as a dated update referencing the original proposal ID with the owner instruction, the recording agent, any rationale given, the change class the owner confirmed or set (G00-32), and the status; never delete or rewrite the original proposal. Status is one of Proposed, Deferred, Approved - Pending Implementation, Implemented or Rejected.

**G32-17** Approval alone is not implementation. The implementing agent records, in an update referencing the original proposal ID, the changed documents and revisions, affected roots, audit evidence and any blockers, and marks the proposal Implemented only after verification. In the same run it sets the version and revisions (G00-17, G00-18, G00-35, G00-47) and records them, with the class and proposal IDs, in G99, ENVLOG.md or the Revisions section of Personal.md, core/README.md, Environment.md or Personal.md, and the bundle manifests. If implementation is handed off, record the responsible agent or task when known and keep Approved - Pending Implementation until completion; do not invent an assignee.

**G32-18** The agent recording a decision refreshes any current pending-proposals section or summary from the latest decision records: Proposed and Deferred items as awaiting decision, approved unfinished changes separately as awaiting implementation, and Implemented and Rejected items removed from the active list while their full history is kept. An agent reporting pending items reconciles all decision updates rather than repeating an obsolete status from the original entry. Decisions are recorded and lists maintained during authorized tasks (G00-36).

## Conformance checks

**G32-19** Verify that 90 Agent Records, its README.md, the standard Improvement Reports.txt and the relevant Runs folder exist (G32-01, G32-11, G32-20); that any identified improvement was appended without loss of prior entries and reported to the owner (G32-07, G32-10, G32-14); that the run notification and any resolution updates are recorded without losing history (G32-05, G32-07, G32-08); and that no record of the run in a root names a root of the other kind beyond what G00-45 allows.
