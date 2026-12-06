"""Regression checks for module headers, catalogue entries and brand language annotations."""
import csv
import os
import subprocess
from pathlib import Path
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE / 'tools'))

from build_bundle import personal_release, write_bundle
from check import check_catalogue, module_header
from check_brand import check as check_brand


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_bundle_output_aliases_and_refresh(self):
        core = self.folder / 'core'
        env = self.folder / 'config'
        (core / 'modules').mkdir(parents=True)
        env.mkdir()
        ids = self.folder / 'ids.json'
        personal = self.folder / 'Personal.md'
        inputs = [ids, personal, core / 'README.md', core / 'CHANGELOG.md',
                  core / 'modules' / '00 Constitution.md',
                  *(env / name for name in ('Environment.md', 'Policies.md', 'Roots.md', 'ENVLOG.md'))]
        for source in inputs:
            source.write_bytes(b'preserve this input')
        for output in [*inputs, env / '..' / 'ids.json']:
            with self.subTest(output=output), self.assertRaisesRegex(ValueError, 'bundle output'):
                write_bundle(output, 'new bundle', core, env, ids, personal)
        self.assertTrue(all(source.read_bytes() == b'preserve this input' for source in inputs))
        output = self.folder / 'Sagelines.md'
        write_bundle(output, 'initial bundle', core, env, ids)
        original = output.stat()
        write_bundle(output, 'short', core, env, ids, personal)
        self.assertEqual(output.read_bytes(), b'short')
        self.assertTrue(os.path.samestat(original, output.stat()))

    def test_separate_personal_staging_output(self):
        core, env, stage = (self.folder / name for name in ('core', 'config', 'stage'))
        for folder in (core, env, stage):
            folder.mkdir()
        ids = self.folder / 'ids.json'
        ids.write_text('{}')
        target = stage / 'personal.md'
        write_bundle(target, 'staged bundle', core, env, ids)
        self.assertEqual(target.read_text(), 'staged bundle')
        with self.assertRaisesRegex(ValueError, 'existing Personal.md'):
            write_bundle(target, 'replacement', core, env, ids)
        for folder in (core, env, self.folder / '90 Agent Records' / 'Guidelines'):
            folder.mkdir(parents=True, exist_ok=True)
            reserved = folder / 'Personal.md'
            with self.assertRaisesRegex(ValueError, 'source location'):
                write_bundle(reserved, 'replacement', core, env, ids)
            self.assertFalse(reserved.exists())
        original = self.folder / 'Personal.md'
        original.write_text('private source')
        alias = stage / 'other.md'
        os.link(original, alias)
        with self.assertRaisesRegex(ValueError, 'aliases'):
            write_bundle(alias, 'replacement', core, env, ids)
        self.assertEqual(original.read_text(), 'private source')

    def check_bundle_link(self, make_link):
        source = self.folder / 'ids.json'
        source.write_text('{}', encoding='utf-8')
        output = self.folder / 'Sagelines.md'
        try:
            make_link(source, output)
        except (NotImplementedError, OSError) as error:
            self.skipTest(f'File links unavailable on this filesystem: {error}')
        with self.assertRaisesRegex(ValueError, 'bundle output aliases ids.json'):
            write_bundle(output, 'bundle', self.folder, self.folder, source)
        self.assertEqual(source.read_bytes(), b'{}')

    def test_bundle_output_symbolic_link(self):
        self.check_bundle_link(lambda source, link: link.symlink_to(source))

    def test_bundle_output_hard_link(self):
        self.check_bundle_link(os.link)

    def test_personal_revision_history(self):
        first, reset, current = 'P-2001-02-01-01', 'P-2001-02-02-01', 'P-2001-02-03-02'
        def personal(marker, entries, note=''):
            header = f'# Personal\n\n- Personal revision: {marker}\n\n## Revisions\n'
            return header + ''.join(f'\n**{entry}**\nRecorded owner decision.\n' for entry in entries) + note
        pair = f'Historical sequence break: {first} -> {reset}\n'
        self.assertEqual(personal_release(personal(first, [first])), first)
        self.assertEqual(personal_release(personal(current, [first, current])), current)
        self.assertEqual(personal_release(personal(current, [first, reset, current], pair)), current)
        invalid = [
            personal(current, [first]), personal(first, [first, current]), personal(current, []),
            personal(current, [first, first, current]), personal(current, [first, reset, current]),
            personal(current, [first, reset, current]).replace(f'**{current}**', pair + f'**{current}**'),
            personal(current, [first, current], pair), personal(reset, [first, reset], pair),
            personal(current, [first, 'P-2001-02-30-01', current]),
            personal(current, [first, current]).replace('## Revisions', '## Old decisions'),
            personal(current, [first, current]).replace('## Revisions', '## Revisions\n## Revisions'),
            personal(current, [first, current]).removesuffix('Recorded owner decision.\n'),
            personal(current, [first]) + '## Other\n' + f'**{current}**\nOwner decision.\n',
        ]
        for source in invalid:
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, 'G00-47'):
                personal_release(source)

    def test_root_account_separation(self):
        env = (CORE / 'templates' / 'Environment.md').read_text(encoding='utf-8')
        header = '|---|---|---|---|---|---|---|'
        orgs = [f'| {tag} | company | Example {tag} | Testland | | None | Example {tag} |'
                for tag in ('A', 'B')]
        env = env.replace(header, '\n'.join([header, *orgs]), 1)
        for name in ('Environment.md', 'Policies.md', 'ENVLOG.md'):
            source = env if name == 'Environment.md' else (CORE / 'templates' / name).read_text(encoding='utf-8')
            if name == 'Policies.md':
                source = source.replace('<template repository URL>', 'https://example.org/templates').replace('<40-character commit SHA>', 'a' * 40).replace('<owner, actual decision reference and date>', 'Test owner decision 2026-01-15')
            (self.folder / name).write_text(source.replace('E-<YYYY-MM-DD>-01', 'E-2026-01-15-01'), encoding='utf-8')
        template = (CORE / 'templates' / 'Roots.md').read_text(encoding='utf-8')
        template = template.replace('E-<YYYY-MM-DD>-01', 'E-2026-01-15-01')
        def row(tag, kind, account):
            url = 'https://drive.google.com'
            personal = f'{url}/file/d/test-{tag}-personal/view' if kind == 'personal' else ''
            return (f'| {tag} | {kind} | {account} | {url}/drive/folders/test-{tag}-guidelines '
                    f'| {url}/file/d/test-{tag}-guide/view | {personal} |')
        for org_account, personal_account, expect_error in [('shared@example.invalid', 'private@example.invalid', False),
                                                            ('shared@example.invalid', ' SHARED@example.invalid ', True),
                                                            ('Drive-A1', 'Drive-a1', False), ('Drive-A1', 'Drive-A1', True)]:
            rows = [row('A', 'organization', org_account),
                    row('B', 'organization', org_account), row('P', 'personal', personal_account)]
            for order in (rows, list(reversed(rows))):
                with self.subTest(account=personal_account, first=order[0]):
                    (self.folder / 'Roots.md').write_text(template.replace('## NEVERTHELESS', '\n'.join(order) + '\n\n## NEVERTHELESS'), encoding='utf-8')
                    result = subprocess.run([sys.executable, '-B', str(CORE / 'tools/check.py'), str(CORE),
                                             str(self.folder)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, int(expect_error), result.stdout + result.stderr)
                    if expect_error:
                        self.assertIn('personal (P) and organization (A, B) roots share a registered Drive account (G00-44)',
                                      result.stdout)

    def test_constitution_dependency_value(self):
        filename = '00 Constitution.md'
        source = (CORE / 'modules' / filename).read_text(encoding='utf-8')
        for value in ('none', 'unknown', 'NONE', 'none plus text', 'G00'):
            with self.subTest(value=value):
                problems = []
                module_header(source.replace('- Depends on: none', f'- Depends on: {value}', 1), filename, problems)
                expected = [] if value == 'none' else [f'{filename}: G00 Depends on must be none (G00-30)']
                self.assertEqual(problems, expected)

    def test_introductory_header(self):
        filename = '14 Templates.md'
        source = (CORE / 'modules' / filename).read_text(encoding='utf-8')
        dependency = next(line for line in source.splitlines(True) if line.startswith('- Depends on:'))
        relocated = source.replace(dependency, '').replace('## Scope\n', '## Scope\n\n' + dependency)
        for invalid in (source.replace(dependency, ''), relocated,
                        source.replace(dependency, dependency * 2),
                        source.replace(dependency, '').replace('- Set: ', dependency + '- Set: ')):
            with self.subTest(header=invalid.split('## Scope')[0]):
                problems = []
                module_header(invalid, filename, problems)
                self.assertTrue(problems)
        problems = []
        module_header(source, filename, problems)
        self.assertEqual(problems, [])

    def test_revision_log_header(self):
        filename = 'CHANGELOG.md'
        source = (CORE / filename).read_text(encoding='utf-8')
        problems = []
        module_header(source, filename, problems)
        self.assertEqual(problems, [])
        for invalid in (source.replace('- Set:', '- Applies to: all roots\n- Set:', 1),
                        source.replace('- Depends on: G00', '- Depends on: none', 1)):
            with self.subTest(header=invalid.split('## Scope')[0]):
                problems = []
                module_header(invalid, filename, problems)
                self.assertTrue(problems)

    def catalogue(self, lead='60 days', *, records=None, omit_column=None, extra_columns=()):
        template = (CORE / 'templates' / 'Environment.md').read_text(encoding='utf-8')
        content = template.replace('Verified <YYYY-MM-DD>', 'Verified 2026-01-01')
        content = content.replace('<comma-separated forms accepted by this environment>', 'LLC, BC')
        content = content.replace('| Catalogue jurisdiction | Covers |\n|---|---|',
                                  '| Catalogue jurisdiction | Covers |\n|---|---|\n| Testland | Testland |')
        prefix, table = content.rsplit('\n| ID |', 1)
        headings = ['ID'] + [cell.strip() for cell in table.splitlines()[0].strip().strip('|').split('|')]
        columns = [name for name in headings if name != omit_column] + list(extra_columns)
        values = {'ID': 'OB-T-01', 'Jurisdiction': 'Testland', 'Authority': 'Test Registry',
                  'Obligation': 'Annual return', 'Role': 'registry', 'Period type': 'calendar year',
                  'Trigger events': '', 'Reads': 'Own period', 'Condition': 'always', 'Due-date rule': '31 March',
                  'Lead time': lead, 'Evidence': 'Receipt (authority_record)', 'Source': 'Act', 'Status': 'Verified'}
        lines = ['| ' + ' | '.join(columns) + ' |', '|' + '|'.join(['---'] * len(columns)) + '|']
        for changes in ([{}] if records is None else records):
            row = {**values, **changes}
            lines.append('| ' + ' | '.join(row.get(name, '') for name in columns) + ' |')
        content = prefix + '\n' + '\n'.join(lines) + '\n'
        (self.folder / 'Environment.md').write_text(content, encoding='utf-8')
        problems = []
        check_catalogue(CORE, self.folder, problems)
        return problems

    def test_valid_lead_times(self):
        for value in ('0', '0 days', '1 day', '60 days'):
            with self.subTest(value=value):
                self.assertEqual(self.catalogue(value), [])

    def test_invalid_lead_times(self):
        for value in ('', '-1 days', '1.5 days', 'soon', '2 weeks'):
            with self.subTest(value=value):
                errors = self.catalogue(value)
                self.assertTrue(any('OB-T-01' in error and 'Lead time' in error for error in errors), errors)

    def test_each_required_column(self):
        names = ('ID', 'Jurisdiction', 'Authority', 'Obligation', 'Role', 'Period type', 'Trigger events',
                 'Reads', 'Condition', 'Due-date rule', 'Lead time', 'Evidence', 'Source', 'Status')
        for name in names:
            with self.subTest(column=name):
                self.assertIn(f'ENV-13: catalogue has no {name} column', self.catalogue(omit_column=name))

    def test_duplicate_full_id_names_both_rows(self):
        rows = [{'Condition': 'legal_form = LLC'}, {'ID': 'OB-T-02'}, {'Condition': 'legal_form = BC'}]
        self.assertEqual(self.catalogue(records=rows),
                         ['ENV-13 OB-T-01: duplicate full identifier in catalogue rows 1 and 3'])

    def test_distinct_lettered_variants(self):
        rows = [{'ID': 'OB-T-01a', 'Condition': 'legal_form = LLC'},
                {'ID': 'OB-T-01b', 'Condition': 'legal_form = BC'}]
        self.assertEqual(self.catalogue(records=rows), [])
        rows[1]['Condition'] = 'legal_form = LLC'
        self.assertIn('ENV-13: variants overlap (OB-T-01a, OB-T-01b)', self.catalogue(records=rows))
        rows[1] = {'ID': 'OB-T-01a', 'Condition': 'legal_form = BC'}
        self.assertEqual(self.catalogue(records=rows),
                         ['ENV-13 OB-T-01a: duplicate full identifier in catalogue rows 1 and 2'])

    def test_required_values(self):
        for name in ('Jurisdiction', 'Authority', 'Obligation', 'Due-date rule', 'Source'):
            with self.subTest(column=name):
                self.assertIn(f'ENV-13 OB-T-01: Verified entry needs {name} (catalogue row 1)',
                              self.catalogue(records=[{name: '   '}]))
        for value in ('', 'different period'):
            with self.subTest(reads=value):
                self.assertTrue(any('OB-T-01' in msg and 'Reads must be' in msg
                                    for msg in self.catalogue(records=[{'Reads': value}])))

    def test_optional_and_duplicate_headings(self):
        self.assertEqual(self.catalogue('0 days', extra_columns=('Verification date',)), [])
        self.assertEqual(self.catalogue(extra_columns=('Authority',)), ['ENV-13: duplicate Authority column'])

    def test_heading_words_in_data_and_alternate_reference_period(self):
        rows = [{'Authority': 'ID', 'Obligation': 'Condition', 'Reads': 'Last financial year ending before the due date'}]
        self.assertEqual(self.catalogue(records=rows), [])

    def test_detached_catalogue_rows(self):
        self.assertEqual(self.catalogue(records=[{}, {'ID': 'OB-T-02'}]), [])
        environment = self.folder / 'Environment.md'
        content = environment.read_text(encoding='utf-8').replace('\n| OB-T-02', '\n\n| OB-T-02')
        environment.write_text(content, encoding='utf-8')
        problems = []
        check_catalogue(CORE, self.folder, problems)
        self.assertIn('ENV-13 OB-T-02: catalogue rows are separated from their header', problems)

    def brand(self, name, folder='Logos/Logo', legacy='0', qualifier=''):
        def write_csv(filename, header, row):
            path = self.folder / filename
            with path.open('w', encoding='utf-8', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(header.split(','))
                writer.writerow(row)
            return path

        listing = write_csv('listing.csv', 'company,path,name,is_folder,width,height,unchanged_legacy',
                            ['T', f'{folder}/{name}', name, '0', '', '', legacy])
        brands = write_csv('brands.csv', 'company,brand,extra_qualifiers', ['T', 'Test', qualifier])
        return check_brand(CORE / 'schemas' / 'Brand Vocabulary.csv', listing, brands)

    def test_bare_language_annotations(self):
        for label in ('ES', 'de', 'eng', 'pt-BR', 'zh-Hant-TW'):
            with self.subTest(label=label):
                errors = self.brand(f'Test - Logo ({label}) (Editable).svg')
                self.assertEqual([e[2] for e in errors], ['G18-07'])
                self.assertIn('G13-21', errors[0][3])

    def test_typed_and_provenance_annotations(self):
        for label in ('Language - ES', 'Translation - EN', 'Certified Translation - PT', 'AI', 'Editable'):
            with self.subTest(label=label):
                self.assertEqual(self.brand(f'Test - Logo ({label}).svg'), [])

    def test_registered_qualifier(self):
        self.assertEqual(self.brand('Test - Logo - Regional (ES) (Editable).svg', qualifier='Regional (ES)'), [])

    def test_package_annotation_precedes_date(self):
        findings = self.brand('Test - Brand Package (ES) - 2026-01-01.zip', folder='Source')
        self.assertEqual([f[2] for f in findings], ['G18-07'])

    def test_legacy_placement(self):
        self.assertEqual(self.brand('Test - Logo (ES).svg', legacy='1'), [])
        findings = self.brand('Test - Logo (ES).svg', folder='Materials/Banners', legacy='1')
        self.assertEqual([f[2] for f in findings], ['G18-02'])


if __name__ == '__main__':
    unittest.main()
