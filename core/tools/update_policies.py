#!/usr/bin/env python3
"""Prepare a policy template refresh candidate without changing an installed file.

Verify the template bytes against the specified pinned source before calling.
This tool preserves local text and history; it does not approve or publish changes.
"""
import argparse
from pathlib import Path
import re
from policy_model import (BEGIN, END, TAIL, checked_provenance, fields, metadata, mask_fences,
                          parse_document, parse_targets, read, rules, set_field, sha, template_block)


def refresh(installed, template, expected_sha, repository, path, commit):
    if sha(installed) != expected_sha:
        raise ValueError('installed content changed since the approved snapshot')
    # Derive the namespace from the installed document, including an empty addendum.
    header = installed.split('\n## ', 1)[0]
    title = header.splitlines()[0]
    match = re.fullmatch(r'# ([A-Za-z][A-Za-z0-9-]*) - Root Addendum', title)
    scope = match[1] if match else 'ENV'
    old_rules, local = parse_document(installed, scope)
    new_block = template_block(template)
    new_rules = rules(new_block)
    for ident in new_rules:
        if not re.fullmatch(re.escape(scope) + r'-P\d{2,}', ident):
            raise ValueError(f'wrong imported namespace: {ident}')
    if not new_rules and new_block.strip() != 'None.':
        raise ValueError('empty template block must say None.')
    # Detect changed targets before writing any candidate. Core targets are checked
    # by policy_model against the proposed core during the adoption review.
    for ident, block in local.items():
        for target in parse_targets(metadata(block).get('Targets', 'None')):
            if target in old_rules and old_rules[target] != new_rules.get(target):
                raise ValueError(f'{ident}: changed or removed target {target}; review the local operation first')
    old_block = template_block(installed)
    candidate = installed.replace(BEGIN + old_block + END, BEGIN + new_block + END, 1)
    for key, value in [('Template repository', repository), ('Template path', path),
                       ('Template commit', commit), ('Template SHA-256', sha(new_block))]:
        candidate = set_field(candidate, key, value)
    checked_provenance(fields(candidate.split('\n## ', 1)[0]), new_block)
    if candidate[mask_fences(candidate).index(TAIL):] != installed[mask_fences(installed).index(TAIL):]:
        raise ValueError('local section changed during template merge')
    return candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('installed', type=Path)
    parser.add_argument('template', type=Path)
    parser.add_argument('output', type=Path)
    for flag in ('expected-sha256', 'repository', 'path', 'commit'):
        parser.add_argument('--' + flag, required=True)
    args = parser.parse_args()
    try:
        installed = read(args.installed)
        candidate = refresh(installed, read(args.template), args.expected_sha256,
                            args.repository, args.path, args.commit)
        # Never overwrite any existing file or alias, including the input masters.
        with args.output.open('x', encoding='utf-8', newline='') as output:
            output.write(candidate)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare candidate: {error}\n')
    print(f'Candidate: {args.output}; SHA-256 {sha(candidate)}. Review adoption, revisions and target hashes before publication.')


if __name__ == '__main__':
    main()
