# Compliance Calendar

- Module: G17
- Concern: Company filing, payment, renewal and audit obligations: the obligations catalogue, company facts and exclusions, the obligations register, evidence of fulfilment, statuses and the derived calendar
- Applies to: organization of type company
- Set: Sagelines
- Last changed: 2026-11-28-R53
- Depends on: G00, G10, G12, G13, G16, G20, G21, G32

## Scope

This module tracks obligations that companies in scope owe to registries, tax authorities, licensing bodies, registered agents and auditors, and whether each has been met. Excluded companies and obligations (G17-10) and obligations of individuals, including the owner as director or beneficial owner, are out of scope; every other company in the organization register is in scope. The module records and reports; it files nothing, pays nothing and contacts no one. It runs only within a task the owner starts, not merely one the owner authorizes (G00-36), and judges dates as G00-37 states.

G17-09 identifies unsupported cases and labels the affected items (G17-01). G17-12 determines their status and G17-15 assigns responsibility for handling them outside the calendar.

## Layers

**G17-01** The calendar has four layers, each with one source of truth:

| Layer | Location | Holds |
|---|---|---|
| Catalogue | ENV-13 in the environment (the catalogue section) | Rules: what is owed, by which companies, when, and what proves it |
| Company facts | env/data/Company Facts.csv | Facts the rules depend on |
| Exclusions | ENV-12 in the environment | Companies and obligations excluded by the owner (G17-10) |
| Register | `<TAG> - Obligations Register (AI).csv` in the company's 01 Corporate/Compliance | Recorded facts: evidence of fulfilment (G17-11), extensions, events, records of non-fulfilment and responsible-party overrides (G17-02) |

The calendar is derived from these layers each time it is produced, in every run afresh: due dates, statuses, responsible parties (G17-15) and items within their lead time (G17-03) are recalculated in every run and recorded only in the view of G17-17 and in the notifications of G17-16; no later calculation reads either. An item is one obligation for one company for one period (G17-03), or for one recorded event. For each recurring obligation the calendar covers every period falling due from 24 months before the company's scope_entry_date fact, or from its incorporation if later and recorded, through the next period to fall due. A period that ends before the company's incorporation produces no item. A company's first calendar run records scope_entry_date as the run's date, and the run after an exclusion of the company is lifted records it again. For an obligation whose exclusion for the company was lifted, the range starts no earlier than 24 months before the date it was lifted (G17-10).

**G17-02** The register is a designated internal tracker and administrative filename (G13-38), edited only under G00-29, with the columns of the core schema Obligations Register.csv. One row records one fact about one obligation for one period (G17-03) or event, identified in the period column by its label: YYYY for a calendar year, FY followed by the year in which the financial year ends for a financial year, AP followed by the period's end date (YYYY-MM-DD) for an annual period, YYYY-MM for a month, LY followed by the licence expiry date (YYYY-MM-DD) for a licence term, and the event date followed by the event type (YYYY-MM-DD event_type) for an event, with ' - 02', ' - 03' and so on added for each further distinct event of the same type on the same date, in the order the events are recorded; a record that covers several events is entered once under each of their labels; a handled row holds the label of the item it closes (G17-09). A rejected row leaves the next eligible event label available. Preserve an existing later suffix when its position is accounted for by an otherwise valid event with a rejected label. Attach references only to an accepted event with that exact label. Use an event, instruction or observation once its date is reached on the owner’s calendar. For an extension the date means its new deadline, which can be in the future. The record_type and its columns:

| record_type | obligation_id | evidence_type | date | detail |
|---|---|---|---|---|
| evidence | The entry | authority_record, filed_document, certificate or provider_confirmation (G17-11) | The date of fulfilment the record shows; for a certificate, its issue date | Optional |
| non_fulfilment | The entry | authority_record or owner_confirmation (G17-11) | The date of the record | Optional |
| extension | The entry | none | The new due date | The authority's grant |
| event | Blank | none | The event date | The event type, from the catalogue's event types |
| responsible_party | The entry | none | The date recorded | The named party from the effective period onward. Use the latest effective period at or before the item, then the latest date recorded for that period. For conflicting assignments tied on date, use the latest recorded_utc if all their instants are known. If they still cannot be ordered, assign the item to the owner and name the conflict |
| handled | The entry | none | The date recorded | The owner's instruction that a first_financial_year, "<period> (first_financial_year)" or earlier_licence_terms item was handled outside the calendar; the evidence link goes in evidence_url |

An owner's confirmation that an obligation was met and a registered agent's or accountant's statement that it was not are not ranked records; the run asks for a ranked record instead and notes the statement in its Notifications.txt entry (G32-05).

## Catalogue

