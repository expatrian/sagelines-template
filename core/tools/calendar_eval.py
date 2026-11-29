#!/usr/bin/env python3
"""Reference evaluator for G17 Compliance Calendar.

Applies the G17 rules, as written, to the scenarios in core/tests/G17 Scenarios.json
and compares each result with the scenario's expected outcome. Each decision
point names the rule it implements. Where the text does not decide a case, the
evaluator raises Undecided instead of guessing.

Scenario fields: today; company (jurisdiction, excluded, excluded_obligations,
lifted_obligations: obligation -> date the exclusion was lifted); coverage
(catalogue jurisdiction -> covered organization-register jurisdictions); entry (the
catalogue entry; optional assumes: the confirming yes-no key of G17-03; optional
certificates: true when the entry lists a certificate among its evidence documents;
variants may carry their own lead_days, and due where the entry reads its own
period); event_types (catalogue event-type vocabulary, when supplied); facts (rows: key, value, from or period, optional recorded_utc);
supply facts for one company only. Empty optional CSV cells are accepted. Undated legacy corrections sort first. Disagreeing latest corrections tied at the same instant are unresolved.
Register (rows as in Obligations Register.csv). An unknown record type, a non-text period or a period label inconsistent with the entry produces a row diagnostic and leaves valid rows in use. Period validation is independent of the calculation window. Event periods use the full G17-02
label, including the suffix on repeated events. A rejected row leaves the next eligible label available. A later explicit suffix
may retain its original position across a row rejected solely for its label. Conflicting labels are diagnosed
and skipped, and references to an ineligible event cannot affect another event.
The fields also include fact_scopes (scopes of the
jurisdiction keys, as the catalogue's Scope column states them); fact_types (their
types, as the catalogue's Type column states them). Number keys compare as numbers
for every operator (G17-04). Periods are chosen by the due date of the variant that
applies (G17-01, G17-05). For invalid input a scenario can expect the exact
diagnostic instead of calendar items.

Due rules: monthly selects a day in the next month of a monthly period.
day_in_month_after_end selects a day in the specified number of months after
the period's end month (months: positive integer). Each takes either day or a
digit_key and calendar mapping digit strings to days of the target month.

Item output: status; flags; variant; party and party_at_due (when check_party);
named (the facts, cases or conflict an item names, G17-09, G17-11, G17-15).
Notification output (G17-16): listed (party -> labels of Due, Unknown and
Overdue items, consecutive alike items as 'first to last (n)'); stale_entries;
unconfirmed (Unconfirmed facts the run's items read, G17-09); register_issues when
ranked evidence or an individual extension lacks a usable HTTP(S) evidence_url,
or the individual extension lacks the authority's grant in detail. These rows
also need a date, period and an allowed record_type/evidence_type pair. Observations,
handled instructions, assignment records and events dated after today are reported
and skipped. Assignments require a named party and an effective period of the entry’s type. A future assignment period remains valid when recorded today. An extension's date is
the new deadline and may be in the future. Invalid or future-dated observations
cannot decide a status or change a due date. The caller verifies that a linked
record matches the company, obligation and period. general_extensions maps
periods to dates taken from the verified catalogue's sourced general grants.
"""
import csv
import json
import os
import re
import sys
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from operator import eq, ne, lt, le, gt, ge
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
RANK = {'authority_record': 1, 'filed_document': 2, 'certificate': 3,
        'owner_confirmation': 4, 'provider_confirmation': 5}
POSITIVE = {'authority_record', 'filed_document', 'certificate', 'provider_confirmation'}
NEGATIVE = {'authority_record', 'owner_confirmation'}
RECORD_TYPES = ('evidence', 'non_fulfilment', 'extension', 'event', 'responsible_party', 'handled')
HANDLEABLE = ('earlier_licence_terms', 'first_financial_year')  # G17-12: single items that stand for closed periods


class Undecided(Exception):
    pass


def d(s):
    return date.fromisoformat(s) if s else None


def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def ymd(y, m, dd):
    """G17-09: 02-29 means the last day of February."""
    if m == 2 and dd == 29 and not leap(y):
        dd = 28
    return date(y, m, dd)


def annual_period_end(period_type):
    match = re.fullmatch(r'annual period ending (\d{2})-(\d{2})', period_type)
    if not match:
        raise ValueError(f'invalid annual period: {period_type}')
    month, day = map(int, match.groups())
    try:
        date(2000, month, day)  # A leap year admits February 29.
    except ValueError as error:
        raise ValueError(f'invalid annual-period end: {period_type}') from error
    return month, day


def verification_date(value):
    if isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise ValueError(f'G17-06: verification date must be a valid YYYY-MM-DD date, got {value!r}')


def validate_status(status):
    if status not in ('Verified', 'Unverified'):
        raise ValueError(f'G17-06: expected Verified or Unverified, got {status!r}')


def validate_triggers(triggers, event_types=None):
    if not isinstance(triggers, list) or not triggers or any(not isinstance(t, str) or not t.strip() for t in triggers):
        raise ValueError('G17-03: an event entry must list at least one nonblank trigger event')
    if event_types is not None:
        unknown = [t for t in triggers if t not in event_types]
        if unknown:
            raise ValueError(f'G17-14: trigger event {unknown[0]} not in the event types')


def validate_period(period_type, condition):
    if period_type.startswith('annual period ending'):
        annual_period_end(period_type)
    elif period_type not in ('calendar year', 'financial year', 'month', 'licence term', 'event'):
        raise ValueError(f'unknown period type: {period_type}')
    elif period_type == 'event' and condition != 'always':
        raise ValueError('G17-04: an event entry must use the condition always')


