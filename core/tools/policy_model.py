#!/usr/bin/env python3
"""Validate explicit Sagelines policy metadata; prose still requires semantic review.

Usage: policy_model.py CORE ENV [--addendum FILE --tag TAG] [--guide FILE ...]
No network access or writes. Legacy policy sections are rejected, not auto-migrated.
"""
import argparse
from datetime import date
import hashlib
from pathlib import Path
import re
from urllib.parse import urlparse

BEGIN = '<!-- BEGIN TEMPLATE RULES -->\n'
END = '<!-- END TEMPLATE RULES -->'
TAIL = '## NEVERTHELESS\n'
FORMAT = 'nevertheless-1'
RULE = re.compile(r'^\*\*([A-Za-z][A-Za-z0-9-]*\d)\*\*(?=\s|$)', re.M)
LOCAL = re.compile(r'([A-Za-z][A-Za-z0-9-]*)-([PL])(\d{2,})\Z')
CITE = re.compile(r'(?<![A-Za-z0-9-])(?:G\d{2}-\d{2}|[A-Za-z][A-Za-z0-9-]*-[PL]\d{2,})(?![A-Za-z0-9-])')
HISTORY = {'Decision and revision history', 'Reconciliation history', 'Revisions',
           'Retired identifiers', 'Legacy identifier migration', 'Migration history'}


def mask_fences(text):
    """Keep offsets/newlines while excluding literal historical/example code blocks."""
    out, fence = [], None
    for line in text.splitlines(keepends=True):
        mark = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)', line)
        masked = fence is not None
        if fence is None and mark:
            fence = mark[1]
            masked = True
        elif fence and mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
            fence = None
        out.append(re.sub(r'[^\r\n]', ' ', line) if masked else line)
    return ''.join(out)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def read(path):
    with Path(path).open(encoding='utf-8', newline='') as stream:
        return stream.read()


def sections(masked):
    """Yield normalized level-two headings and offsets in fence-masked text."""
    marks = list(re.finditer(r'^ {0,3}##[ \t]+([^\r\n]*)(?:\r?\n|\Z)', masked, re.M))
    for index, mark in enumerate(marks):
        name = re.sub(r'[ \t]+#+[ \t]*$', '', mark[1]).strip()
        stop = marks[index + 1].start() if index + 1 < len(marks) else len(masked)
        yield name, mark.start(), mark.end(), stop


def active_text(text):
    """Exclude explicitly historical sections without losing a later local tail."""
    masked = mask_fences(text)
    spans = list(sections(masked))
    out = [masked[:spans[0][1]] if spans else masked]
    for heading, start, _, stop in spans:
        if heading not in HISTORY:
            out.append(masked[start:stop])
    return ''.join(out)


def table_cells(line):
    """Split unescaped pipes, preserving text and allowing optional outer pipes."""
    cells, start, escaped = [], 0, False
    line = line.strip()
    for index, char in enumerate(line):
        if char == '|' and not escaped:
            cells.append(line[start:index].strip())
            start = index + 1
        escaped = char == '\\' and not escaped
    cells.append(line[start:].strip())
    if line.startswith('|'):
        cells.pop(0)
    if start == len(line) and line.endswith('|'):
        cells.pop()
    return cells


def retired_identifiers(text, scope):
    """Validate every live retirement row; never silently discard an unknown row."""
    masked = mask_fences(text)
    tables = [(start, stop) for name, _, start, stop in sections(masked)
              if name == 'Retired identifiers']
    if len(tables) > 1:
        raise ValueError('requires at most one live Retired identifiers section')
    if not tables:
        return set()
    start, stop = tables[0]
    lines = masked[start:stop].strip().splitlines()
    if len(lines) < 2 or table_cells(lines[0]) != ['Identifier', 'Successor']:
        raise ValueError('Retired identifiers requires an Identifier/Successor table')
    separator = table_cells(lines[1])
    if len(separator) != 2 or not all(re.fullmatch(r':?-{3,}:?', cell) for cell in separator):
        raise ValueError('Retired identifiers has an invalid table separator')
    retired = set()
    for number, line in enumerate(lines[2:], 1):
        cells = table_cells(line)
        if len(cells) != 2 or not all(cells):
            raise ValueError(f'Retired identifiers row {number}: expected identifier and successor or reason')
        ident, _ = cells
        if not re.fullmatch(re.escape(scope) + r'-L\d{2,}', ident):
            raise ValueError(f'Retired identifiers row {number}: invalid local namespace {ident!r}')
        if ident in retired:
            raise ValueError(f'Retired identifiers row {number}: duplicate identifier {ident}')
        retired.add(ident)
    return retired


