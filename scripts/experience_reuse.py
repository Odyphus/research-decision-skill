#!/usr/bin/env python3
"""Select attributed methods; bind/check local artifact bytes without executing tools."""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
TASKS = ('independent-units', 'design-contrast', 'audit-results',
         'scope-claims', 'reuse-failures', 'explain-reasoning')
CATALOG_PATH = ROOT / 'references/reused-experience.json'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def validate_catalog(data: dict) -> dict:
    require(type(data) is dict and type(data.get('schema_version')) is int
            and data['schema_version'] == 1, 'Unknown experience catalog')
    date.fromisoformat(data['curated_on'])
    require(data.get('status') == 'attributed_project_recipes_not_human_expert_validated', 'Unsupported source status')
    sources, cards = data['sources'], data['cards']
    require(type(sources) is list and sources and type(cards) is list and cards, 'Empty experience catalog')
    source_ids, card_ids = set(), set()
    for source in sources:
        for field in ('id', 'repository', 'path', 'locator', 'lineage', 'independence_group', 'copyright'):
            require(isinstance(source[field], str) and source[field].strip(), f'Missing source {field}')
        require(source['id'] not in source_ids, 'Duplicate experience source')
        source_ids.add(source['id'])
        require(re.fullmatch(r'[0-9a-f]{40}', source['commit']) is not None, 'Source must pin a commit')
        require(re.fullmatch(r'[0-9a-f]{64}', source['source_sha256']) is not None, 'Invalid source digest')
        expected_url = f'https://github.com/{source["repository"]}/blob/{source["commit"]}/{quote(source["path"])}'
        require(source['url'] == expected_url, 'Source URL does not match pinned path')
        require(source['license'] == 'MIT' and source['license_url'].startswith(
            f'https://github.com/{source["repository"]}/blob/{source["commit"]}/'), 'Missing pinned source license')
        require(source['evidence_role'] == 'method_only' and source['expert_validation'] == 'not_established',
                'A project recipe must not become scientific validation')
        date.fromisoformat(source['inspected_on'])
    for card in cards:
        require(card['id'] not in card_ids, 'Duplicate experience card')
        card_ids.add(card['id'])
        require(card['task'] in TASKS, 'Unknown experience task')
        require(type(card['source_ids']) is list and card['source_ids']
                and set(card['source_ids']) <= source_ids, 'Unknown experience source reference')
        for field in ('title', 'upstream_principle', 'application', 'discriminating_check', 'limits', 'example', 'counterexample'):
            require(isinstance(card[field], str) and card[field].strip(), f'Missing experience {field}')
        require(type(card['needed_context']) is list and card['needed_context']
                and all(isinstance(x, str) and x.strip() for x in card['needed_context']), 'Missing applicability context')
    require({c['task'] for c in cards} == set(TASKS), 'An experience task has no recipe')
    return {'valid': True, 'reused_sources': len(sources), 'reused_cards': len(cards),
            'verification': 'catalog_structure_only_not_source_truth'}


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    validate_catalog(data)
    return data


def select(task: str, catalog: dict | None = None) -> dict:
    require(task in TASKS, f'Unknown experience task: {task}')
    catalog = load_catalog() if catalog is None else catalog
    validate_catalog(catalog)
    cards = [c for c in catalog['cards'] if c['task'] == task]
    used = {sid for card in cards for sid in card['source_ids']}
    return {'task': task, 'cards': cards,
            'sources': [s for s in catalog['sources'] if s['id'] in used],
            'status': 'method_guidance_only', 'live_source_check': False,
            'upstream_installation_required': False}


def _project(root: Path) -> Path:
    # Match the existing portable/state helpers: readable Windows sandbox
    # paths may deny the native handle query used only by strict realpath.
    root = root.resolve()
    require(root.is_dir(), 'Project root must be a directory')
    return root


def _path(root: Path, path: Path) -> Path:
    candidate = path if path.is_absolute() else root / path
    candidate = candidate.resolve()
    require(candidate.is_relative_to(root), 'Artifact path leaves the project root')
    return candidate


def _artifact(root: Path, path: Path, role: str) -> dict:
    file = _path(root, path)
    require(file.is_file(), f'Missing {role} artifact: {path}')
    return {'path': file.relative_to(root).as_posix(), 'role': role,
            'sha256': digest(file), 'bytes': file.stat().st_size}


