#!/usr/bin/env python3
"""Validate a Sagelines core and, optionally, an environment configuration.

Usage: python3 check.py <core dir> [<env config dir>]
Checks release-marker agreement (G00-18, G00-35), module headers, the module register (G00-25), identifier sequences, Retired identifiers tables (G00-23),
duplicate and retired identifiers, conformance checks that cite rules, the word exception in active text,
ENV-03 organization row widths and required identity and role fields, ENV-09 account separation (G00-44), unresolved citations, Depends on headers (G00-30), obligations catalogue columns, full identifiers, required fields, lead times, conditions and variants (G17-03 to G17-05), defined terms (core/schemas/Defined Terms.csv), horizontal rules and YAML front matter, including in core/prompts, and core/ membership against README.md's Supporting files list. Exit code 1 on problems.
"""
import csv, glob, os, re, sys
from urllib.parse import urlparse, parse_qs
from fractions import Fraction
from math import floor
from build_bundle import core_release, environment_release, part_revision
from policy_model import validate as validate_policies, active_text
from calendar_eval import COMPARE, comparison, validate_period, validate_status, validate_triggers, verification_date, decimal_value

HR = re.compile(r'^\s*([-*_])\s*(\1\s*){2,}$')
CITE = re.compile(r'\bG\d\d-\d\d\b')


def module_header(text, filename, problems):
    """Read the ordered header list between the module title and Scope (G00-30)."""
    intro = re.split(r'^## ', text, maxsplit=1, flags=re.M)[0]
    lines = [line for line in intro.splitlines() if line.strip()]
    fields = {}
    names = []
    if not lines or not re.fullmatch(r'# \S.*', lines[0]):
        problems.append(f'{filename}: missing module title (G00-30)')
    for line in lines[1:]:
        match = re.fullmatch(r'- ([^:]+): (.+)', line)
        if not match or not match[2].strip():
            problems.append(f'{filename}: malformed introductory header line (G00-30)')
            continue
        key, value = match.groups()
        names.append(key)
        fields[key] = value.strip()
    expected = ['Module', 'Concern', 'Applies to', 'Set', 'Last changed', 'Depends on']
    if filename == 'CHANGELOG.md':
        expected.remove('Applies to')
        if fields.get('Module') != 'G99' or fields.get('Depends on') != 'G00':
            problems.append(f'{filename}: G99 requires Module G99 and Depends on G00')
    if fields.get('Module') == 'G00' and fields.get('Depends on') != 'none':
        problems.append(f'{filename}: G00 Depends on must be none (G00-30)')
    if names != expected:
        problems.append(f'{filename}: introductory header requires {", ".join(expected)} in order (G00-30)')
    if fields.get('Set') != 'Sagelines':
        problems.append(f'{filename}: Set must be Sagelines')
    first_section = re.search(r'^## (.+)$', text, re.M)
    if not first_section or first_section[1] != 'Scope':
        problems.append(f'{filename}: Scope must follow the introductory header (G00-30)')
    return fields


def split_retired(t):
    """Return the text before the Retired identifiers table and its rows (G00-23)."""
    if '## Retired identifiers' not in t:
        return t, []
    head, tail = t.split('## Retired identifiers', 1)
    rows = re.findall(r'^\| (G\d\d-\d\d) \| (.*) \|$', tail, re.M)
    bad = [l for l in tail.splitlines() if l.strip() and l.strip() not in ('| Identifier | Successor |', '|---|---|')
           and not re.match(r'^\| G\d\d-\d\d \| .* \|$', l)]
    if bad:
        rows.append(('MALFORMED', bad[0]))
    return head, rows


ALLOWED_EXCEPTION = re.compile(r'(completed with exceptions|specified exceptions|accepted exception|outstanding exceptions|audit exceptions|the word exception)', re.I)


def org_types(core):
    t = open(os.path.join(core, 'modules', '00 Constitution.md'), encoding='utf-8').read()
    global LEGAL_TYPES
    LEGAL_TYPES = set()
    if '**G00-42**' not in t or '**G00-43**' not in t:
        return set()
    sec = t.split('**G00-42**', 1)[1].split('**G00-43**', 1)[0]
    rows = re.findall(r'^\| ([a-z][a-z ]*?) \| (yes|no) \|', sec, re.M)
    LEGAL_TYPES = {ty for ty, lp in rows if lp == 'yes'}
    return {ty for ty, lp in rows}