def fields(text):
    result = {}
    for key, value in re.findall(r'^- ([^:\r\n]+): (.*)$', text, re.M):
        if key in result:
            raise ValueError(f'duplicate metadata field {key}')
        result[key] = value.strip()
    return result


def rules(text):
    """Extract exact rule blocks, excluding headings and surrounding whitespace."""
    result = {}
    marks = list(RULE.finditer(text))
    for index, mark in enumerate(marks):
        stop = marks[index + 1].start() if index + 1 < len(marks) else len(text)
        block = re.split(r'^## ', text[mark.start():stop], maxsplit=1, flags=re.M)[0].strip() + '\n'
        if mark[1] in result:
            raise ValueError(f'duplicate rule {mark[1]}')
        result[mark[1]] = block
    return result


def template_span(text):
    """Locate the live block in the original text, ignoring fenced quotations."""
    masked = mask_fences(text)
    if masked.count(BEGIN) != 1 or masked.count(END) != 1:
        raise ValueError('requires exactly one pair of template-rule markers')
    start = masked.index(BEGIN) + len(BEGIN)
    stop = masked.index(END)
    if stop < start:
        raise ValueError('template-rule markers are reversed')
    return start, stop


def template_block(text):
    start, stop = template_span(text)
    return text[start:stop]


def set_field(text, name, value):
    stop = mask_fences(text).find('\n## ')
    header, rest = (text[:stop], text[stop:]) if stop >= 0 else (text, '')
    pattern = r'^- ' + re.escape(name) + r': .*?$'
    header, count = re.subn(pattern, lambda _: '- ' + name + ': ' + value, header, count=0, flags=re.M)
    if count != 1:
        raise ValueError(f'expected one {name} field, found {count}')
    return header + rest


