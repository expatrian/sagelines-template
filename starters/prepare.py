"""Prepare a new local Sagelines draft. Requires Python 3.9+; no network or credentials."""
import argparse
from pathlib import Path
import re
import shutil
import tempfile
import subprocess
import hashlib

HERE = Path(__file__).resolve().parent
CORE = HERE.parent / 'core'
COMPANY = ['01 Corporate', '02 Finance', '03 Work', '04 Operations', '05 Brand', '06 Planning']
PERSONAL = ['01 Identity', '02 Finance', '03 Legal', '04 Property', '05 Health',
            '06 Travel', '07 Family', '08 Projects', '09 Media']


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def prepare_root(parent, kind, templates):
    root = parent / kind
    records = root / '90 Agent Records'
    guidelines = records / 'Guidelines'
    folders = ['00 Inbox/Automatic', '00 Inbox/Manual', '90 Agent Records/Runs',
               '98 Pending Transfer', '99 Archive', *(['01 Corporate/Compliance',
               '01 Corporate/Ownership'] + COMPANY if kind == 'Company' else PERSONAL)]
    for name in folders:
        (root / name).mkdir(parents=True, exist_ok=True)
    guidelines.mkdir()
    for name in ('Notifications.txt', 'Improvement Reports.txt'):
        put(records / name, '')
    put(records / 'README.md', '# Agent records\n\n[Root Guide](<Root Guide.md>)\n')
    guide = (templates / 'Root Guide.md').read_text(encoding='utf-8')
    guide = guide.replace('Kind: <organization or personal>', 'Kind: ' + ('organization' if kind == 'Company' else 'personal'))
    if kind == 'Personal':
        guide = guide.replace(' | Jurisdiction: <registered jurisdiction for an organization; for a personal root, include this field only if Personal.md records it>', '')
        guide = re.sub(r'## Ownership organogram\n.*?(?=## Agent records)', '', guide, flags=re.S)
        guide = re.sub(r'## Due diligence\n.*?(?=## Reconciliation history)', '', guide, flags=re.S)
        shutil.copyfile(templates / 'Personal.md', guidelines / 'Personal.md')
    else:
        shutil.copyfile(CORE / 'schemas/Obligations Register.csv',
                        root / '01 Corporate/Compliance/TAG - Obligations Register (AI).csv')
    put(records / 'Root Guide.md', guide)
    shutil.copyfile(templates / 'Root Addendum.md', guidelines / 'Root Addendum.md')


def prepare(mode, destination, source_commit=None):
    if source_commit is None:
        result = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=HERE.parent, capture_output=True, text=True)
        source_commit = result.stdout.strip() if result.returncode == 0 else None
        if source_commit:
            dirty = subprocess.run(['git', 'status', '--porcelain', '--', 'core', 'starters'], cwd=HERE.parent, capture_output=True, text=True)
            if dirty.returncode != 0 or dirty.stdout.strip():
                source_commit = None  # An unpublished working copy is not pinned provenance.
    if source_commit is not None and not re.fullmatch(r'[0-9a-f]{40}', source_commit):
        raise ValueError('source commit must be a 40-character Git SHA')
    destination = destination.expanduser().resolve()
    if destination.is_relative_to(HERE.parent):
        raise ValueError('Choose an output directory outside the template checkout.')
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(f'Output already exists: {destination}')
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        stage = Path(temporary)
        templates = CORE / 'templates'
        project = stage / 'Sagelines'
        config = project / 'env/config'
        data = project / 'env/data'
        config.mkdir(parents=True)
        shutil.copytree(CORE, project / 'core', ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        for name in ('Environment.md', 'ENVLOG.md', 'Roots.md'):
            shutil.copyfile(templates / name, config / name)
        shutil.copyfile(HERE / 'Policies.md', config / 'Policies.md')
        for name in ('History', 'Runs', 'Due Diligence/People', 'Due Diligence/Entities'):
            (data / name).mkdir(parents=True, exist_ok=True)
        if mode in ('company', 'both'):
            for name in ('Due Diligence Register.csv', 'Copy Register.csv'):
                shutil.copyfile(CORE / 'schemas' / name, data / 'Due Diligence' / name)
            shutil.copyfile(CORE / 'schemas/Company Facts.csv', data / 'Company Facts.csv')
        for kind in (('Personal', 'Company') if mode == 'both' else (mode.title(),)):
            prepare_root(stage, kind, templates)
        if source_commit:
            policies = [config / 'Policies.md', *stage.glob('*/90 Agent Records/Guidelines/Root Addendum.md')]
            for policy in policies:
                text = policy.read_text(encoding='utf-8').replace('<40-character commit SHA>', source_commit).replace('<template repository URL>', 'https://github.com/expatrian/sagelines-template')
                put(policy, text)
        # Claim the new name only after generation succeeds. Never remove an existing directory.
        destination.mkdir()
        for part in stage.iterdir():
            part.rename(destination / part.name)



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('personal', 'company', 'both'))
    parser.add_argument('output', type=Path, help='a new private directory outside this repository')
    parser.add_argument('--source-commit', help='verified source commit when using a ZIP distribution')
    args = parser.parse_args()
    try:
        prepare(args.mode, args.output, args.source_commit)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot prepare draft: {error}\n')
    print('Draft created. Complete the Drive setup and verification in starters/Setup.md.')