def main(core, env=None):
    global ORG_TYPES
    ORG_TYPES = org_types(core)
    problems, ids, retired, refs = [], {}, set(), []
    notes = []
    byprefix, foreign = {}, []
    files = sorted(glob.glob(os.path.join(core, 'modules', '*.md'))) + [os.path.join(core, 'CHANGELOG.md')]
    headers = {}
    for f in files:
        n = os.path.relpath(f, core)
        if not os.path.isfile(f):
            problems.append(f'{n}: missing module file')
            continue
        t = open(f, encoding='utf-8').read()
        try:
            part_revision(t, 'Last changed', '', n)
        except ValueError as error:
            problems.append(str(error))
        if n == 'CHANGELOG.md':
            try:
                with open(os.path.join(core, 'README.md'), encoding='utf-8') as source:
                    core_release(source.read(), t)
            except (FileNotFoundError, ValueError) as error:
                problems.append(str(error))
        for i, line in enumerate(t.splitlines(), 1):
            if HR.match(line):
                problems.append(f'{n}:{i} horizontal rule')
        if t.startswith('---'):
            problems.append(f'{n}: YAML front matter')
        fields = module_header(t, n, problems)
        module = fields.get('Module', '')
        if not re.fullmatch(r'G\d\d', module):
            problems.append(f'{n}: missing or invalid Module header')
            continue
        headers[os.path.basename(f)] = module
        if '## Conformance checks' not in t:
            problems.append(f'{n}: missing Conformance checks')
        if module != 'G99' and 'Applies to' in fields:
            av = fields['Applies to']
            tm = re.fullmatch(r'organization of type (.+)', av)
            if tm:
                for ty in [x.strip() for x in tm.group(1).split(',')]:
                    if ty not in ORG_TYPES:
                        problems.append(f'{n}: Applies to names unknown organization type {ty!r} (G00-42)')
            elif av not in ('all roots', 'organization', 'personal'):
                problems.append(f'{n}: Applies to value {av!r} not allowed (G00-43)')
            if module == 'G00' and av != 'all roots':
                problems.append(f'{n}: G00 applies to all roots (G00-43)')
        head, rrows = split_retired(t)
        defs = re.findall(r'^\*\*(G\d\d-\d\d)\*\*(.*)$', head, re.M)
        me0 = module
        if rrows and re.search(r'^## ', t.split('## Retired identifiers', 1)[1], re.M):
            problems.append(f'{n}: Retired identifiers must be the last section (G00-30)')
        for x, rest in defs:
            if x[:3] != me0 and me0 != 'G99':
                problems.append(f'{n}: {x} is defined outside its module {x[:3]}')
            if x in ids:
                problems.append('duplicate ' + x)
            ids[x] = n
            byprefix.setdefault(x[:3], []).append(x)
            if rest.strip().startswith('Retired'):
                problems.append(f'{n}: {x} is a retired stub in place; list it in the Retired identifiers table (G00-23)')
        for x, note in rrows:
            if x == 'MALFORMED':
                problems.append(f'{n}: malformed Retired identifiers line: {note}')
                continue
            if x[:3] != me0:
                foreign.append((n, x))
            if not note.strip() or note.strip().startswith('#'):
                problems.append(f'{n}: retired {x} has no successor note')
            if x in ids:
                problems.append('duplicate ' + x)
            ids[x] = n
            retired.add(x)
            byprefix.setdefault(x[:3], []).append(x)
            refs += [(n + ' retired table', r) for r in CITE.findall(note)]
        if not n.endswith('CHANGELOG.md'):
            me = module
            if me != 'G00' and '## Conformance checks' in head:
                cc = head.split('## Conformance checks', 1)[1]
                for x, rest in re.findall(r'^\*\*(G\d\d-\d\d)\*\*(.*)$', cc, re.M):
                    if not CITE.search(rest):
                        problems.append(f'{n}: conformance check {x} cites no rule')
            if me != 'G00' and 'Depends on' in fields:
                listed = re.findall(r'G\d\d', fields['Depends on'])
                scope = head.split('## Scope', 1)[-1] + '\n'.join(note for _, note in rrows)
                want = sorted(set(re.findall(r'\b(G\d\d)(?:-\d\d)?\b', scope)) - {me, 'G99'} | {'G00'})
                if listed != want:
                    problems.append(f'{n}: Depends on should be {", ".join(want) or "none"}')
            body = re.sub(r'^\*\*(G\d\d-\d\d)\*\*', '', head, flags=re.M)
            refs += [(n, r) for r in CITE.findall(body)]
            for i, line in enumerate(head.splitlines(), 1):
                if re.search(r'\bexceptions?\b', line, re.I) and not ALLOWED_EXCEPTION.search(line):
                    problems.append(f'{n}:{i} the word exception in active text')
    for p, xs in byprefix.items():
        nums = sorted(int(x[-2:]) for x in xs)
        if nums != list(range(1, len(nums) + 1)):
            problems.append(f'{p}: identifier gap or duplicate in {nums}')
    g00 = os.path.join(core, 'modules', '00 Constitution.md')
    if os.path.exists(g00):
        reg = re.findall(r'^\| (G\d\d) \| ([^|]+?) \|$', open(g00, encoding='utf-8').read(), re.M)
        listed = {fn: mid for mid, fn in reg}
        for fn, mid in listed.items():
            if mid == 'G99':
                if not os.path.exists(os.path.join(core, fn)):
                    problems.append(f'G00-25: {fn} not found')
            elif headers.get(fn) != mid:
                problems.append(f'G00-25: {mid} {fn} does not match a module file and its Module header')
        for fn, mid in headers.items():
            if fn not in listed and mid != 'G99':
                problems.append(f'G00-25: module file {fn} ({mid}) is not in the register')
        live = set(listed.values())
        succ = dict(re.findall(r'(G\d\d) is retired; its identifiers are listed in (G\d\d)', open(g00, encoding='utf-8').read()))
        for n, x in foreign:
            if x[:3] in live:
                problems.append(f'{n}: retired {x} belongs in the table of its own module {x[:3]}')
            elif headers.get(os.path.basename(n)) != succ.get(x[:3]):
                problems.append(f'{n}: retired {x} belongs in the table of {succ.get(x[:3], "the successor named in G00-25")}')
    readme = os.path.join(core, 'README.md')
    if os.path.exists(readme):
        refs += [('README.md', r) for r in CITE.findall(open(readme, encoding='utf-8').read())]
    prompts = sorted(glob.glob(os.path.join(core, 'prompts', '*.md')))
    for f in sorted(glob.glob(os.path.join(core, 'templates', '*')) + glob.glob(os.path.join(core, 'schemas', '*'))) + prompts:
        refs += [(os.path.relpath(f, core), r) for r in CITE.findall(open(f, encoding='utf-8').read())]
    for f in prompts:
        t = open(f, encoding='utf-8').read()
        for i, line in enumerate(t.splitlines(), 1):
            if HR.match(line):
                problems.append(f'{os.path.relpath(f, core)}:{i} horizontal rule')
        if t.startswith('---'):
            problems.append(f'{os.path.relpath(f, core)}: YAML front matter')
    for f in [readme] + sorted(glob.glob(os.path.join(core, 'templates', '*'))) + prompts + (sorted(glob.glob(os.path.join(env, '*.md'))) if env else []):
        if not os.path.exists(f) or os.path.basename(f) == 'ENVLOG.md':
            continue
        for i, line in enumerate(open(f, encoding='utf-8').read().splitlines(), 1):
            if re.search(r'\bexceptions?\b', line, re.I) and not ALLOWED_EXCEPTION.search(line):
                problems.append(f'{os.path.relpath(f, os.path.dirname(core))}:{i} the word exception in active text')
    if env:
        envids = {}
        for f in sorted(glob.glob(os.path.join(env, '*.md'))):
            n = 'env/' + os.path.basename(f)
            t = open(f, encoding='utf-8').read()
            if os.path.basename(f) in ('Policies.md', 'Roots.md'):
                try:
                    part_revision(t, 'Environment revision', 'E-', n)
                except ValueError as error:
                    problems.append(str(error))
            for i, line in enumerate(t.splitlines(), 1):
                if HR.match(line):
                    problems.append(f'{n}:{i} horizontal rule')
            definitions = '' if os.path.basename(f) == 'ENVLOG.md' else active_text(t)
            for x in re.findall(r'^\*\*(ENV-(?:[PL])?\d{2,})\*\*', definitions, re.M):
                if x in envids:
                    problems.append('duplicate ' + x)
                envids[x] = n
            if not os.path.basename(f).startswith('Root Addendum') and os.path.basename(f) != 'ENVLOG.md':
                refs += [(n, r) for r in CITE.findall(active_text(t))]
    if env:
        try:
            validate_policies(core, env)
        except (OSError, ValueError) as error:
            problems.append(f'Policies: {error}')
        envmd = os.path.join(env, 'Environment.md')
        missing_files = {name for name in ('Environment.md', 'Policies.md', 'Roots.md', 'ENVLOG.md')
                         if not os.path.isfile(os.path.join(env, name))}
        problems.extend(f'env/{name}: missing configuration file' for name in sorted(missing_files))
        if 'Environment.md' not in missing_files:
            et = open(envmd, encoding='utf-8').read()
            try:
                environment_release(env, et, notes)
            except ValueError as error:
                problems.append(str(error))
            for x in ('ENV-11', 'ENV-12', 'ENV-13'):  # G16-10, G17-10, G17-03: state an empty table, never omit it
                if f'**{x}**' not in et:
                    problems.append(f'env/Environment.md: {x} missing; keep it with an empty table when there are no entries')
            check_catalogue(core, env, problems)
            if not missing_files.intersection(('Policies.md', 'Roots.md')):
                check_register(env, problems)
    scen = os.path.join(core, 'tests', 'G17 Scenarios.json')
    if os.path.exists(scen):
        sys.path.insert(0, os.path.join(core, 'tools'))
        import calendar_eval
        p, f, u = calendar_eval.run(scen)
        problems += [f'G17 scenario {i} failed: {m}' for i, m in f]
        problems += [f'G17 scenario {i} undecided: {m}' for i, m in u]
    for path in sorted(glob.glob(os.path.join(core, 'schemas', '*.csv'))):
        with open(path, newline='', encoding='utf-8') as schema:
            reader = csv.reader(schema, strict=True)
            try:
                header = next(reader, [])
                if not header:
                    problems.append(f'{os.path.basename(path)}: missing CSV header')
                for row in reader:
                    if len(row) != len(header):
                        problems.append(f'{os.path.basename(path)}:{reader.line_num}: expected {len(header)} columns, found {len(row)}')
            except csv.Error as error:
                problems.append(f'{os.path.basename(path)}:{reader.line_num}: {error}')
    check_terms(core, problems)
    check_membership(core, problems)
    for n, r in refs:
        if r not in ids:
            problems.append(f'{n}: unresolved {r}')
        elif r in retired:
            problems.append(f'{n}: cites retired {r}')
    print(f'modules: {len(files)}; active rules {len(ids) - len(retired)}, retired {len(retired)}')
    for note in notes:
        print(note)
    print('\n'.join(problems) if problems else 'No problems')
    return 1 if problems else 0