def valid_day(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except (ValueError, TypeError):
        return False


def checked_provenance(meta, block):
    if meta.get('Rule format') != FORMAT:
        raise ValueError('unsupported or missing Rule format')
    url = urlparse(meta.get('Template repository', ''))
    if url.scheme != 'https' or not url.netloc or url.username or url.password or url.query or url.fragment:
        raise ValueError('Template repository must be an HTTPS repository URL')
    path = meta.get('Template path', '')
    if not path or path.startswith('/') or '..' in path.split('/') or '<' in path or '\\' in path:
        raise ValueError('invalid Template path')
    if not re.fullmatch(r'[0-9a-f]{40}', meta.get('Template commit', '')):
        raise ValueError('Template commit must be a pinned 40-character SHA')
    if meta.get('Template SHA-256') != sha(block):
        raise ValueError('protected template block does not match Template SHA-256')
    approval = meta.get('Adoption approval', '')
    if not approval or '<' in approval or re.search(r'\b(?:draft|pending|unapproved)\b', approval, re.I):
        raise ValueError('missing actual adoption approval')
    dates = re.findall(r'\d{4}-\d{2}-\d{2}', approval)
    if not dates or not all(valid_day(d) for d in dates):
        raise ValueError('adoption approval needs a valid decision date')


def parse_document(text, scope='ENV'):
    masked = mask_fences(text)
    if re.search(r'^## (?:OVERRIDES|COMPLEMENTS)\s*$', active_text(text), re.M):
        raise ValueError('legacy policy sections require an approved migration')
    if len(re.findall(r'^## NEVERTHELESS\s*$', masked, re.M)) != 1 or TAIL not in masked:
        raise ValueError('requires one final NEVERTHELESS section')
    pos = masked.index(TAIL)
    before, tail = text[:pos], text[pos + len(TAIL):]
    if re.search(r'^## ', mask_fences(tail), re.M):
        raise ValueError('NEVERTHELESS must be the final section')
    block = template_block(before)
    header = before.split('\n## ', 1)[0]
    checked_provenance(fields(header), block)
    inherited, local = rules(block), rules(tail)
    if not inherited and block.strip() != 'None.':
        raise ValueError('empty template block must say None.')
    if not local and tail.strip() != 'None.':
        raise ValueError('empty NEVERTHELESS must say None.')
    for group, origin in [(inherited, 'P'), (local, 'L')]:
        for ident in group:
            if not re.fullmatch(re.escape(scope) + '-' + origin + r'\d{2,}', ident):
                raise ValueError(f'{ident}: wrong namespace or policy home for {scope}')
    start, stop = template_span(before)
    outside = active_text(before[:start - len(BEGIN)] + before[stop + len(END):])
    if rules(outside):
        raise ValueError('policy rules appear outside the protected block or NEVERTHELESS')
    retired = retired_identifiers(before, scope)
    if retired.intersection(local):
        raise ValueError('retired local identifier reused: ' + ', '.join(sorted(retired.intersection(local))))
    return inherited, local


def metadata(block):
    lines = block.splitlines()[1:]
    intro = []
    for line in lines:
        if not line.strip():
            break
        intro.append(line)
    return fields('\n'.join(intro))


def parse_targets(value):
    if value == 'None':
        return []
    return [v.strip() for v in value.split(',') if v.strip()]


def reviewed_hashes(value):
    if value == 'None':
        return {}
    result = {}
    for pair in value.split(';'):
        match = re.fullmatch(r'\s*([A-Za-z][A-Za-z0-9-]*\d)=([0-9a-f]{64})\s*', pair)
        if not match or match[1] in result:
            raise ValueError('invalid or duplicate Reviewed targets entry')
        result[match[1]] = match[2]
    return result


def scopes(value, scope, known_tags=None):
    parts = [p.strip() for p in value.split(',')]
    if len(parts) != len(set(parts)) or not all(parts):
        raise ValueError('invalid Scope')
    if scope != 'ENV' and parts != [scope]:
        raise ValueError('root rule Scope must equal its own root tag')
    if '*' in parts and parts != ['*']:
        raise ValueError('wildcard Scope cannot be combined with tags')
    if known_tags is not None and set(parts) - {'*'} - set(known_tags):
        raise ValueError('Scope names an unregistered root')
    return set(parts)


def validate_locals(local, available, scope, known_tags=None):
    operations = []
    for ident, block in local.items():
        m = metadata(block)
        required = {'Operation', 'Targets', 'Scope', 'Rationale', 'Effective',
                    'Status', 'Reviewed targets', 'Reviewed revision'}
        if required - m.keys() or any(not m.get(k) or '<' in m[k] for k in required):
            raise ValueError(f'{ident}: missing local metadata {sorted(required - m.keys())}')
        if m['Status'] != 'Active':
            raise ValueError(f'{ident}: only approved Active rules belong in NEVERTHELESS; retire or record proposals separately')
        if not valid_day(m['Effective']):
            raise ValueError(f'{ident}: invalid effective date')
        coverage = scopes(m['Scope'], scope, known_tags)
        targets = parse_targets(m['Targets'])
        reviewed = reviewed_hashes(m['Reviewed targets'])
        operation = m['Operation']
        if operation == 'Addition':
            if targets or reviewed or m['Reviewed revision'] != 'None':
                raise ValueError(f'{ident}: Addition must not replace a target')
        elif operation in ('Replacement', 'Non-application'):
            if not targets or len(targets) != len(set(targets)) or set(reviewed) != set(targets) or m['Reviewed revision'] == 'None':
                raise ValueError(f'{ident}: requires distinct explicit targets and matching reviewed hashes and revision')
            for target in targets:
                if target.startswith(('G00-', 'G99-')):
                    raise ValueError(f'{ident}: cannot suspend or replace constitutional/log rule {target}')
                if target in local:
                    raise ValueError(f'{ident}: target {target} is not from a lower layer')
                if target not in available:
                    raise ValueError(f'{ident}: unknown or retired target {target}')
                if reviewed[target] != sha(available[target]):
                    raise ValueError(f'{ident}: changed target {target} requires review')
            for old_id, old_targets, old_scope in operations:
                if set(targets).intersection(old_targets) and ('*' in coverage | old_scope or coverage & old_scope):
                    raise ValueError(f'{ident}: overlapping operation with {old_id}; reconcile explicitly')
            operations.append((ident, set(targets), coverage))
        else:
            raise ValueError(f'{ident}: unknown Operation {operation}')
        if '\n\n' not in block or not block.split('\n\n', 1)[1].strip():
            raise ValueError(f'{ident}: missing policy text')


def core_rules(core):
    out = {}
    for path in sorted((Path(core) / 'modules').glob('*.md')):
        for ident, block in rules(active_text(read(path))).items():
            if ident in out:
                raise ValueError(f'duplicate core rule {ident}')
            out[ident] = block
    return out


def validate(core, env, addendum=None, tag=None, guides=()):
    available = core_rules(core)
    policy_path = Path(env) / 'Policies.md'
    policy = read(policy_path)
    inherited, local = parse_document(policy)
    roots_path = Path(env) / 'Roots.md'
    known_tags = None
    if roots_path.exists():
        known_tags = set(re.findall(r'^\| ([^| ]+) \| (?:organization|personal) \|', read(roots_path), re.M))
    validate_locals(local, {**available, **inherited}, 'ENV', known_tags)
    available.update(inherited)
    available.update(local)
    texts = [('Policies.md', active_text(policy))]
    if addendum:
        if not tag or tag == 'ENV' or not re.fullmatch(r'[A-Za-z][A-Za-z0-9-]*', tag):
            raise ValueError('root addendum requires a valid --tag')
        if known_tags is not None and tag not in known_tags:
            raise ValueError('addendum tag is not a registered root')
        root_text = read(addendum)
        root_base, root_local = parse_document(root_text, tag)
        validate_locals(root_local, {**available, **root_base}, tag, known_tags)
        available.update(root_base)
        available.update(root_local)
        texts.append((str(addendum), active_text(root_text)))
    for path in guides:
        text = active_text(read(path))
        if rules(text):
            # Guides may cite rule IDs in prose, but must not define policy entries.
            if any(LOCAL.fullmatch(ident) for ident in rules(text)):
                raise ValueError(f'{path}: guide defines policy outside its canonical home')
        texts.append((str(path), text))
    for name in ('Environment.md', 'Roots.md'):
        path = Path(env) / name
        if path.exists():
            text = active_text(read(path))
            if any(LOCAL.fullmatch(ident) for ident in rules(text)):
                raise ValueError(f'{name}: local policy outside Policies.md')
            texts.append((name, text))
    for name, text in texts:
        for ident in set(CITE.findall(text)):
            if ident not in available:
                raise ValueError(f'{name}: unresolved active citation {ident}')
    return {'environment_imported': len(inherited), 'environment_local': len(local),
            'root': tag, 'rules_available': len(available)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('core')
    parser.add_argument('env')
    parser.add_argument('--addendum')
    parser.add_argument('--tag')
    parser.add_argument('--guide', action='append', default=[])
    args = parser.parse_args()
    try:
        result = validate(args.core, args.env, args.addendum, args.tag, args.guide)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Policy validation failed: {error}\n')
    print('Policy metadata and references valid:', result)