**G17-03** Each catalogue entry states:
- an identifier (OB-<jurisdiction code>-<nn>), the jurisdiction, the authority and the obligation;
- its role, registry or tax and accounting, which decides who is responsible (G17-15);
- its period type: calendar year, financial year, annual period, month, licence term or event. A period is the span one item covers. An annual period runs for twelve months to the day and month the entry states, written as annual period ending MM-DD, whatever the company's financial year. For an event entry, the event types that trigger it;
- the reference period its per-period facts are read for (G17-09): the item's own period, or the last financial year ending before the item's due date, before any extension;
- a condition (G17-04);
- a due-date rule that also expresses the recurrence: a fixed calendar date; a fixed date chosen by a fact; the first day of the month of the incorporation anniversary; an anniversary of incorporation; an offset from the end of the period, which, from a period ending on a month's last day, ends on the target month's last day; a licence expiry; a day set by the authority's published calendar recorded in the catalogue section; or an offset from an event. Anniversary rules start at the first anniversary;
- where the due-date rule assumes that a year end other than the financial year end coincides with it, the yes-no key, defined in the catalogue section, that confirms it (G17-09);
- a lead time: the number of days before the due date from which an item is Due (G17-12);
- the evidence documents it looks for, each mapped to a type of G17-11; records of other ranked types also count, except certificates, which count only where the entry, or the variant that applies when variants have their own evidence documents (G17-05), lists them;
- the legal source, and its status, Verified or Unverified (G17-06).

An entry applies only to companies whose jurisdiction in the organization register (G10-01) the catalogue section lists as covered by the entry's jurisdiction. The verification date is stated for the entry or for the catalogue section as a whole. A general extension the authority publishes for a period is recorded in the catalogue section against the entry and period, and applies to every company as an evidenced extension (G17-12).

**G17-04** The catalogue section lists the legal_form values accepted in this environment. A condition is written only in defined fact keys: the general keys of the core schema Company Fact Keys.csv, or keys the catalogue section defines for one jurisdiction, used only by that jurisdiction's entries. It is one or more comparisons joined by AND, or the word `always`. Comparisons are `key = value` and `key != value` for any key, and `key < n`, `key <= n`, `key > n` and `key >= n` for number and money keys only; a money threshold is followed by a three-letter currency code. A condition is false when any comparison is false; otherwise it is undetermined when any fact it needs is missing (G17-09); otherwise it is true. An event entry uses `always` and runs from the evidenced event (G17-14).

**G17-05** Where a company's type or size changes what is owed rather than whether it is owed, the entry carries variants (OB-<jurisdiction code>-<nn><letter>), each with its own condition and, where they differ, its own due-date rule, lead time and evidence documents (G17-11). For any combination of fact values at most one variant of an entry applies; where none applies, the obligation does not apply. Variants of an entry whose reference period is the last financial year share one due-date rule, since the variant is chosen from the period that rule dates.

**G17-06** The catalogue is a sourced table (G00-40). An entry is Verified only when its obligation, condition and due-date rule each rest on a source G00-40 accepts; an Unverified entry produces no items, and every calendar item that depends on a Stale entry carries the Stale marker.

**G17-07** Besides the reviews G00-40 requires, a Stale entry is reviewed when it is about to judge a period and the run can review it; otherwise it is applied as Stale (G17-06).

**G17-08** Once a year, at the full review, ask the owner whether each jurisdiction's catalogue entries should be sent to the registered agent or accountant of the companies in that jurisdiction to confirm they are complete. Their written confirmation is filed once, in the 01 Corporate/Compliance folder of the first company in the organization register (G10-01) whose jurisdiction the catalogue jurisdiction covers (G17-03), and the catalogue section records its date for that jurisdiction. Its link is kept in the run folder of the review that received it, in env/data/Runs (G32-20), never in the catalogue (G00-45).

## Company facts and exclusions

**G17-09** Company facts are kept in env/data/Company Facts.csv with the columns of the core schema of that name; an authorized run records and corrects them, with the source document or owner instruction each rests on. A fact the owner states as a belief rather than a certainty, or that rests only on the organization register, is recorded with its rests_on beginning "Unconfirmed:"; it is applied, and every calendar run lists it while any item reads it, until a row resting on a document or a firm owner instruction supersedes it (G17-16). Every key, general or jurisdictional, is marked standing or per-period where it is defined:
- a standing fact holds from the date it is recorded from, or from formation, which is the incorporation date, until a later record for the same key supersedes it; a condition reads it as in force at the end of the item's own period, and a due-date rule, like G17-15, as in force on the run's date. incorporation_date always holds from formation, and each licence_expiry record dates the licence term starting on its from date;
- a per-period fact is recorded for one period label and holds for that period only; a condition reads it for the entry's reference period (G17-03). A calendar year and a financial year covering the same span are the same period for this purpose.