def check_register(env, problems):
    """ENV-03: every governed organization has a type from G00-42."""
    t = open(os.path.join(env, 'Environment.md'), encoding='utf-8').read()
    if '**ENV-03**' not in t:
        problems.append('ENV-03: organization register not found')
        return
    prefix, _, section = t.partition('**ENV-03**')
    rows = []
    for number, line in enumerate(section.split('\n## ', 1)[0].splitlines(), prefix.count('\n') + 1):
        if line.startswith('|'):
            cells = [v.strip() for v in line.strip().removeprefix('|').removesuffix('|').split('|')]
            rows.append((number, cells))
    want = ['Tag', 'Type', 'Name', 'Jurisdiction', 'Holder', 'Role', 'Filing name']
    if not rows or rows[0][1] != want:
        problems.append('ENV-03: register columns must be ' + ', '.join(want) + ' (G10-01)')
        return
    seen = set()
    for number, r in rows[1:]:
        if len(r) != len(want):
            problems.append(f'ENV-03 line {number}: expected {len(want)} columns, found {len(r)} (G10-01)')
            continue
        if all(re.fullmatch(r':?-{3,}:?', cell) for cell in r):
            continue
        required = ('Tag', 'Type', 'Name', 'Role', 'Filing name')
        missing = [field for field, value in zip(want, r) if field in required and not value]
        if missing:
            problems.append(f'ENV-03 line {number}: missing {", ".join(missing)} (G10-01)')
        if r[0]:
            if r[0] in seen:
                problems.append(f'ENV-03 {r[0]}: duplicate tag (G10-01)')
            seen.add(r[0])
        if r[1] and r[1] not in ORG_TYPES:
            problems.append(f'ENV-03 {r[0]}: type {r[1]!r} not in G00-42')
        if r[1] in ORG_TYPES and r[1] not in LEGAL_TYPES and not r[4]:
            problems.append(f'ENV-03 {r[0]}: an organization without legal personality needs a holder (G10-01)')
        if r[1] in LEGAL_TYPES and r[4]:
            problems.append(f'ENV-03 {r[0]}: an organization with legal personality has no holder (G10-01)')
    rf = os.path.join(env, 'Roots.md')
    if not os.path.exists(rf):
        problems.append('Roots.md: root register not found (G02-08)')
        return
    rt = open(rf, encoding='utf-8').read()
    if '**ENV-09**' not in rt:
        problems.append('Roots.md: ENV-09 not found (G02-08)')
        return
    prefix, _, sec9 = rt.partition('**ENV-09**')
    rrows = []
    for number, line in enumerate(sec9.split('\n## ', 1)[0].splitlines(), prefix.count('\n') + 1):
        if line.startswith('|'):
            cells = [c.strip() for c in line.strip().removeprefix('|').removesuffix('|').split('|')]
            rrows.append((number, cells))
    want9 = ['Tag', 'Kind', 'Account', 'Guidelines folder', 'Root Guide', 'Personal.md']
    if not rrows or rrows[0][1] != want9:
        problems.append('ENV-09: columns must be ' + ', '.join(want9) + ' (G02-08)')
        return
    mappings = {}
    destinations = {}
    account_roots = {}
    # Limit: this catches only root locations registered in Roots.md, not links to other items inside a root.
    et = open(os.path.join(env, 'Environment.md'), encoding='utf-8').read() + open(os.path.join(env, 'Policies.md'), encoding='utf-8').read()
    for number, r in rrows[1:]:
        if len(r) == len(want9) and all(re.fullmatch(r':?-{3,}:?', c) for c in r):
            continue
        tag = r[0]
        where = f'ENV-09 line {number}' + (f' ({tag})' if tag else '')
        if len(r) != len(want9):
            problems.append(f'{where}: expected {len(want9)} columns, found {len(r)} (G02-08)')
            continue
        required = want9 if r[1] == 'personal' else want9[:-1]
        missing = [column for column, cell in zip(required, r) if not cell]
        if missing:
            problems.append(f'{where}: missing {", ".join(missing)} (G02-08)')
        if r[1] == 'organization' and tag and tag not in seen:
            problems.append(f'{where}: organization root not in the organization register (G00-41)')
        if r[1] and r[1] not in ('organization', 'personal'):
            problems.append(f'{where}: kind {r[1]!r} is not organization or personal (G00-41)')
        if tag:
            if tag in mappings:
                first_line, first = mappings[tag]
                changes = [name for name, a, b in zip(want9, first, r) if a != b]
                detail = 'conflicting mapping for ' + ', '.join(changes) if changes else 'duplicate mapping'
                problems.append(f'{where}: {detail}; first registered on line {first_line} (G02-08)')
                continue
            else:
                mappings[tag] = (number, r)
        kind, account = r[1], r[2]
        if '@' in account:
            account = account.casefold()
        if tag and account and kind in ('personal', 'organization'):
            account_roots.setdefault(account, {}).setdefault(kind, []).append(tag)
        for column, link in zip(want9[3:], r[3:]):
            if not link:
                continue
            parsed = urlparse(link.strip())
            match = re.search(r'/(?:folders|d)/([\w-]+)', parsed.path)
            item_id = match[1] if match else parse_qs(parsed.query).get('id', [''])[0]
            if parsed.hostname not in ('docs.google.com', 'drive.google.com') or not item_id:
                problems.append(f'{where}: invalid {column} Drive link (G02-08)')
                continue
            previous = destinations.setdefault(item_id, (tag, column))
            if previous != (tag, column):
                problems.append(f'{where}: {column} reuses destination of {previous[0]} ({previous[1]}) (G02-08)')
            if item_id in et:
                problems.append(f'Environment.md or Policies.md names a location of root {tag} (G00-45)')
    for roots in account_roots.values():
        if 'personal' in roots and 'organization' in roots:
            personal = ', '.join(sorted(roots['personal']))
            organizations = ', '.join(sorted(roots['organization']))
            problems.append(f'ENV-09: personal ({personal}) and organization ({organizations}) '
                            'roots share a registered Drive account (G00-44)')


