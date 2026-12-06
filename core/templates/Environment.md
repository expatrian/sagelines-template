# Environment

- Set: Sagelines
- Environment revision: E-<YYYY-MM-DD>-01
- Core implemented: Sagelines <vX.Y> / <core revision>

## Owner and host account

**ENV-01** Owner: <name>. Owner's timezone: <IANA zone>.

**ENV-02** Host account: the Drive account <account> holds the top-level Sagelines folder <link> (G00-02).

## Organization register (G10-01)

**ENV-03**

Record each organization’s filing-group relationship in Role. Use None or Unconfirmed as G10-01 directs.

| Tag | Type | Name | Jurisdiction | Holder | Role | Filing name |
|---|---|---|---|---|---|---|

## Group labels and exclusions

**ENV-04** Group labels (G10-02): <label: members, exclusions>.

**ENV-05** Excluded organizations (G10-03): <names>.

## Accounts and roots

**ENV-06** Root accounts are recorded in ENV-09 in Roots.md (G10-04, G00-45).

**ENV-07** Historical filing-name variants to preserve (G10-05): <variants>.

## Locations

**ENV-08** Due Diligence collection (G22-01): <link>. History (G00-20): <link>. Runs (G32-20): <link>.

## Brand names

**ENV-10** Brand names (G18-04), as shown on each organization's logo.

| Tag | Brand |
|---|---|

## Retention and compliance calendar

**ENV-11** Retention schedule (G16-10). Periods are minimums; a period runs from the trigger stated. Classes not listed for a jurisdiction are Unverified and are kept under G16-01. <Verification date and agent.> Date the table was first verified: <YYYY-MM-DD or unknown>. Last full review (G00-40): <date, or none yet>.

| Jurisdiction | Organizations | Class | Minimum period and trigger | Source | Status |
|---|---|---|---|---|---|

**ENV-12** Exclusions (G17-10). <None, or the table rows.>

| Scope | Company | Obligation | Reason | Owner instruction | Lifted |
|---|---|---|---|---|---|

**ENV-13** Obligations catalogue (G17-03). Verified <YYYY-MM-DD> by <agent>. Entries marked Unverified are not applied (G17-06).

Date the table was first verified: <YYYY-MM-DD or unknown>. Last full review (G00-40): <date, or none yet>.

Completeness confirmations (G17-08): <dates, or none yet>.

Jurisdiction coverage (G17-03). An entry's jurisdiction covers these organization-register jurisdictions (ENV-03):

| Catalogue jurisdiction | Covers |
|---|---|

Event types (G17-02, G17-14): <event types>.

General extensions (G17-03):

| Entry | Period | Extended due date | Source |
|---|---|---|---|

Legal forms (G17-04): <comma-separated forms accepted by this environment>.

Jurisdiction keys (G17-04). For a number key, leave Values blank for an unrestricted domain or list allowed numeric literals and inclusive integer spans separated by commas, for example 0 to 9. An equality uses an admissible fact value. Ordering comparisons may use thresholds between or outside the allowed values.

| Key | Jurisdiction | Type | Scope | Values | Meaning |
|---|---|---|---|---|---|

| ID | Jurisdiction | Authority | Obligation | Role | Period type | Trigger events | Reads | Condition | Due-date rule | Lead time | Evidence | Source | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## NEVERTHELESS

None here. Record approved local rules only in Policies.md under G00-48; this file records configuration or implementation choices.