def add_months(x, n):
    y, m = divmod(x.month - 1 + n, 12)
    y, m = x.year + y, m + 1
    last = [31, 29 if leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return date(y, m, min(x.day, last))


def key_scopes(extra):
    scopes = {}
    for r in csv.DictReader(open(os.path.join(HERE, '..', 'schemas', 'Company Fact Keys.csv'), encoding='utf-8')):
        scopes[r['key']] = r['scope']
    scopes.update(extra or {})
    return scopes


def key_types(extra):
    types = {}
    for r in csv.DictReader(open(os.path.join(HERE, '..', 'schemas', 'Company Fact Keys.csv'), encoding='utf-8')):
        types[r['key']] = r['type']
    types.update(extra or {})
    return types


def recorded_order(row):
    """Undated legacy facts sort before dated corrections."""
    stamp = (row.get('recorded_utc') or '').strip()
    if not stamp:
        return (datetime.min.replace(tzinfo=timezone.utc), '')
    match = re.fullmatch(r'(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:?\d{2})', stamp)
    if match:
        clock, fraction, offset = match.groups()
        try:
            instant = datetime.fromisoformat(clock + ('+00:00' if offset == 'Z' else offset))
            return (instant.astimezone(timezone.utc), (fraction or '').rstrip('0'))
        except (ValueError, OverflowError):
            pass
    raise Undecided(f'G17-09: invalid recorded_utc {stamp!r}')


def normalize_fact(row, scopes):
    row = {k: v for k, v in row.items() if k not in ('from', 'period') or str(v or '').strip()}
    key = row['key']
    fields = set(row) & {'from', 'period'}
    scope = scopes.get(key)
    if len(fields) != 1 or (scope == 'standing' and 'from' not in fields) or (scope == 'per-period' and 'period' not in fields):
        raise Undecided(f'G17-09: {key} needs one populated scope field matching its declared scope')
    return row


def latest_fact(rows):
    """Resolve one effective fact by recording instant, preserving unresolved ties."""
    if not rows:
        return None
    latest = max(recorded_order(row) for row in rows)
    tied = [row for row in rows if recorded_order(row) == latest]
    values = {row['value'] for row in tied}
    if len(values) != 1 or any(row.get('_conflict') for row in tied):
        return dict(tied[0], value=None, rests_on='', _conflict=True)
    # Equivalent confirmations may come from different sources. Prefer firm evidence.
    return min(tied, key=lambda row: ((row.get('rests_on') or '').startswith('Unconfirmed:'),
                                       str(row.get('rests_on') or ''), str(row.get('period') or ''),
                                       str(row.get('from') or '')))


class Facts:
    """G17-09: standing facts hold from their date ('formation' is the incorporation date);
    per-period facts hold for one label. A later-recorded row with the same key and the same
    from date or period corrects the earlier one; every incorporation_date row corrects the others."""

    def __init__(self, rows, scopes, today):
        self.scopes, self.today = scopes, today
        normalized = [normalize_fact(row, scopes) for row in rows]
        self.inc_row = latest_fact([row for row in normalized if row['key'] == 'incorporation_date'])
        self.inc = d(self.inc_row['value']) if self.inc_row else None
        groups = {}
        for row in normalized:
            key = row['key']
            if key == 'incorporation_date':
                identity = (key,)
            elif 'period' in row:
                identity = (key, 'period', row['period'])
            else:
                identity = (key, 'from', self._start(row))
            groups.setdefault(identity, []).append(row)
        self.rows = [latest_fact(group) for group in groups.values()]
        self.read = []

    def _start(self, r):
        if r['key'] == 'incorporation_date':
            return date.min  # incorporation_date always holds from formation
        if r['from'] == 'formation':
            return self.inc or date.min
        return d(r['from'])

    def standing(self, key, at):
        best = None
        for r in self.rows:
            if r['key'] == key and 'period' not in r:
                s = self._start(r)
                if s <= at and (best is None or s >= best[0]):
                    best = (s, r['value'], r)
        if best:
            self.read.append(best[2])
        return best[1] if best else None

    def series(self, key):
        rows = [r for r in self.rows if r['key'] == key and 'period' not in r]
        self.read.extend(rows)
        return sorted((self._start(r), r['value']) for r in rows)

    def per_period(self, key, label, alias=None):
        """A calendar year and the same-span financial year are one period; latest recorded wins."""
        hits = [r for r in self.rows if r['key'] == key and r.get('period') in {label, alias} - {None}]
        if not hits:
            return None
        r = latest_fact(hits)
        self.read.append(r)
        return r['value']


COMPARE = {'=': eq, '!=': ne, '<': lt, '<=': le, '>': gt, '>=': ge}


def decimal_value(text):
    try:
        value = Decimal(text)
    except (InvalidOperation, ValueError):
        raise ValueError(f'invalid number: {text}') from None
    if not value.is_finite():
        raise ValueError(f'non-finite number: {text}')
    return value


def comparison(part, types):
    """Parse one G17-04 comparison using the key's declared type."""
    match = re.fullmatch(r'([a-z][a-z0-9_]*)\s*(<=|>=|!=|=|<|>)\s*(.+)', part.strip())
    if not match:
        raise ValueError(f'malformed condition: {part}')
    key, op, value = match.groups()
    value = value.strip()
    if key not in types:
        raise ValueError(f'undefined key {key}')
    kind = types[key]
    # Older scenario files may declare a custom key's scope without its type.
    if kind is None:
        if re.fullmatch(r'\S+\s+[A-Z]{3}', value) and re.match(r'[+.-]?\d', value):
            kind = 'money'
        else:
            kind = 'number' if op not in ('=', '!=') else 'text'
    currency = None
    if kind == 'money':
        money = re.fullmatch(r'(\S+)\s+([A-Z]{3})', value)
        if not money:
            raise ValueError(f'money key {key} needs an amount and currency code')
        value, currency = money.groups()
    if kind in ('number', 'money'):
        value = decimal_value(value)
    elif op not in ('=', '!='):
        raise ValueError(f'{op} on non-numeric key {key}')
    return key, op, value, currency


def label_alias(label, facts):
    """G17-09: a calendar-year fact counts for a financial year covering the same span, and the reverse."""
    if label is None or fye_state(facts) != (12, 31):
        return None
    if re.fullmatch(r'FY\d{4}', label):
        return label[2:]
    if re.fullmatch(r'\d{4}', label):
        return 'FY' + label
    return None


def cond(expr, facts, item_end, ref_label, standing_only=False):
    """G17-04: false if any comparison is false; else None if a fact is missing; else true.
    Returns (result, missing keys)."""
    if expr == 'always':
        return True, []
    results, missing = [], []
    for part in expr.split(' AND '):
        try:
            k, op, v, cur = comparison(part, facts.types)
        except ValueError as error:
            raise Undecided(f'G17-04: {error}') from error
        scope = facts.scopes.get(k)
        if scope is None:
            raise Undecided(f'G17-09: key {k} has no scope')
        if scope == 'per-period':
            fv = None if standing_only or ref_label is None else facts.per_period(k, ref_label, label_alias(ref_label, facts))
        else:
            fv = facts.standing(k, item_end)
        if fv is not None:
            try:
                if cur:
                    num, fcur = fv.split()
                    fv = decimal_value(num) if fcur == cur else None
                elif isinstance(v, Decimal):
                    fv = decimal_value(fv)
            except ValueError as error:
                raise Undecided(f'G17-09: invalid fact for {k}: {fv}') from error
        if fv is None:
            results.append(None)
            missing.append(k)
            continue
        results.append(COMPARE[op](fv, v))
    if False in results:
        return False, []
    if None in results:
        return None, missing
    return True, []


# Periods and due dates (G17-01, G17-03, G17-09)

def fye_state(facts):
    """'change', 'missing' (none in force on the run date), or (month, day) (G17-09)."""
    values = {value for _, value in facts.series('financial_year_end')}
    if None in values:
        return 'missing'
    if len(values) > 1:
        return 'change'
    v = facts.standing('financial_year_end', facts.today)
    if v is None:
        return 'missing'
    m, dd = map(int, v.split('-'))
    return m, dd


def financial_years(facts, lo_year, hi_year):
    m, dd = fye_state(facts)
    out = []
    for y in range(lo_year - 1, hi_year + 1):
        end = ymd(y, m, dd)
        prev = ymd(y - 1, m, dd)
        out.append(('FY%d' % y, prev + timedelta(days=1), end))
    return out


def inc_date(facts):
    if facts.inc_row is not None:
        facts.read.append(facts.inc_row)
    return facts.inc


def month_offset(rule):
    months = rule.get('months')
    if type(months) is not int:
        raise Undecided('G17-03: month offset must be an integer')
    if rule['type'] == 'day_in_month_after_end' and months < 1:
        raise Undecided('G17-03: day_in_month_after_end needs a positive number of months')
    return months


def due_for(rule, label, start, end, facts, today):
    t = rule['type']
    if t == 'annual':
        m, dd = map(int, rule['md'].split('-'))
        return ymd(int(label), m, dd)
    if t == 'by_incorporation_half':
        inc = inc_date(facts)
        md = rule['first'] if inc.month <= 6 else rule['second']
        m, dd = map(int, md.split('-'))
        return ymd(int(label), m, dd)
    if t == 'anniversary':
        inc = inc_date(facts)
        return ymd(int(label), inc.month, inc.day)
    if t == 'anniversary_month_first':
        return date(int(label), inc_date(facts).month, 1)
    if t == 'offset_months':
        months = month_offset(rule)
        if (end + timedelta(days=1)).day == 1:  # G17-03: month-end to month-end
            return add_months(end + timedelta(days=1), months) - timedelta(days=1)
        return add_months(end, months)
    if t in ('monthly', 'day_in_month_after_end'):
        anchor = start if t == 'monthly' else end
        months = 1 if t == 'monthly' else month_offset(rule)
        target = add_months(anchor.replace(day=1), months)
        if 'day' in rule:
            if 'digit_key' in rule or 'calendar' in rule:
                raise Undecided(f'G17-03: {t} specifies both a fixed day and a digit calendar')
            day = rule['day']
        else:
            if not rule.get('digit_key') or not isinstance(rule.get('calendar'), dict):
                raise Undecided(f'G17-03: {t} needs a fixed day or a digit key and calendar')
            digit = facts.standing(rule['digit_key'], today)  # G17-09: read on the run date
            if str(digit) not in rule['calendar']:
                raise Undecided(f"G17-03: no calendar day for {rule['digit_key']} = {digit}")
            day = rule['calendar'][str(digit)]
        try:
            return target.replace(day=day)
        except (ValueError, TypeError) as error:
            raise Undecided(f'G17-03: invalid calendar day {day!r} for {target:%Y-%m}') from error
    if t == 'licence_expiry':
        return end
    raise Undecided(f'due-date rule type {t} not implemented')


NEEDS_INC = {'by_incorporation_half', 'anniversary', 'anniversary_month_first'}


def depends_on_fy(entry):
    return (entry['period_type'] == 'financial year' or entry.get('reads', 'own') == 'last_fy')


def range_start(sc, entry, facts, today):
    """G17-01: 24 months before scope_entry_date, or incorporation if later; after a lifted
    obligation exclusion, no earlier than 24 months before the lift (G17-10)."""
    se = facts.standing('scope_entry_date', today)
    lo = add_months(d(se) if se else today, -24)
    inc = inc_date(facts)
    if inc and inc > lo:
        lo = inc
    lift = sc['company'].get('lifted_obligations', {}).get(entry['id'])
    if lift and add_months(d(lift), -24) > lo:
        lo = add_months(d(lift), -24)
    return lo


def evidence_link(value):
    """A record URL can be checked offline for form. Its contents are verified during the records review."""
    if not isinstance(value, str):
        return False
    value = value.strip()
    if not value or any(char.isspace() for char in value):
        return False
    try:
        link = urlsplit(value)
        return link.scheme in ('https', 'http') and bool(link.hostname)
    except ValueError:
        return False


def support_gaps(row):
    missing = []
    if row['record_type'] in ('extension', 'handled') and not (row.get('detail') or '').strip():
        missing.append('detail')
    if not evidence_link(row.get('evidence_url')):
        missing.append('evidence_url')
    return missing


def ordinary_period(period_type, label):
    """Check an ordinary G17-02 period independently of the calculation window."""
    if period_type == 'event':
        return True  # The second pass resolves the exact event, including its sequence.
    if period_type in ('calendar year', 'financial year'):
        prefix = 'FY' if period_type == 'financial year' else ''
        return bool(re.fullmatch(prefix + r'[0-9]{4}', label) and int(label[-4:]) > 0)
    if period_type == 'month':
        return bool(re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])', label) and int(label[:4]) > 0)
    prefix = 'LY' if period_type == 'licence term' else 'AP'
    if not re.fullmatch(prefix + r'[0-9]{4}-[0-9]{2}-[0-9]{2}', label):
        return False
    try:
        end = d(label[2:])
        return prefix == 'LY' or end == ymd(end.year, *annual_period_end(period_type))
    except ValueError:
        return False