def check_catalogue(core, env, problems):
    """G17-04, G17-05: conditions use defined keys; variants never overlap."""
    import csv, itertools
    kf = os.path.join(core, 'schemas', 'Company Fact Keys.csv')
    envf = os.path.join(env, 'Environment.md')
    if not (os.path.exists(kf) and os.path.exists(envf)):
        return
    keys = {}
    with open(kf, encoding='utf-8', newline='') as stream:
        for r in csv.DictReader(stream):
            keys[r['key']] = (r['type'], [v for v in r['values'].split('|') if v])
    with open(envf, encoding='utf-8') as stream:
        t = stream.read()
    if '**ENV-13**' not in t:
        return
    sec = t.split('**ENV-13**', 1)[1]
    # ENV-13 may state a common date and separate dates for named entries.
    opening = sec.split('\n|', 1)[0]
    table_date = re.search(r'(?:^|[.;\n])\s*Verified\s+([^\s,;]+)', opening, re.I)
    dates = {oid: raw.rstrip('.,;') for oid, raw in re.findall(
        r'\b(OB-[A-Z]+-\d+[a-z]?)\s+(?i:verified)\s+(\S+)', opening)}
    if table_date:
        dates[''] = table_date[1].rstrip('.')
    tables = []
    for block in re.findall(r'(?:^\|[^\n]*(?:\n|$))+', sec, re.M):
        table = [[cell.strip() for cell in line.strip().removeprefix('|').removesuffix('|').split('|')] for line in block.splitlines()]
        tables.append(table)
    rows = [row for table in tables for row in table]
    legal_forms = re.findall(r'^Legal forms \(G17-04\): (.+)\.$', sec, re.M)
    forms = [value.strip() for value in legal_forms[0].split(',')] if len(legal_forms) == 1 else []
    if not forms or not all(forms) or len(forms) != len(set(forms)):
        problems.append('ENV-13: supply one nonempty, unique list of legal_form values (G17-04)')
    keys['legal_form'] = ('category', forms)
    jkeys = {}
    for r in rows:
        if len(r) == 6 and re.fullmatch(r'[a-z][a-z0-9_]*', r[0]):
            if r[0] in keys:
                problems.append(f'ENV-13: jurisdiction key {r[0]} repeats a defined fact key')
                continue
            keys[r[0]] = (r[2], [v.strip() for v in r[4].split(',') if v.strip()])
            jkeys[r[0]] = r[1]
            if r[3] not in ('standing', 'per-period'):
                problems.append(f'ENV-13 key {r[0]}: scope must be standing or per-period')
    for key, (kind, allowed) in list(keys.items()):
        if kind == 'number' and allowed:
            try:
                keys[key] = (kind, number_domain(allowed))
            except ValueError as error:
                problems.append(f'ENV-13 key {key}: {error}')
                keys[key] = (kind, [])
    m_ev = re.search(r'Event types \(G17-02, G17-14\): ([^.]+)\.', sec)
    events = {e.strip() for e in m_ev.group(1).split(',')} if m_ev else set()
    types = {k: spec[0] for k, spec in keys.items()}
    entries = {}
    required = ('ID', 'Jurisdiction', 'Authority', 'Obligation', 'Role', 'Period type', 'Trigger events',
                'Reads', 'Condition', 'Due-date rule', 'Lead time', 'Evidence', 'Source', 'Status')
    # Identify the table even when a single required heading, including ID, is missing.
    catalogues = [table for table in tables if ('ID' in table[0] and 'Condition' in table[0])
                  or ('Due-date rule' in table[0] and 'Lead time' in table[0])]
    if len(catalogues) != 1:
        problems.append('ENV-13: catalogue table header not found' if not catalogues
                        else 'ENV-13: multiple catalogue table headers')
        return
    catalogue = catalogues[0]
    hdr = catalogue[0]
    col = {h: i for i, h in enumerate(hdr)}
    missing = [name for name in required if name not in col]
    repeated = [name for name in col if hdr.count(name) > 1]
    for name in missing:
        problems.append(f'ENV-13: catalogue has no {name} column')
    for name in repeated:
        problems.append(f'ENV-13: duplicate {name} column')
    if missing or repeated:
        return
    cover = {r[0] for r in rows if len(r) == 2 and r[0] not in ('Catalogue jurisdiction',) and not r[0].startswith('---')}
    if (len(catalogue) < 2 or len(catalogue[1]) != len(hdr)
            or not all(re.fullmatch(r':?-+:?', cell) for cell in catalogue[1])):
        problems.append('ENV-13: catalogue needs one Markdown separator cell per heading')
        return
    for table in tables:
        first = table[0]
        if table is not catalogue and len(first) == len(hdr) and first[col['ID']].startswith('OB-'):
            problems.append(f'ENV-13 {first[col["ID"]]}: catalogue rows are separated from their header')
    shared = {}
    first_row = {}
    for row_number, r in enumerate(catalogue[2:], 1):
        if len(r) != len(hdr):
            problems.append(f'ENV-13 catalogue row {row_number}: expected {len(hdr)} columns, found {len(r)}')
            continue
        oid, cond = r[col['ID']], r[col['Condition']]
        if oid in first_row:
            problems.append(f'ENV-13 {oid}: duplicate full identifier in catalogue rows {first_row[oid]} and {row_number}')
        elif oid:
            first_row[oid] = row_number
        for name in ('Jurisdiction', 'Authority', 'Obligation', 'Due-date rule', 'Source'):
            if not r[col[name]]:
                problems.append(f'ENV-13 {oid}: {r[col["Status"]]} entry needs {name} (catalogue row {row_number})')
        lead = r[col['Lead time']]
        if not re.fullmatch(r'[0-9]+(?: +days?)?', lead, re.IGNORECASE):
            problems.append(f'ENV-13 {oid}: Lead time must be a nonnegative whole number of days (G17-03), found {lead!r}')
        evidence = r[col['Evidence']]
        # Each semicolon-separated document description ends its mapping in parentheses.
        # Sentences after the mapping may qualify it or identify supporting material.
        eligible_types = {'authority_record', 'filed_document', 'certificate', 'provider_confirmation'}
        has_mapping = False
        for description in evidence.split(';'):
            leading = description.strip().split('. ', 1)[0].rstrip('.')
            mapping = re.search(r'\(([a-z_]+)\)\s*$', leading)
            if mapping and mapping[1] in eligible_types:
                has_mapping = True
            elif not re.search(r'\bsupporting material\b', leading, re.I):
                problems.append(f'ENV-13 {oid}: Evidence needs a recognised G17-11 mapping for {leading!r}')
        if not has_mapping:
            problems.append(f'ENV-13 {oid}: Evidence needs at least one mapped fulfilment document')
        try:
            validate_status(r[col['Status']])
            if r[col['Status']] == 'Verified':
                row_date = r[col['Verification date']] if 'Verification date' in col else ''
                verification_date(row_date or dates.get(oid, dates.get('')))
        except ValueError as error:
            problems.append(f'ENV-13 {oid}: {error}')
        for k in re.findall(r'\b([a-z][a-z0-9_]*)\s*(?:<=|>=|!=|=|<|>)', cond):
            if k in jkeys and jkeys[k] != r[col['Jurisdiction']]:
                problems.append(f'ENV-13 {oid}: key {k} belongs to {jkeys[k]}')
        trigger_cell = r[col['Trigger events']]
        if trigger_cell or r[col['Period type']] == 'event':
            try:
                validate_triggers([t.strip() for t in trigger_cell.split(',')], events)
            except ValueError as error:
                problems.append(f'ENV-13 {oid}: {error}')
        if r[col['Reads']] not in ('Own period', 'Last financial year ending before the due date'):
            problems.append(f'ENV-13 {oid}: Reads must be Own period or Last financial year ending before the due date')
        if r[col['Jurisdiction']] and r[col['Jurisdiction']] not in cover:
            problems.append(f'ENV-13 {oid}: jurisdiction {r[col["Jurisdiction"]]} has no coverage row')
        due = r[col['Due-date rule']]
        if re.search(r'\bassum', due, re.I) and len(re.findall(r'\bassum', due, re.I)) != len(re.findall(r'assumes [a-z][a-z0-9_]* = yes', due)):
            problems.append(f'ENV-13 {oid}: an assumption must be written as "assumes <key> = yes"')
        for k in re.findall(r'assumes ([a-z][a-z0-9_]*) = yes', due):
            if k not in jkeys or keys[k][0] != 'yes-no':
                problems.append(f'ENV-13 {oid}: assumed key {k} is not a yes-no key of the catalogue section')
            elif jkeys[k] != r[col['Jurisdiction']]:
                problems.append(f'ENV-13 {oid}: assumed key {k} belongs to {jkeys[k]}')
        m_v = re.fullmatch(r'(OB-[A-Z]+-\d+)[a-z]', oid)
        if m_v and r[col['Reads']].startswith('Last financial year'):
            shared.setdefault(m_v.group(1), set()).add(due)
        if r[col['Role']] not in ('registry', 'tax and accounting'):
            problems.append(f'ENV-13 {oid}: role must be registry or tax and accounting')
        try:
            validate_period(r[col['Period type']], cond)
        except ValueError as error:
            problems.append(f'ENV-13 {oid}: {error}')
        terms = []
        if cond != 'always':
            for part in cond.split(' AND '):
                try:
                    k, op, v, cur = comparison(part, types)
                except ValueError as error:
                    problems.append(f'ENV-13 {oid}: {error}')
                    continue
                vals = keys[k][1]
                if types[k] == 'number':
                    invalid = vals and op == '=' and not in_number_domain(v, vals)
                else:
                    invalid = vals and v not in vals
                if invalid:
                    problems.append(f'ENV-13 {oid}: value {v} not allowed for {k}')
                terms.append((k, op, v, cur))
        m = re.fullmatch(r'(OB-[A-Z]+-\d+)([a-z]?)', oid)
        if not m:
            problems.append(f'ENV-13 {oid}: malformed identifier')
            continue
        entries.setdefault(m.group(1), []).append((oid, terms))
    for base, dues in shared.items():
        if len(dues) > 1:
            problems.append(f'ENV-13 {base}: variants that read the last financial year must share one due-date rule')
    for variants in entries.values():
        for (a, left), (b, right) in itertools.combinations(variants, 2):
            if a == b:
                continue  # Duplicate full IDs already identify both catalogue rows.
            constraints = {}
            for k, op, value, currency in left + right:
                constraints.setdefault(k, []).append((op, value, currency))
            if all(compatible(terms, *keys[k]) for k, terms in constraints.items()):
                problems.append(f'ENV-13: variants overlap ({a}, {b})')