def bind(root: Path, task: str, context: Path, inputs: list[Path], outputs: list[Path],
         provider: str, receipt: Path) -> dict:
    root = _project(root)
    selected = select(task)
    require(inputs and outputs, 'Both input and output artifacts are required')
    require(isinstance(provider, str) and provider.strip(), 'Provider label is required')
    target = _path(root, receipt)
    relative = target.relative_to(root)
    require(not any(part in ('.research-decision', '.research-exploration') for part in target.parts),
            'Receipt must stay outside the six-file state store')
    require(not target.exists(), 'Receipt exists; nothing overwritten')
    records = [_artifact(root, context, 'context')]
    records += [_artifact(root, p, 'input') for p in inputs]
    records += [_artifact(root, p, 'output') for p in outputs]
    paths = [r['path'] for r in records]
    require(len(paths) == len(set(paths)), 'Context, inputs and outputs must be distinct files')
    require(relative.as_posix() not in paths, 'Receipt cannot replace an artifact')
    data = {
        'format_version': 1, 'scope': 'artifact_binding_only', 'task': task,
        'project_root': str(root), 'catalog_sha256': digest(CATALOG_PATH),
        'recipe_ids': [c['id'] for c in selected['cards']],
        'method_source_ids': [s['id'] for s in selected['sources']],
        'context': records[0], 'inputs': [r for r in records if r['role'] == 'input'],
        'outputs': [r for r in records if r['role'] == 'output'],
        'provider': {'label': provider, 'identity_status': 'caller_reported'},
        'created_at': datetime.now(timezone.utc).isoformat(),
    }
    # Receipts are immutable snapshots, not an additional project-state database.
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    return verify(root, target)


def verify(root: Path, receipt: Path) -> dict:
    root = _project(root)
    path = _path(root, receipt)
    data = json.loads(path.read_text(encoding='utf-8'))
    fields = {'format_version', 'scope', 'task', 'project_root', 'catalog_sha256', 'recipe_ids',
              'method_source_ids', 'context', 'inputs', 'outputs', 'provider', 'created_at'}
    require(type(data) is dict and set(data) == fields and type(data['format_version']) is int
            and data['format_version'] == 1, 'Unknown receipt format')
    require(data['scope'] == 'artifact_binding_only', 'Receipt cannot certify scientific validity')
    require(data['project_root'] == str(root), 'Receipt belongs to a different project root')
    require(data['catalog_sha256'] == digest(CATALOG_PATH), 'Recipe catalog changed; review and bind anew')
    selected = select(data['task'])
    require(data['recipe_ids'] == [c['id'] for c in selected['cards']]
            and data['method_source_ids'] == [s['id'] for s in selected['sources']], 'Receipt recipe identity mismatch')
    require(type(data['provider']) is dict and set(data['provider']) == {'label', 'identity_status'}
            and isinstance(data['provider']['label'], str) and data['provider']['label'].strip()
            and data['provider']['identity_status'] == 'caller_reported', 'Provider identity is not attested')
    require(datetime.fromisoformat(data['created_at']).tzinfo is not None, 'Receipt time must include timezone')
    require(type(data['inputs']) is list and data['inputs'] and type(data['outputs']) is list
            and data['outputs'], 'Receipt is missing inputs or outputs')
    records = [(data['context'], 'context')]
    records += [(r, 'input') for r in data['inputs']]
    records += [(r, 'output') for r in data['outputs']]
    seen = set()
    for record, role in records:
        require(type(record) is dict and set(record) == {'path', 'role', 'sha256', 'bytes'}, 'Invalid artifact binding')
        require(isinstance(record['path'], str) and record['path'] not in seen, 'Duplicate artifact binding')
        seen.add(record['path'])
        require(type(record['bytes']) is int and record['bytes'] >= 0, 'Invalid artifact size')
        current = _artifact(root, Path(record['path']), role)
        require(record == current, f'Stale or mismatched {role}: {record["path"]}')
    require(path.relative_to(root).as_posix() not in seen, 'Receipt cannot also be an artifact')
    return {'status': 'unchanged_review_required', 'task': data['task'],
            'recipe_ids': data['recipe_ids'], 'checked_artifacts': len(records),
            'verification': 'artifact_bytes_and_context_only', 'scientific_validity': 'not_assessed',
            'execution_attestation': 'not_provided', 'receipt': str(path)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    choice = commands.add_parser('select', help='Read a matching bundled recipe; no installation or network')
    choice.add_argument('--task', choices=TASKS, required=True)
    make = commands.add_parser('bind', help='Bind existing local files; does not run or certify an analysis')
    make.add_argument('--root', type=Path, required=True)
    make.add_argument('--task', choices=TASKS, required=True)
    make.add_argument('--context', type=Path, required=True)
    make.add_argument('--input', type=Path, action='append', required=True)
    make.add_argument('--output', type=Path, action='append', required=True)
    make.add_argument('--provider', required=True)
    make.add_argument('--receipt', type=Path, required=True)
    check = commands.add_parser('verify', help='Recheck a receipt against current files and catalog')
    check.add_argument('--root', type=Path, required=True)
    check.add_argument('--receipt', type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'select':
            result = select(args.task)
        elif args.command == 'bind':
            result = bind(args.root, args.task, args.context, args.input, args.output, args.provider, args.receipt)
        else:
            result = verify(args.root, args.receipt)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(1, f'Experience reuse failed: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