A correction is recorded as a new row with the same key and the same from date or period; the row recorded latest supersedes the earlier one, which is kept. Every incorporation_date row is a correction of the others. Records with different from dates establish successive effective values. An unchanged value reaffirms the fact. If the latest corrections for the same effective fact disagree at the same recorded instant, including undated rows tied with each other, the value is unresolved. Apply this across equivalent period labels. Name the key and send an affected undecided item to the owner until a later correction resolves it. Equal values can be combined. A dated correction takes precedence over undated legacy rows.

A fact not recorded is missing: an item whose condition, variant or due date needs it is Unknown (G17-12) with the missing fact named, never assumed. A money fact is written as a number followed by a three-letter currency code, and a money threshold is evaluated only against a fact in the same currency; otherwise the fact counts as missing. A financial year ends on each occurrence of financial_year_end; 02-29, as a financial year end or an incorporation date, means the last day of February.

An entry whose items cannot be dated shows Unknown items (G17-12) as the table gives. Rows 1 to 5 stand for the whole entry: one item, labelled by the first row that applies and naming every row that applies. Rows 6 to 9 add or replace single items, one for each case that applies. The financial year of incorporation is irregular when incorporation_date is recorded and is not the day after a financial year end. No item is shown when the entry's condition is already false on standing facts in force on the date in the last column.

| Row | Label | Unsupported case | When | Condition tested on |
|---|---|---|---|---|
| 1 | change_of_financial_year_end, or else financial_year_end | change_of_financial_year_end only | The entry's periods, due dates or reference period depend on the financial year end, and successive financial_year_end records have different values after corrections, or else none in force on the run's date | Every date from the start of the range (G17-01) to the run's date |
| 2 | The confirming key, or else other_year_end | other_year_end only | The due-date rule assumes another year end (G17-03), and that key is missing, or else is no | As row 1 |
| 3 | incorporation_date | No | The due-date rule reads incorporation_date, as an anniversary rule does, and it is missing | As row 1 |
| 4 | The key a published calendar is read by | No | That key is missing | As row 1 |
| 5 | licence_expiry | No | A licence-term entry has no licence_expiry record | As row 1 |
| 6 | earlier_licence_terms | earlier_licence_terms | In a licence-term entry, the earliest recorded licence term starts after the start of the range, unless licence_first_issued equals the start date of that earliest recorded term | The day before that term starts |
| 7 | "licence_expiry after LY" followed by the expiry date | No | In a licence-term entry, the next recorded term does not start on the day after that expiry or, for the latest recorded term, its expiry is past | The day after that expiry |
| 8 | first_financial_year | first_financial_year | Replaces the item of a financial-year entry for the irregular financial year of incorporation | The end of the item's own period |
| 9 | The item's own period followed by (first_financial_year) | first_financial_year | Replaces the item of an entry whose reference period (G17-03) is that irregular year, or a financial year ending before incorporation, whatever the length of the first year | As row 8 |

When the owner says an obligation does not apply, record the fact that makes it so, or an exclusion (G17-10).

**G17-10** The owner may exclude a company, or one obligation for a company, from this module, for example because its registered agent or accountant handles it entirely. Record each exclusion in the environment with its scope, reason, the owner's instruction and date. From then on the excluded company or obligation gets no new register rows, calendar items, notifications or audit findings, and nothing is raised about it unless the owner asks. Rows recorded before the exclusion are kept under G16, ignored while it lasts and applied again when it is lifted. Lifting an exclusion is recorded with it, with the owner's instruction and date. Exclusion differs from Not applicable (G17-12), which follows from the facts. It does not affect retention (G16) or any other module.

## Evidence and statuses

**G17-11** Evidence of fulfilment, and records that an obligation was not met, are ranked on one scale, strongest first:
1. authority_record: the authority's own record, whether an acknowledgement, receipt or confirmation of fulfilment, or a record of non-fulfilment;
2. filed_document: the filed document itself;
3. certificate: a certificate of good standing, incumbency or tax compliance issued by the authority and listed among the evidence documents of the entry or of its applying variant (G17-03), which proves fulfilment of that entry's obligation falling due on or before its issue date, the extended date where an extension applies, but not when it was met;
4. owner_confirmation: the owner's confirmation that the obligation was not met;
5. provider_confirmation: the registered agent's or accountant's written confirmation that it was met.

A ranked record counts only when company, obligation and period all match and it is eligible on the calculation date under G17-02. The deciding records are the counting records of the strongest rank present. When they disagree on whether the obligation was met, the item is Unknown (G17-12) with the conflict named. When they agree that it was met, fulfilment is dated by the earliest of them; a deciding certificate gives no date.

**G17-12** Each item takes the first status that applies, in this order:

| Status | Condition |
|---|---|
| Fulfilled | The deciding records (G17-11) show fulfilment, and either it was on or before the due date or the deciding record is a certificate |
| Fulfilled late | The deciding records show fulfilment after the due date |
| Unknown | The deciding records conflict (G17-11). Name the conflict and any missing fact needed for the condition or variant. |
| Not applicable | The condition is false (G17-04) |
| Unknown | A fact needed for the condition or variant is missing |
| Overdue | The due date is past and the deciding records show non-fulfilment |
| Unknown | The due date is past and no record decides the item |
| Due | On or before the due date and within the lead time |
| Upcoming | Before the lead time begins |

A due date is past from the day after it. Three markers may accompany a status, besides Stale (G17-06). Extended: an evidenced extension replaces the due date, the latest extended date applying, and the marker stays until that date is past. Timing unproven: the deciding record is a certificate. Contradicted applies when a stronger deciding record shows non-fulfilment despite an eligible record of fulfilment, or when records of the deciding rank disagree on fulfilment. After the deadline, an applicable item with no deciding evidence is Unknown. A first_financial_year, "<period> (first_financial_year)" or earlier_licence_terms item for which the register holds a handled row (G17-02) takes the status Handled instead of Unknown. The other unsupported cases cover the whole entry and stay Unknown until the facts change or the owner records an exclusion (G17-10).

**G17-13** Each register row records the environment revision in force when it was recorded, as an audit trail. Every run judges every item afresh from the current catalogue, facts and register. Determine Contradicted from the current records under G17-12 and report the marker with the item's status (G17-16).

**G17-14** Events that start obligations, such as a change of director, member or beneficial owner, are recorded in the register when an authorized task evidences them, including organogram updates (G21-02). An event produces one item for each event entry that lists its event type, running from the event date.

## Responsible parties and reporting

**G17-15** An item that is Unknown because a fact is missing, or that shows a case marked unsupported in G17-09, goes to the owner, with the fact or case named, whatever else is recorded. Otherwise its responsible party is the register override in force for its period (G17-02) if recorded; otherwise, for a registry obligation, the company's registered_agent fact and, for a tax and accounting obligation, its accountant fact, each as in force on the run's date; otherwise the owner, with the missing registered_agent or accountant fact named. Calendar items show their responsible party and, where the registered agent or accountant in force at the item's due date (the extended date where one applies) differs from the one in force on the run's date, that one as well.

**G17-16** In each company in scope, the calendar run's Notifications.txt entry (G32-05) lists Due, Unknown and Overdue items, grouped by responsible party so each group can go to that party as one question. Each listed item shows its obligation or variant, status, markers, the fact, case or conflict it names, and the registered agent or accountant at the due date where G17-15 shows one. Consecutive items of one entry that agree in all of these and in responsible party are listed as one range, from the first period to the last, with their count. The entry also lists every Unconfirmed fact that an item of the run reads (G17-09), one line each, and, as one line, the Stale entries applied. Fulfilled, Fulfilled late, Not applicable and Handled items are not listed; the view of G17-17 shows them. Every run lists in full; none is summarized against an earlier one (G32-05).

**G17-17** The group calendar, Compliance Calendar.md in env/data, presents the calendar of all companies in scope for the owner's view: one table per company, with columns for obligation (the variant where one applies, G17-05), period, due date, status, markers and responsible party, with the registered agent or accountant at the due date where it differs (G17-15), ordered by due date. It shows every item, including Fulfilled and Not applicable ones. Give each company table its calculation date in the owner's timezone (G00-37). A partial update changes that date only for the tables recalculated. Each calendar run regenerates the tables of the companies it covers and removes the table of any company no longer in scope; the view is never edited and no rule reads it.

**G17-18** Evidence of fulfilment stays filed where G12 places it and keeps the retention class G16-02 gives it; the register links to it and never moves or copies it. Records in 98 Pending Transfer are outside this module (G20-09).

## Conformance checks

**G17-19** Verify that every Fulfilled and Fulfilled late item and every extension links to records that match company, obligation and period, or, for a general extension, to its catalogue source; every row's record_type and evidence_type form a pair G17-02 allows and its period label follows G17-02; every handled row holds a first_financial_year, "<period> (first_financial_year)" or earlier_licence_terms label and carries the owner's instruction and an evidence link; every exclusion carries its scope, reason, instruction and date and no new row or item followed it; every row carries the environment revision in force when it was recorded; no Unverified entry was applied; every catalogue entry states its jurisdiction, role and period type, and every fact key its scope; variants that read the last financial year share one due-date rule; every condition uses defined keys only and no two variants of an entry overlap; Stale items are marked; and no due date or status is stored in the register. Unknown items are matters for their responsible party, not audit findings.