def number_domain(values):
    """Number Values are comma-separated literals or inclusive integer ranges (e.g. 0 to 9)."""
    intervals = []
    for item in values:
        ends = item.split(' to ')
        if len(ends) == 1:
            value = decimal_value(item)
            intervals.append((value, value))
        elif len(ends) == 2 and all(re.fullmatch(r'[+-]?\d+', end) for end in ends):
            low, high = map(int, ends)
            if low > high:
                raise ValueError(f'reversed numeric range {item!r}')
            intervals.append((low, high))
        else:
            raise ValueError(f'invalid numeric domain {item!r}')
    return intervals


def in_number_domain(value, intervals):
    return any(value == low or (low < value <= high and value == floor(value))
               for low, high in intervals)


def compatible(terms, kind, allowed):
    """Decide satisfiability on one key. AND joins independent keys."""
    if len({currency for _, _, currency in terms}) > 1:
        return False
    values = {v for _, v, _ in terms}
    if kind == 'number' and allowed:
        # An integer comparison changes truth only at a bound or its nearest neighbours.
        candidates = {end for pair in allowed for end in pair}
        for value in values:
            left = floor(value)
            candidates.update((left - 1, left, left + 1))
        candidates = [v for v in candidates if in_number_domain(v, allowed)]
    elif kind in ('money', 'number'):
        bounds = sorted(Fraction(v) for v in values)
        # Comparisons have constant truth values between adjacent bounds.
        candidates = [bounds[0] - 1, *bounds, bounds[-1] + 1]
        candidates.extend((a + b) / 2 for a, b in zip(bounds, bounds[1:]))
    elif allowed:
        candidates = allowed
    else:
        # With only equality and inequality, any unlisted value is equivalent.
        candidates = [*values, object()]
    return any(all(COMPARE[op](candidate, value) for op, value, _ in terms)
               for candidate in candidates)


