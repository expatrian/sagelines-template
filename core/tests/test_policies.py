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
            + '\n- Rationale: Verified local need.\n- Owner approval: Owner instruction 2026-12-06.'
            + '\n- Effective: 2026-12-06\n- Status: Active\n- Reviewed targets: ' + reviewed
            + '\n- Reviewed revision: ' + ('v12.0 / test revision' if targets else 'None')
            + '\n\nThe approved local requirement applies within its stated scope.\n')


class PolicyTests(unittest.TestCase):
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

    def test_incomplete_approval_not_activated(self):
        for old, new in [('Status: Active', 'Status: Draft'), ('2026-12-06', '2026-02-30'),
                         ('Owner instruction', 'Pending')]:
            with self.subTest(new=new), self.assertRaises(ValueError):
                validate_locals(rules(entry().replace(old, new)), {}, 'ENV')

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