def period_form(period_type):
    if period_type.startswith('annual period ending '):
        return 'AP followed by YYYY-MM-DD ending ' + period_type.rsplit(' ', 1)[1]
    return {'calendar year': 'YYYY', 'financial year': 'FY followed by a four-digit year', 'month': 'YYYY-MM',
            'licence term': 'LY followed by YYYY-MM-DD', 'event': 'the label of an eligible event'}[period_type]


def handled_period(entry, period):
    if period == 'earlier_licence_terms':
        return entry['period_type'] == 'licence term'
    if period == 'first_financial_year':
        return entry['period_type'] == 'financial year'
    suffix = ' (first_financial_year)'
    return (entry.get('reads', 'own') != 'own' and period.endswith(suffix)
            and entry['period_type'] != 'event'
            and ordinary_period(entry['period_type'], period[:-len(suffix)]))


def supported_register(entry, register, today):
    """G17-02, G17-11 and G17-19: separate unsupported decisions from usable register rows."""
    accepted, issues = [], {}
    counts, valid_events = {}, set()
    event_positions = {}
    triggers = set(entry.get('trigger_events', []))
    for number, row in enumerate(register, 1):
        kind = row.get('record_type') or ''
        period = row.get('period')
        if period is None:
            period = ''
        invalid_period_type = not isinstance(period, str)
        if invalid_period_type:
            period = str(period)
        event_candidate = kind == 'event' or (kind not in RECORD_TYPES and not row.get('obligation_id'))
        relevant = row.get('obligation_id') == entry['id']
        if event_candidate:
            claimed = period.partition(' ')[2].split(' - ')[0]
            relevant = relevant or row.get('detail') in triggers or claimed in triggers
        if not relevant:
            continue
        if kind not in RECORD_TYPES:
            issues[number] = 'record_type (expected ' + ', '.join(RECORD_TYPES) + ')'
            continue
        missing = []
        if invalid_period_type:
            form = 'an applicable handled-item label' if kind == 'handled' else period_form(entry['period_type'])
            missing.append(f'period must be text (expected {form})')
        if kind in ('evidence', 'non_fulfilment', 'extension'):
            missing.extend(support_gaps(row))
            evidence_type = row.get('evidence_type')
            if ((kind == 'extension' and evidence_type not in (None, '', 'none')) or
                    (kind == 'evidence' and evidence_type not in POSITIVE) or
                    (kind == 'non_fulfilment' and evidence_type not in NEGATIVE)):
                missing.append('evidence_type')
        try:
            valid_date = d(row.get('date'))
        except (TypeError, ValueError):
            valid_date = None
        if not valid_date:
            missing.append('date')
        elif kind != 'extension' and valid_date > today:
            missing.append('date after calculation date')
        if kind in ('responsible_party', 'handled') and row.get('evidence_type') not in (None, '', 'none'):
            missing.append('evidence_type')
        if kind == 'responsible_party':
            if not (row.get('detail') or '').strip():
                missing.append('detail (responsible party)')
        if kind == 'event':
            if row.get('obligation_id'):
                missing.append('obligation_id must be blank')
            if row.get('evidence_type') not in (None, '', 'none'):
                missing.append('evidence_type')
            if row.get('detail') not in triggers:
                missing.append('event type disagrees with period')
            elif valid_date:
                base = f"{valid_date.isoformat()} {row['detail']}"
                occurrence = counts.get(base, 0) + 1
                expected = base if occurrence == 1 else f'{base} - {occurrence:02d}'
                if not missing:
                    # Older registers numbered even an otherwise sound event with a bad label.
                    # Preserve an explicitly stored later label without assigning the gap to anyone.
                    position = event_positions.get(base, 0) + 1
                    event_positions[base] = position
                    if position > occurrence and period == f'{base} - {position:02d}':
                        occurrence, expected = position, period
                if period != expected:
                    missing.append(f'period (expected {expected})')
        elif not period.strip():
            missing.append('period (expected a handled-item label)' if kind == 'handled'
                           else 'period (expected ' + period_form(entry['period_type']) + ')')
        elif kind == 'handled':
            if not invalid_period_type and not handled_period(entry, period):
                missing.append('period (expected an applicable first_financial_year, '
                               '<period> (first_financial_year) or earlier_licence_terms label)')
        elif not invalid_period_type and not ordinary_period(entry['period_type'], period):
            missing.append('period (expected ' + period_form(entry['period_type']) + ')')
        if missing:
            issues[number] = ', '.join(missing)
        else:
            accepted.append((number, row))
            if kind == 'event':
                counts[base] = occurrence
                valid_events.add(period)
    result = []
    for number, row in accepted:
        if entry['period_type'] == 'event' and row['record_type'] != 'event' and row['period'] not in valid_events:
            issues[number] = 'period has no eligible event'
        else:
            result.append(row)
    diagnostics = []
    for number, reason in sorted(issues.items()):
        row = register[number - 1]
        kind = row.get('record_type') or '[no record type]'
        label = row.get('period')
        if label is None or label == '':
            label = '[no period]'
        diagnostics.append(f"row {number}, {entry['id']} {label} "
                           f"({kind}): {reason}")
    return result, diagnostics