def check_membership(core, problems):
    """G00-25: every file in core/ is in the module register or README.md's Supporting files list, and every listed file exists.
    Only .git and __pycache__, which a local copy generates and Drive never holds, are skipped."""
    readme = os.path.join(core, 'README.md')
    if not os.path.exists(readme):
        return
    t = open(readme, encoding='utf-8').read()
    if '## Supporting files' not in t:
        problems.append('README.md: no Supporting files list (G00-25)')
        return
    sec = t.split('## Supporting files', 1)[1].split('\n## ', 1)[0]
    listed = {l[2:].strip() for l in sec.splitlines() if l.startswith('- ')}
    found = set()
    for d, dirs, fs in os.walk(core):
        dirs[:] = [x for x in dirs if x not in ('.git', '__pycache__')]
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), core).replace(os.sep, '/')
            if rel == 'CHANGELOG.md' or (rel.startswith('modules/') and rel.count('/') == 1 and rel.endswith('.md')):
                continue
            found.add(rel)
    for rel in sorted(found - listed):
        problems.append(f'{rel}: not in the module register or the Supporting files list (G00-25)')
    for rel in sorted(listed - found):
        problems.append(f'README.md: listed supporting file {rel} is missing')


def check_terms(core, problems):
    """Defined terms: one defining rule; earlier uses cite it; avoided terms absent."""
    import csv
    gf = os.path.join(core, 'schemas', 'Defined Terms.csv')
    if not os.path.exists(gf):
        return
    mods = {}
    for f in glob.glob(os.path.join(core, 'modules', '*.md')):
        t = open(f, encoding='utf-8').read()
        m = re.search(r'- Module: (G\d\d)', t)
        if m:
            mods[m.group(1)] = t
    for row in csv.DictReader(open(gf, encoding='utf-8')):
        t = mods.get(row['module'])
        if t is None:
            problems.append(f"Defined Terms: unknown module {row['module']}")
            continue
        body = t.split('## Scope', 1)[1]
        blocks, pos = [], 0
        marks = [(m.start(), m.group(1)) for m in re.finditer(r'\*\*(G\d\d-\d\d)\*\*', body)]
        starts = [(0, 'Scope')] + marks
        for i, (s, name) in enumerate(starts):
            e = starts[i + 1][0] if i + 1 < len(starts) else len(body)
            text = body[s:e].split('## Conformance checks')[0] if name != 'Scope' else body[s:e]
            text = '\n'.join(l for l in text.splitlines() if not l.startswith('#'))
            blocks.append((name, text))
        pat = re.compile(row['pattern'])
        term, where = row['term'], row['defined_in']
        if row['kind'] == 'avoid':
            for name, text in blocks:
                if pat.search(text):
                    problems.append(f"{row['module']} {name}: avoided term '{term}' ({row['note']})")
            continue
        if not where:
            used = [name for name, text in blocks if pat.search(text)]
            if used:
                problems.append(f"{row['module']}: term '{term}' used in {len(used)} rules but defined nowhere")
            continue
        names = [n for n, _ in blocks]
        if where not in names:
            problems.append(f"{row['module']}: term '{term}' defining rule {where} not found")
            continue
        if not pat.search(dict(blocks)[where]):
            problems.append(f"{row['module']} {where}: does not contain the term '{term}' it is said to define")
        for name, text in blocks[:names.index(where)]:
            if pat.search(text) and where not in text:
                problems.append(f"{row['module']} {name}: uses '{term}' before {where} defines it, without citing {where}")


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:3]))
