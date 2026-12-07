"""Policy provenance, precedence metadata and safe template refresh regressions."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE / 'tools'))
from policy_model import (BEGIN, END, TAIL, parse_document, sha, template_block,
                          validate_locals, active_text, validate, rules)
from update_policies import refresh
from build_bundle import build, core_parts

COMMIT = 'a' * 40
REPO = 'https://example.org/owner/templates'
BASE = '**ENV-P01** Keep issued originals.\n'


def document(block=BASE, local='None.\n', history='', scope='ENV'):
    title = '# Policies' if scope == 'ENV' else '# ' + scope + ' - Root Addendum'
    return (title + '\n\n- Rule format: nevertheless-1\n- Template repository: ' + REPO
            + '\n- Template path: policies.md\n- Template commit: ' + COMMIT
            + '\n- Template SHA-256: ' + sha(block)
            + '\n- Adoption approval: Owner instruction 2026-12-06.\n\n## Template rules\n\n'
            + BEGIN + block + END + '\n\n' + history + TAIL + '\n' + local)


def entry(ident='ENV-L01', operation='Addition', targets=None, scope='*', available=None):
    targets = targets or []
    reviewed = '; '.join(k + '=' + sha(available[k]) for k in targets) if targets else 'None'
    return ('**' + ident + '** Local instruction\n- Operation: ' + operation
            + '\n- Targets: ' + (', '.join(targets) or 'None') + '\n- Scope: ' + scope
            + '\n- Rationale: Verified local need.'
            + '\n- Effective: 2026-12-06\n- Status: Active\n- Reviewed targets: ' + reviewed
            + '\n- Reviewed revision: ' + ('v12.0 / test revision' if targets else 'None')
            + '\n\nThe approved local requirement applies within its stated scope.\n')


class PolicyTests(unittest.TestCase):
    def assert_policy_gates(self, text, scope, diagnostic=None):
        """Exercise the consumers, not just the row parser."""
        calls = [lambda: parse_document(text, scope),
                 lambda: refresh(text, document(BASE if scope == 'ENV' else 'None.\n', scope=scope),
                                 sha(text), REPO, 'policies.md', COMMIT)]
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            self.checker_fixture(folder, text if scope == 'ENV' else document())
            if scope == 'ENV':
                calls.append(lambda: validate(CORE, folder))
                ids = {name: 'test-' + tag for tag, name, _, _ in core_parts(CORE)}
                ids.update({'Environment.md': 'test-env', 'Policies.md': 'test-policy'})
                calls.append(lambda: build(CORE, folder, ids, masters='https://example.org/masters'))
                checked = self.run_checker(folder)
                self.assertEqual(checked.returncode, int(diagnostic is not None), checked.stdout + checked.stderr)
                if diagnostic:
                    self.assertIn(diagnostic, checked.stdout)
            else:
                roots = folder / 'Roots.md'
                roots.write_text(roots.read_text().replace('## NEVERTHELESS',
                                 '| AC | organization | test | folder | guide | |\n\n## NEVERTHELESS'))
                addendum = folder / 'Root Addendum.md'
                addendum.write_text(text)
                calls.append(lambda: validate(CORE, folder, addendum, scope))
            for call in calls:
                if diagnostic:
                    with self.assertRaisesRegex((ValueError, SystemExit), diagnostic):
                        call()
                else:
                    call()

    def test_retirement_table_formatting_at_all_gates(self):
        rows = ('| {id} | Retired. |', '|{id}|Retired.|', '|  {id}  | Retired. |',
                '|\t{id}\t|Retired.|', '{id} | Retired.')
        headings = ('## Retired identifiers', '## Retired identifiers  ',
                    '  ##\tRetired identifiers\t', '## Retired identifiers ##')
        for scope in ('ENV', 'AC'):
            local = entry(scope + '-L01', scope='*' if scope == 'ENV' else scope)
            for row in rows:
                for heading in headings:
                    for reuse in (False, True):
                        with self.subTest(scope=scope, row=row, heading=heading, reuse=reuse):
                            retired = scope + ('-L01' if reuse else '-L99')
                            history = heading + '\n\n| Identifier | Successor |\n|---|---|\n'
                            history += row.format(id=retired) + '\n\n'
                            text = document(BASE if scope == 'ENV' else 'None.\n', local, history, scope)
                            self.assert_policy_gates(text, scope, 'retired local identifier reused' if reuse else None)

    def test_malformed_retirement_tables_fail_at_all_gates(self):
        header = '| Identifier | Successor |\n|---|---|\n'
        for scope in ('ENV', 'AC'):
            ident = scope + '-L99'
            good = '| ' + ident + ' | Retired. |\n'
            cases = ['', 'None.\n', '|Identifier|Reason|\n|---|---|\n' + good,
                     '|Identifier|Successor|\n|-|---|\n' + good,
                     header + ident + '\n', header + '|' + ident + '||\n',
                     header + '|' + ident + '|Retired.|extra|\n',
                     header + '|WRONG-L99|Retired.|\n', header + good + good,
                     header + good + '\n' + '| ' + scope + '-L98 | Retired. |\n',
                     header + '| ' + scope + '-P99 | Retired. |\n',
                     header + good + 'unparsed retirement prose\n']
            for table in cases:
                with self.subTest(scope=scope, table=table):
                    text = document(BASE if scope == 'ENV' else 'None.\n',
                                    entry(scope + '-L01', scope='*' if scope == 'ENV' else scope),
                                    '## Retired identifiers\n\n' + table + '\n', scope)
                    self.assert_policy_gates(text, scope, 'Retired identifiers')

    def test_retirement_headers_empty_tables_and_escaped_pipes(self):
        for scope in ('ENV', 'AC'):
            for header in ('Identifier | Successor\n:--- | ---:\n',
                           '|Identifier|Successor|\n|---|---|\n'):
                for row in ('', scope + '-L99 | Retired; preserve \\| in reason.\n'):
                    with self.subTest(scope=scope, header=header, row=row):
                        text = document(BASE if scope == 'ENV' else 'None.\n',
                                        history='## Retired identifiers\n\n' + header + row + '\n', scope=scope)
                        self.assert_policy_gates(text, scope)

    def test_formatted_duplicate_sections_and_historical_sections(self):
        for scope in ('ENV', 'AC'):
            local = entry(scope + '-L01', scope='*' if scope == 'ENV' else scope)
            table = '## Retired identifiers ##\n\nIdentifier|Successor\n---|---\n' + scope + '-L99|Retired.\n\n'
            quoted = table.replace('-L99', '-L01')
            history = '## Decision and revision history ##\n\n~~~~text\n' + quoted + '~~~~\n\n'
            text = document(BASE if scope == 'ENV' else 'None.\n', local, history + table, scope)
            self.assert_policy_gates(text, scope)
            self.assertNotIn(scope + '-L99', active_text(text))
            updated = refresh(text, document(BASE if scope == 'ENV' else 'None.\n', scope=scope),
                              sha(text), REPO, 'policies.md', 'b' * 40)
            self.assertIn(history + table, updated)
            self.assertEqual(updated.rsplit(TAIL, 1)[1], text.rsplit(TAIL, 1)[1])
            self.assertEqual(refresh(updated, document(BASE if scope == 'ENV' else 'None.\n', scope=scope),
                                     sha(updated), REPO, 'policies.md', 'b' * 40), updated)
            self.assert_policy_gates(text.replace(TAIL, table + TAIL), scope,
                                     'at most one live Retired identifiers')

    def retirement_history(self, scope, fence, position, reuse):
        def table(ident):
            return ('## Retired identifiers\n\n| Identifier | Successor |\n|---|---|\n'
                    '| ' + ident + ' | Retired. |\n\n')
        quoted_id, live_id = (scope + '-L99', scope + '-L01') if reuse else (scope + '-L01', scope + '-L99')
        quotation = ('## Decision and revision history\n\nRejected illustrative draft; never adopted.\n\n'
                     + fence + 'text\n' + table(quoted_id) + fence + '\n\n')
        local = entry(scope + '-L01', scope='*' if scope == 'ENV' else scope)
        block = BASE if scope == 'ENV' else 'None.\n'
        text = document(block, local, history=table(live_id), scope=scope)
        anchor = '## Template rules' if position == 'before' else '## Retired identifiers'
        return text.replace(anchor, quotation + anchor, 1), quotation

    def test_retirement_history_and_refresh(self):
        for scope in ('ENV', 'AC'):
            for fence in ('```', '~~~~'):
                for position in ('before', 'after'):
                    for reuse in (False, True):
                        with self.subTest(scope=scope, fence=fence, position=position, reuse=reuse):
                            text, quotation = self.retirement_history(scope, fence, position, reuse)
                            block = BASE + '\n**ENV-P02** New imported duty.\n' if scope == 'ENV' else 'None.\n'
                            proposed = document(block, scope=scope)
                            if reuse:
                                with self.assertRaisesRegex(ValueError, 'retired local identifier reused'):
                                    parse_document(text, scope)
                                with self.assertRaisesRegex(ValueError, 'retired local identifier reused'):
                                    refresh(text, proposed, sha(text), REPO, 'policies.md', 'b' * 40)
                            else:
                                parse_document(text, scope)
                                updated = refresh(text, proposed, sha(text), REPO, 'policies.md', 'b' * 40)
                                self.assertIn(quotation, updated)
                                self.assertEqual(updated.rsplit(TAIL, 1)[1], text.rsplit(TAIL, 1)[1])
                                parse_document(updated, scope)
                                self.assertEqual(refresh(updated, proposed, sha(updated), REPO,
                                                         'policies.md', 'b' * 40), updated)

    def test_multiple_live_retirement_sections_rejected(self):
        for scope in ('ENV', 'AC'):
            for fence in ('```', '~~~~'):
                with self.subTest(scope=scope, fence=fence):
                    text, _ = self.retirement_history(scope, fence, 'before', False)
                    text = text.replace(TAIL, '## Retired identifiers\n\n| Identifier | Successor |\n'
                                        '|---|---|\n| ' + scope + '-L98 | Retired. |\n\n' + TAIL, 1)
                    with self.assertRaisesRegex(ValueError, 'at most one live Retired identifiers'):
                        parse_document(text, scope)

    def test_retirement_history_full_checker_and_bundle_gate(self):
        ids = {name: 'test-' + tag for tag, name, _, _ in core_parts(CORE)}
        ids.update({'Environment.md': 'test-environment', 'Policies.md': 'test-policies'})
        for fence in ('```', '~~~~'):
            for position in ('before', 'after'):
                for reuse in (False, True):
                    with self.subTest(fence=fence, position=position, reuse=reuse), tempfile.TemporaryDirectory() as d:
                        folder = Path(d)
                        text, _ = self.retirement_history('ENV', fence, position, reuse)
                        self.checker_fixture(folder, text)
                        result = self.run_checker(folder)
                        self.assertEqual(result.returncode, int(reuse), result.stdout + result.stderr)
                        if reuse:
                            self.assertIn('retired local identifier reused', result.stdout)
                            with self.assertRaisesRegex(ValueError, 'retired local identifier reused'):
                                validate(CORE, folder)
                            with self.assertRaisesRegex(SystemExit, 'retired local identifier reused'):
                                build(CORE, folder, ids, masters='https://example.org/masters')
                        else:
                            validate(CORE, folder)
                            bundle = build(CORE, folder, ids, masters='https://example.org/masters')
                            self.assertIn((folder / 'Policies.md').read_text(), bundle)

    def test_retirement_history_full_root_validation(self):
        for fence in ('```', '~~~~'):
            for position in ('before', 'after'):
                for reuse in (False, True):
                    with self.subTest(fence=fence, position=position, reuse=reuse), tempfile.TemporaryDirectory() as d:
                        folder = Path(d)
                        self.checker_fixture(folder, document())
                        roots = folder / 'Roots.md'
                        roots.write_text(roots.read_text().replace('## NEVERTHELESS',
                                         '| AC | organization | test | folder | guide | |\n\n## NEVERTHELESS'))
                        addendum = folder / 'Root Addendum.md'
                        text, _ = self.retirement_history('AC', fence, position, reuse)
                        addendum.write_text(text)
                        if reuse:
                            with self.assertRaisesRegex(ValueError, 'retired local identifier reused'):
                                validate(CORE, folder, addendum, 'AC')
                        else:
                            validate(CORE, folder, addendum, 'AC')

    def test_refresh_quoted_prior_document_before_and_after_active_block(self):
        for fence in ('```', '~~~~'):
            for position in ('before', 'after'):
                for scope, block, local in [('ENV', BASE, entry()), ('AC', 'None.\n', 'None.\n')]:
                    with self.subTest(fence=fence, position=position, scope=scope):
                        old = document(block, local, scope=scope)
                        history = ('## Decision and revision history\n\nPreserved café decision.\n\n'
                                   + fence + 'text\n' + old + fence + '\n\n')
                        anchor = '## Template rules' if position == 'before' else TAIL
                        installed = old.replace(anchor, history + anchor, 1)
                        parse_document(installed, scope)
                        new_block = block if scope == 'AC' else BASE + '\n**ENV-P02** New imported duty.\n'
                        proposed = document(new_block, scope=scope)
                        updated = refresh(installed, proposed, sha(installed), REPO, 'policies.md', 'b' * 40)
                        self.assertIn(history, updated)
                        self.assertEqual(template_block(updated), new_block)
                        self.assertEqual(updated.rsplit(TAIL, 1)[1], installed.rsplit(TAIL, 1)[1])
                        parse_document(updated, scope)
                        self.assertEqual(refresh(updated, proposed, sha(updated), REPO,
                                                 'policies.md', 'b' * 40), updated)

    def test_invalid_refresh_candidate_is_not_written(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            installed, template, output = [folder / name for name in ('installed.md', 'template.md', 'output.md')]
            installed.write_text(document())
            proposed = document(BASE + '\n## OVERRIDES\n\nLegacy instructions.\n')
            template.write_text(proposed)
            result = subprocess.run([sys.executable, '-B', str(CORE / 'tools/update_policies.py'),
                                     str(installed), str(template), str(output), '--expected-sha256', sha(document()),
                                     '--repository', REPO, '--path', 'policies.md', '--commit', COMMIT],
                                    text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('legacy policy sections', result.stderr)
            self.assertFalse(output.exists())
            self.assertEqual(installed.read_text(), document())
            self.assertEqual(template.read_text(), proposed)

    def checker_fixture(self, folder, policy):
        marker = 'E-2026-12-06-01'
        for name in ('Environment.md', 'Roots.md'):
            text = (CORE / 'templates' / name).read_text().replace('E-<YYYY-MM-DD>-01', marker)
            text = text.replace('<comma-separated forms accepted by this environment>', 'company')
            (folder / name).write_text(text)
        policy = policy.replace('# Policies\n', '# Policies\n\n- Environment revision: ' + marker, 1)
        (folder / 'Policies.md').write_text(policy)
        (folder / 'ENVLOG.md').write_text('# Environment Log\n\n## Entries\n\n**' + marker
                                         + '**\n2026-12-06. Owner-approved synthetic test configuration.\n')

    def run_checker(self, folder):
        return subprocess.run([sys.executable, '-B', str(CORE / 'tools/check.py'), str(CORE), str(folder)],
                              text=True, capture_output=True)

    def test_full_checker_accepts_historical_definitions(self):
        for fence in ('```', '~~~~'):
            with self.subTest(fence=fence), tempfile.TemporaryDirectory() as d:
                folder = Path(d)
                old = document(local=entry())
                history = ('## Decision and revision history\n\n' + fence + 'text\n'
                           + old + fence + '\n\n**ENV-L01** Old local instruction.\n\n')
                self.checker_fixture(folder, document(local=entry(), history=history))
                log = folder / 'ENVLOG.md'
                log.write_text(log.read_text() + '\n**ENV-01** Historical owner definition.\n')
                validate(CORE, folder)
                result = self.run_checker(folder)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_full_checker_rejects_active_duplicate_definitions(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            self.checker_fixture(folder, document(local=entry()))
            self.assertEqual(self.run_checker(folder).returncode, 0)
            env = folder / 'Environment.md'
            env.write_text(env.read_text() + '\n**ENV-L01** Duplicate active definition.\n')
            result = self.run_checker(folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('duplicate ENV-L01', result.stdout)

    def test_full_checker_rejects_invalid_active_policy_rules(self):
        for local, history, diagnostic in [
                (entry() + '\n' + entry(), '', 'duplicate rule ENV-L01'),
                (entry('ENV-P02'), '', 'wrong namespace'),
                (entry(), '## Retired identifiers\n\n| Identifier | Successor |\n|---|---|\n'
                          '| ENV-L01 | Retired. |\n\n', 'retired local identifier reused')]:
            with self.subTest(diagnostic=diagnostic), tempfile.TemporaryDirectory() as d:
                folder = Path(d)
                self.checker_fixture(folder, document(local=local, history=history))
                result = self.run_checker(folder)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stdout)

    def test_valid_document_keeps_both_origins(self):
        imported, local = parse_document(document(local=entry()))
        self.assertEqual(list(imported), ['ENV-P01'])
        self.assertEqual(list(local), ['ENV-L01'])
        validate_locals(local, imported, 'ENV', {'AC'})

    def test_template_edit_detected(self):
        with self.assertRaisesRegex(ValueError, 'protected template'):
            parse_document(document().replace('Keep issued originals.', 'Destroy originals.'))

    def test_local_rule_cannot_take_template_identifier(self):
        with self.assertRaisesRegex(ValueError, 'namespace'):
            parse_document(document(local=entry('ENV-P02')))

    def test_duplicate_local_id(self):
        with self.assertRaisesRegex(ValueError, 'duplicate rule'):
            parse_document(document(local=entry() + '\n' + entry()))

    def test_legacy_and_mixed_sections_rejected(self):
        with self.assertRaisesRegex(ValueError, 'legacy'):
            parse_document(document().replace(TAIL, '## COMPLEMENTS\n'))
        with self.assertRaisesRegex(ValueError, 'final'):
            parse_document(document() + '\n## Another section\ntext\n')

    def test_retired_identifier_cannot_return(self):
        history = '## Retired identifiers\n\n| Identifier | Successor |\n|---|---|\n| ENV-L01 | Retired. |\n\n'
        with self.assertRaisesRegex(ValueError, 'retired local'):
            parse_document(document(local=entry(), history=history))

    def test_invalid_provenance(self):
        for old, new in [(COMMIT, 'main'), (REPO, 'http://example.org/templates'),
                         ('policies.md', '../policies.md'), ('Owner instruction 2026-12-06.', 'Draft')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                parse_document(document().replace(old, new))

    def test_non_application_requires_current_target_hash(self):
        inherited = rules(BASE)
        local = rules(entry(operation='Non-application', targets=['ENV-P01'], available=inherited))
        validate_locals(local, inherited, 'ENV')
        with self.assertRaisesRegex(ValueError, 'changed target'):
            validate_locals(local, {'ENV-P01': BASE + 'New condition.\n'}, 'ENV')

    def test_unknown_target(self):
        inherited = rules(BASE)
        local = rules(entry(operation='Replacement', targets=['ENV-P01'], available=inherited))
        with self.assertRaisesRegex(ValueError, 'unknown or retired'):
            validate_locals(local, {}, 'ENV')

    def test_constitution_cannot_be_suspended(self):
        inherited = {'G00-05': '**G00-05** Protected constitutional rule.\n'}
        local = rules(entry(operation='Non-application', targets=['G00-05'], available=inherited))
        with self.assertRaisesRegex(ValueError, 'constitutional'):
            validate_locals(local, inherited, 'ENV')

    def test_same_layer_and_cycles_rejected(self):
        existing = entry()
        available = {'ENV-L01': existing}
        other = entry('ENV-L02', 'Replacement', ['ENV-L01'], available=available)
        with self.assertRaisesRegex(ValueError, 'lower layer'):
            validate_locals(rules(existing + '\n' + other), available, 'ENV')

    def test_overlapping_operations_rejected_but_disjoint_scopes_allowed(self):
        base = rules(BASE)
        a = entry('ENV-L01', 'Replacement', ['ENV-P01'], 'AC', base)
        b = entry('ENV-L02', 'Non-application', ['ENV-P01'], 'BC', base)
        validate_locals(rules(a + '\n' + b), base, 'ENV', {'AC', 'BC'})
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            validate_locals(rules(a + '\n' + b.replace('Scope: BC', 'Scope: *')), base, 'ENV', {'AC', 'BC'})

    def test_root_cannot_escape_its_scope(self):
        local = rules(entry('AC-L01', scope='BC'))
        with self.assertRaisesRegex(ValueError, 'own root'):
            validate_locals(local, {}, 'AC', {'AC', 'BC'})

    def test_root_may_override_environment_local_rule(self):
        env = {'ENV-L01': entry()}
        local = rules(entry('AC-L01', 'Replacement', ['ENV-L01'], 'AC', env))
        validate_locals(local, env, 'AC', {'AC'})

    def test_inactive_status_and_invalid_effective_date_rejected(self):
        for old, new in [('Status: Active', 'Status: Draft'), ('2026-12-06', '2026-02-30')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                validate_locals(rules(entry().replace(old, new)), {}, 'ENV')

    def test_all_operations_valid_without_per_rule_approval_field(self):
        for scope, ident, coverage in [('ENV', 'ENV-L01', '*'), ('AC', 'AC-L01', 'AC')]:
            for operation in ('Addition', 'Replacement', 'Non-application'):
                with self.subTest(scope=scope, operation=operation):
                    available = {'ENV-P01': BASE}
                    targets = [] if operation == 'Addition' else ['ENV-P01']
                    text = entry(ident, operation, targets, coverage, available)
                    self.assertNotIn('Owner approval:', text)
                    validate_locals(rules(text), available, scope, {'AC'})

    def test_refresh_preserves_local_tail_and_history_and_is_idempotent(self):
        history = '## Decision and revision history\n\n2026-11-01: legacy ENV-P99 was approved.\n\n'
        installed = document(local=entry(), history=history)
        proposed = document(BASE + '\n**ENV-P02** A new imported requirement.\n')
        updated = refresh(installed, proposed, sha(installed), REPO, 'policies.md', 'b' * 40)
        self.assertEqual(updated.split(TAIL)[1], installed.split(TAIL)[1])
        self.assertIn(history, updated)
        self.assertEqual(refresh(updated, proposed, sha(updated), REPO, 'policies.md', 'b' * 40), updated)
        parse_document(updated)

    def test_refresh_refuses_stale_snapshot(self):
        with self.assertRaisesRegex(ValueError, 'changed since'):
            refresh(document(), document(), '0' * 64, REPO, 'policies.md', COMMIT)

    def test_refresh_refuses_changed_and_removed_override_targets(self):
        imported = rules(BASE)
        installed = document(local=entry(operation='Replacement', targets=['ENV-P01'], available=imported))
        for proposed in [document(BASE.replace('Keep', 'Retain')), document('None.\n')]:
            with self.subTest(proposed=proposed), self.assertRaisesRegex(ValueError, 'changed or removed'):
                refresh(installed, proposed, sha(installed), REPO, 'policies.md', COMMIT)

    def test_refresh_cannot_overwrite_input_or_existing_output(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            installed, template = p / 'installed.md', p / 'template.md'
            installed.write_text(document())
            template.write_text(document())
            result = subprocess.run([sys.executable, '-B', str(CORE / 'tools/update_policies.py'),
                                     str(installed), str(template), str(installed), '--expected-sha256', sha(document()),
                                     '--repository', REPO, '--path', 'policies.md', '--commit', COMMIT], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(installed.read_text(), document())

    def test_history_excluded_but_final_tail_remains_active(self):
        text = document(local=entry(), history='## Decision and revision history\n\nOld ENV-P99.\n\n')
        self.assertNotIn('ENV-P99', active_text(text))
        self.assertIn('ENV-L01', active_text(text))

    def test_wrong_root_identifier_rejected(self):
        with self.assertRaisesRegex(ValueError, 'namespace'):
            parse_document(document('None.\n', entry('BC-L01', scope='BC'), scope='AC'), 'AC')

    def test_literal_prior_document_preserved_without_active_legacy_rules(self):
        prior = document().replace(TAIL, '## COMPLEMENTS\n')
        history = '## Decision and revision history\n\n~~~~text\n' + prior + '~~~~\n\n'
        installed = document(local=entry(), history=history)
        parse_document(installed)
        updated = refresh(installed, document(BASE + '\n**ENV-P02** New rule.\n'),
                          sha(installed), REPO, 'policies.md', 'c' * 40)
        self.assertIn(history, updated)
        parse_document(updated)

    def test_full_validation_checks_active_guide_citations(self):
        with tempfile.TemporaryDirectory() as d:
            env = Path(d)
            (env / 'Policies.md').write_text(document(local=entry()))
            (env / 'Roots.md').write_text('| AC | organization | account | folder | guide | |\n')
            guide = env / 'guide.md'
            guide.write_text('Apply ENV-L01.\n\n## Reconciliation history\n\nOld ENV-P99.\n')
            validate(CORE, env, guides=[guide])
            guide.write_text('Apply ENV-P99.\n')
            with self.assertRaisesRegex(ValueError, 'unresolved active'):
                validate(CORE, env, guides=[guide])


if __name__ == '__main__':
    unittest.main()