def extension_dates(entry, register):
    """Latest authority-granted or general extension per period (G17-03, G17-12)."""
    dates = {label: d(value) for label, value in entry.get('general_extensions', {}).items()}
    for row in register:
        if row['record_type'] == 'extension' and row['obligation_id'] == entry['id']:
            label, value = row['period'], d(row['date'])
            dates[label] = max(value, dates.get(label, value))
    return dates


def candidate_years(entry, extensions, lo, today):
    """Cover offsets of the base and every variant, plus periods moved by extensions."""
    rules = [entry['due'], *(v['due'] for v in entry.get('variants', []) if 'due' in v)]
    offsets = [0]
    for rule in rules:
        if rule.get('type') in ('offset_months', 'day_in_month_after_end'):
            offsets.append(month_offset(rule))
    first = max(2, lo.year - (max(offsets) + 11) // 12 - 1)
    last = min(9998, today.year + (-min(offsets) + 11) // 12 + 2)
    years = set(range(first, last + 1))
    for label in extensions:
        match = re.fullmatch(r'(?:FY|AP|LY)?(\d{4})(?:-\d{2}(?:-\d{2})?)?', label)
        if match:
            year = int(match[1])
            if 2 <= year <= 9997:
                years.update((year, year + 1))  # also the first unextended cycle after a run of extensions
    return sorted(years)


def items(entry, facts, register, today, lo, extensions=None):
    """Yield (label, start, end, due), or (label, None, None, named) for a single Unknown item (G17-09)."""
    if extensions is None:
        extensions = extension_dates(entry, register)
    ptype, rule = entry['period_type'], entry['due']
    inc = inc_date(facts)
    if ptype == 'event':
        for r in register:
            if r['record_type'] == 'event' and r['detail'] in entry['trigger_events']:
                ev = d(r['date'])
                label = r['period']  # already checked against the event date, type and sequence
                effective = applicable_rule(entry, facts, label, ev) if entry.get('variants') else rule
                yield label, ev, ev, ev + timedelta(days=effective['days'])
        return
    causes = []
    if facts.inc_row and facts.inc_row.get('_conflict'):
        causes.append('incorporation_date')
    if any(row.get('_conflict') and row['key'] == 'scope_entry_date' for row in facts.read):
        causes.append('scope_entry_date')
    if depends_on_fy(entry):
        st = fye_state(facts)
        if st == 'change':
            causes.append('change_of_financial_year_end')
        elif st == 'missing':
            causes.append('financial_year_end')
    if entry.get('assumes'):
        v = facts.standing(entry['assumes'], today)
        if v is None:
            causes.append(entry['assumes'])
        elif v == 'no':
            causes.append('other_year_end')
    # A variant that supplies its own due rule can have different prerequisites.
    variable_due = entry.get('reads', 'own') == 'own' and any('due' in v for v in entry.get('variants', []))
    if not variable_due:
        causes.extend(missing_due_facts(rule, facts, today))
    recs = facts.series('licence_expiry') if ptype == 'licence term' else []
    if ptype == 'licence term' and (not recs or any(value is None for _, value in recs)):
        causes.append('licence_expiry')
    if causes:
        yield causes[0], None, None, causes
        return
    gaps = {}
    singles = []
    years = candidate_years(entry, extensions, lo, today)
    if ptype == 'calendar year':
        cands = [(str(y), date(y, 1, 1), date(y, 12, 31)) for y in years]
    elif ptype == 'financial year' or ptype.startswith('annual period ending '):
        fiscal = ptype == 'financial year'
        month, day = fye_state(facts) if fiscal else annual_period_end(ptype)
        cands = []
        for year in years:
            end = ymd(year, month, day)
            start = ymd(year - 1, month, day) + timedelta(days=1)
            cands.append((f'FY{year}' if fiscal else 'AP' + end.isoformat(), start, end))
    elif ptype == 'month':
        cands = []
        for year in years:
            for month in range(1, 13):
                start = date(year, month, 1)
                cands.append((start.strftime('%Y-%m'), start, add_months(start, 1) - timedelta(days=1)))
    elif ptype == 'licence term':
        first_issued = facts.standing('licence_first_issued', today)
        if recs[0][0] > lo and d(first_issued) != recs[0][0]:
            singles.append('earlier_licence_terms')
        for (s0, v0), nxt in zip(recs, recs[1:] + [None]):
            if (nxt is None and d(v0) < today) or (nxt is not None and nxt[0] != d(v0) + timedelta(days=1)):
                gaps['LY' + v0] = 'licence_expiry after LY' + v0  # listed right after the term it follows
        cands = [('LY' + v, s0, d(v)) for s0, v in recs]
    for label in singles:
        yield label, None, recs[0][0] - timedelta(days=1), [label]
    selected = []
    next_due = None
    for label, start, end in cands:
        if inc and end < inc:
            continue
        read_start = len(facts.read)
        effective = applicable_rule(entry, facts, label, end) if variable_due else rule
        kind = effective['type']
        # A lower bound suffices to skip later candidates. End-based rules cannot
        # fall before the first of their target month; yearly fixed dates stay in their year.
        earliest = start
        if kind in ('offset_months', 'day_in_month_after_end'):
            earliest = add_months(end.replace(day=1), effective['months'])
        if next_due is not None and earliest > next_due:
            del facts.read[read_start:]
            continue
        if ptype == 'calendar year' and kind in NEEDS_INC | {'annual'} and end.year < lo.year and label not in extensions:
            del facts.read[read_start:]
            continue
        missing = missing_due_facts(effective, facts, today) if variable_due else []
        if missing:  # G17-09 rows 3 and 4 stand for the whole entry.
            yield missing[0], None, None, missing
            return
        if kind in ('anniversary', 'anniversary_month_first') and end.year <= inc.year:
            continue  # G17-03: anniversary rules start at the first anniversary
        due = due_for(effective, label, start, end, facts, today)
        effective_due = max(due, extensions.get(label, due))
        if effective_due >= max(today, lo):
            next_due = min(next_due, effective_due) if next_due is not None else effective_due
        rows = []
        if effective_due >= lo:
            if ptype == 'financial year' and inc and start < inc <= end:
                rows.append(('first_financial_year', None, end, ['first_financial_year']))
            elif irregular_reference(entry, facts, label, due, inc):
                rows.append((label + ' (first_financial_year)', None, end, ['first_financial_year']))
            else:
                rows.append((label, start, end, due))  # reference and applicability use the original date
        if label in gaps:
            rows.append((gaps[label], None, end + timedelta(days=1), [gaps[label]]))
        if rows:
            selected.append((effective_due, rows, facts.read[read_start:]))
        del facts.read[read_start:]
    for effective_due, rows, reads in selected:
        if next_due is None or effective_due <= next_due:
            facts.read.extend(reads)
            yield from rows


def missing_due_facts(rule, facts, today):
    if rule['type'] in NEEDS_INC and facts.inc is None:
        return ['incorporation_date']
    if rule['type'] in ('monthly', 'day_in_month_after_end') and 'digit_key' in rule and facts.standing(rule['digit_key'], today) is None:
        return [rule['digit_key']]
    return []


def variant_results(entry, facts, end, label):
    results = [(v, cond(v['condition'], facts, end, label)) for v in entry['variants']]
    matched = [v for v, result in results if result[0] is True]
    if len(matched) > 1:
        names = ', '.join(sorted(v['id'] for v in matched))
        raise Undecided(f"G17-05: overlapping variants for {entry['id']}: {names}")
    return matched, results


def applicable_rule(entry, facts, label, end):
    """G17-05: choose an own-period variant before testing or calculating its due rule."""
    if cond(entry['condition'], facts, end, label)[0] is True:
        hits, _ = variant_results(entry, facts, end, label)
        if hits:
            return hits[0].get('due', entry['due'])
    return entry['due']


def irregular_reference(entry, facts, label, due, inc):
    """G17-09: the reference period is the irregular year of incorporation or ends before incorporation."""
    if not inc or entry.get('reads', 'own') == 'own':
        return False
    before = [f for f in financial_years(facts, due.year - 3, due.year) if f[2] < due]
    if not before:
        return True
    _, rs, re_ = before[-1]
    return re_ < inc or (rs < inc <= re_)


def reference_label(entry, facts, label, due):
    """G17-03: own period, or the last financial year ending before the due date, before any extension."""
    if entry.get('reads', 'own') == 'own':
        return label
    before = [f for f in financial_years(facts, due.year - 3, due.year) if f[2] < due]
    return before[-1][0] if before else None


# Status (G17-11, G17-12)

def judge(entry, facts, register, label, start, end, due, today, extensions=None):
    if extensions is None:
        extensions = extension_dates(entry, register)
    rows = [r for r in register if r['obligation_id'] == entry['id'] and r['period'] == label]
    flags, named = [], []
    ref = reference_label(entry, facts, label, due)
    c, miss = cond(entry['condition'], facts, end, ref)
    variant, lead = None, entry['lead_days']
    if c and entry.get('variants'):
        hits, res = variant_results(entry, facts, end, ref)
        if hits:
            variant = hits[0]
            lead = variant.get('lead_days', lead)
            if 'due' in variant and entry.get('reads', 'own') != 'own':
                raise Undecided('G17-05: variant due-date rule on an entry reading the last financial year')
        elif any(x[0] is None for _, x in res):
            c, miss = None, sorted({k for _, x in res for k in x[1]})
        else:
            c = False
    eff = max(due, extensions.get(label, due))
    if label in extensions and extensions[label] >= due and today <= eff:
        flags.append('Extended')
    recs = []
    for r in rows:
        et = r.get('evidence_type')
        if r['record_type'] == 'evidence' and et in POSITIVE:
            lists = variant.get('certificates', entry.get('certificates')) if variant else entry.get('certificates')
            if et == 'certificate' and (not lists or d(r['date']) < eff):
                continue  # G17-11: covers obligations due on or before its issue date, extended date applying
            recs.append((RANK[et], '+', r))
        elif r['record_type'] == 'non_fulfilment' and et in NEGATIVE:
            recs.append((RANK[et], '-', r))
    outcome, dec = None, []
    if recs:
        top = min(x[0] for x in recs)
        dec = [x for x in recs if x[0] == top]
        signs = {x[1] for x in dec}
        outcome = 'conflict' if len(signs) > 1 else signs.pop()
    if outcome in ('-', 'conflict') and any(x[1] == '+' for x in recs):
        flags.append('Contradicted')
    if outcome == '+':
        if any(x[2]['evidence_type'] == 'certificate' for x in dec):
            st = 'Fulfilled'
            flags.append('Timing unproven')
        else:
            st = 'Fulfilled' if min(d(x[2]['date']) for x in dec) <= eff else 'Fulfilled late'
    elif outcome == 'conflict':
        st, named = 'Unknown', ['conflict'] + (miss if c is None else [])
    elif c is False:
        st = 'Not applicable'
    elif c is None:
        st, named = 'Unknown', miss
    elif outcome == '-' and today > eff:
        st = 'Overdue'
    elif today > eff:
        st = 'Unknown'
    elif today >= eff - timedelta(days=lead):
        st = 'Due'
    else:
        st = 'Upcoming'
    return st, flags, variant and variant['id'], named, eff


# Responsible party (G17-15)

def label_end(label, facts):
    if re.fullmatch(r'\d{4}', label):
        return date(int(label), 12, 31)
    if re.fullmatch(r'\d{4}-\d\d', label):
        year, month = map(int, label.split('-'))
        return date(year, month, monthrange(year, month)[1])
    if label.startswith('LY') or label.startswith('AP'):
        return d(label[2:])
    if re.fullmatch(r'FY\d{4}', label):
        st = fye_state(facts)
        if isinstance(st, tuple):
            return ymd(int(label[2:]), *st)
        raise Undecided('G17-02: FY label without one financial year end')
    if re.fullmatch(r'\d{4}-\d\d-\d\d \S+', label):
        return d(label[:10])
    raise Undecided(f'G17-02: unrecognised period label {label}')


def party_at_due(entry, facts, due, today):
    """G17-15: the registered agent or accountant at the due date, shown where it differs."""
    key = {'registry': 'registered_agent', 'tax and accounting': 'accountant'}[entry['role']]
    now, then = facts.standing(key, today), facts.standing(key, due)
    return then if then and then != now else None


def party(entry, facts, register, label, end, today, missing, event_order):
    if missing:
        return 'owner', []
    current = (end, event_order.get(label, 0))
    eligible = []
    for row in register:
        if row['obligation_id'] != entry['id'] or row['record_type'] != 'responsible_party':
            continue
        period = row['period']
        if period in event_order:
            start = (d(period[:10]), event_order[period])
        else:
            start = (label_end(period, facts), 0)
        if start <= current:
            eligible.append(((start, d(row['date'])), row))
    if eligible:
        latest = max(key for key, _ in eligible)
        tied = [row for key, row in eligible if key == latest]
        parties = {row['detail'] for row in tied}
        if len(parties) > 1 and all(row.get('recorded_utc') for row in tied):
            try:
                stamped = [(recorded_order(row), row['detail']) for row in tied]
                last = max(stamp for stamp, _ in stamped)
                parties = {name for stamp, name in stamped if stamp == last}
            except Undecided:
                pass  # A conflicting assignment with no usable instant needs the owner.
        if len(parties) == 1:
            return parties.pop(), []
        return 'owner', ['conflicting responsible_party assignments']
    key = {'registry': 'registered_agent', 'tax and accounting': 'accountant'}[entry['role']]
    v = facts.standing(key, today)
    return (v, []) if v else ('owner', [key])


# Notifications (G17-16): every run lists in full

def notify(entry, got):
    """G17-16: open items by party; consecutive alike items of the entry listed as one range."""
    runs = []
    ordered = got.items()
    if entry['period_type'] == 'event':
        # Stable sorting preserves the register order of events on the same date.
        ordered = sorted(ordered, key=lambda item: item[0][:10])
    for l, i in ordered:
        key = (i['status'], tuple(i.get('flags', [])), tuple(i.get('named', [])), i['_party'],
               i.get('variant'), i.get('_party_at_due'))
        if runs and runs[-1][0] == key:
            runs[-1][1].append(l)
        else:
            runs.append((key, [l]))
    listed = {}
    for (st, _, _, pty, _, _), labels in runs:
        if st in ('Due', 'Unknown', 'Overdue'):
            listed.setdefault(pty, []).append(labels[0] if len(labels) == 1 else '%s to %s (%d)' % (labels[0], labels[-1], len(labels)))
    stale = [entry['id']] if any('Stale' in i.get('flags', []) for i in got.values()) else []
    return {'listed': listed, 'stale_entries': stale}


def evaluate(sc):
    today = d(sc['today'])
    co, entry = sc['company'], sc['entry']
    if co.get('excluded') or entry['id'] in co.get('excluded_obligations', []):
        return {}, None
    try:
        validate_status(entry.get('status'))
    except ValueError as error:
        raise Undecided(f"{entry['id']}: {error}") from error
    if entry['status'] == 'Unverified':
        return {}, None
    coverage = sc.get('coverage', {entry['jurisdiction']: [entry['jurisdiction']]})
    if co['jurisdiction'] not in coverage.get(entry['jurisdiction'], []):
        return {}, None
    try:
        verified = verification_date(entry.get('verified'))
        validate_period(entry['period_type'], entry['condition'])
        if entry['period_type'] == 'event':
            validate_triggers(entry.get('trigger_events'), sc.get('event_types'))
    except ValueError as error:
        raise Undecided(f"{entry['id']}: {error}") from error
    facts = Facts(sc.get('facts', []), key_scopes(sc.get('fact_scopes')), today)
    facts.types = dict.fromkeys(facts.scopes)
    facts.types.update(key_types(sc.get('fact_types')))
    register, register_issues = supported_register(entry, sc.get('register', []), today)
    lo = range_start(sc, entry, facts, today)
    stale = verified < add_months(today, -12)
    out = {}
    extensions = extension_dates(entry, register)
    periods = items(entry, facts, register, today, lo, extensions)
    event_order = {}
    if entry['period_type'] == 'event':
        periods = list(periods)
        event_order = {period[0]: index for index, period in enumerate(periods)}
    for label, s, e, due in periods:
        if s is None:
            if e is not None:
                dates = [e]
            else:  # an item for the whole entry: every date from the range start to the run's date
                dates = sorted({lo, today} | {facts._start(r) for r in facts.rows
                                              if 'period' not in r and lo < facts._start(r) <= today})
            if all(cond(entry['condition'], facts, x, None, standing_only=True)[0] is False for x in dates):
                continue  # G17-09: condition false on standing facts on the dates the item stands for
            handled = label in HANDLEABLE or label.endswith(' (first_financial_year)')
            closures = [r for r in register if handled and r['obligation_id'] == entry['id']
                        and r['record_type'] == 'handled' and r['period'] == label]
            gaps = [support_gaps(row) for row in closures]
            accepted = [] in gaps
            named = list(due)
            if gaps and not accepted:
                named += ['incomplete handled row: ' + ', '.join(fields) for fields in sorted(set(map(tuple, gaps)))]
            item = {'status': 'Handled' if accepted else 'Unknown', 'named': named, '_party': 'owner'}  # G17-12, G17-15
        else:
            st, flags, variant, named, eff = judge(entry, facts, register, label, s, e, due, today, extensions)
            pty, pmiss = party(entry, facts, register, label, e, today, st == 'Unknown' and named and named != ['conflict'], event_order)
            item = {'status': st, '_party': pty}
            pad = party_at_due(entry, facts, eff, today)  # G17-15: at the effective due date
            if pad:
                item['_party_at_due'] = pad
            if flags:
                item['flags'] = sorted(flags)
            if variant:
                item['variant'] = variant
            if named or pmiss:
                item['named'] = named + pmiss
        if stale:
            item['flags'] = sorted(item.get('flags', []) + ['Stale'])
        out[label] = item
    note = notify(entry, out)
    conflicts = sorted({row['key'] for row in facts.read if row.get('_conflict')})
    if conflicts:
        note['fact_conflicts'] = conflicts
    if register_issues:
        note['register_issues'] = register_issues
    note['unconfirmed'] = sorted({'%s %s %s' % (r['key'], r['value'], r.get('from', r.get('period')))
                                  for r in facts.read if r.get('rests_on', '').startswith('Unconfirmed:')})
    for i in out.values():
        p = i.pop('_party')
        pad = i.pop('_party_at_due', None)
        if sc.get('check_party'):
            i['party'] = p
            if pad:
                i['party_at_due'] = pad
    return out, note


def compare(exp, got, note):
    if 'items' in exp and sorted(got) != sorted(exp['items']):
        return f'items {sorted(got)} != {sorted(exp["items"])}'
    if 'count' in exp and len(got) != exp['count']:
        return f'count {len(got)} != {exp["count"]}'
    for label, want in exp.get('periods', {}).items():
        have = got.get(label)
        if have is None:
            return f'no item for {label}; items {sorted(got)}'
        for k, v in want.items():
            if have.get(k, [] if k in ('flags', 'named') else None) != v:
                return f'{label} {k}: {have.get(k)} != {v}'
    if 'notify' in exp:
        for k, v in exp['notify'].items():
            if (note or {}).get(k) != v:
                return f'notify {k}: {(note or {}).get(k)} != {v}'
    return None


def run(path):
    scs = json.load(open(path, encoding='utf-8'))
    passed, failed, undecided = 0, [], []
    seen = set()
    for sc in scs:
        if sc['id'] in seen:
            failed.append((sc['id'], 'duplicate scenario ID'))
            continue
        seen.add(sc['id'])
        try:
            got, note = evaluate(sc)
        except Undecided as u:
            if sc['expect'] == {'diagnostic': str(u)}:
                passed += 1
            else:
                (undecided if sc['expect'] == 'undecided' else failed).append((sc['id'], str(u)))
            continue
        if sc['expect'] == 'undecided':
            failed.append((sc['id'], f'expected undecided, got {got}'))
            continue
        if 'diagnostic' in sc['expect']:
            failed.append((sc['id'], f"expected diagnostic: {sc['expect']['diagnostic']}"))
            continue
        err = compare(sc['expect'], got, note)
        if err:
            failed.append((sc['id'], err))
        else:
            passed += 1
    return passed, failed, undecided


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'tests', 'G17 Scenarios.json')
    p, f, u = run(path)
    print(f'G17 scenarios: {p} passed, {len(f)} failed, {len(u)} undecided')
    for i, m in f:
        print(f'FAIL {i}: {m}')
    for i, m in u:
        print(f'UNDECIDED {i}: {m}')
    sys.exit(1 if f or u else 0)
