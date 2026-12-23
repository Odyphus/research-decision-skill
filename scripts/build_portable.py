#!/usr/bin/env python3
"""Export the same Skill into documented host layouts; never install or overwrite."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
NAME = 'research-decision-skill'
TARGETS = {
    'codex': '.agents/skills',
    'claude-code': '.claude/skills',
    'copilot': '.github/skills',
    'cursor': '.cursor/skills',
    'gemini-cli': '.gemini/skills',
    'generic': '',
}
DIRECTORIES = ('agents', 'examples', 'references', 'schemas', 'scripts', 'templates', 'evals', 'tests')
TOP_FILES = ('SKILL.md', 'README.md', 'INSTALL.md', 'QUICKSTART.md', 'PRODUCT_INTRO.md',
             'CHANGELOG.md', 'CITATION.cff', 'LICENSE', 'NOTICE',
             'LICENSE_AND_ATTRIBUTION.md', 'THIRD_PARTY_NOTICES.md')
EXTENSIONS = {'.md', '.json', '.jsonl', '.py', '.yaml', '.yml', '.cff'}


def package_files(root: Path = ROOT) -> list[Path]:
    root = root.resolve()
    paths = [root / name for name in TOP_FILES]
    for name in DIRECTORIES:
        directory = root / name
        if directory.is_symlink():
            raise ValueError(f'Package directory cannot be a symlink: {name}')
        for path in directory.rglob('*') if directory.exists() else []:
            if '__pycache__' in path.parts:
                continue
            if path.is_symlink():
                raise ValueError(f'Package cannot contain symlinks: {path.relative_to(root)}')
            if path.is_file() and (path.suffix in EXTENSIONS or
                                   path.relative_to(root).as_posix() == 'examples/good/split-demo.csv'):
                paths.append(path)
    for path in paths:
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError(f'Package path leaves its source directory: {path.name}')
        if not path.is_file():
            raise ValueError(f'Missing package file: {path.relative_to(root)}')
    return sorted(paths, key=lambda p: p.relative_to(root).as_posix())


def build(target: str, output: Path, root: Path = ROOT) -> dict:
    root = root.resolve()
    # Normalize relative '..' before querying the filesystem; some Windows
    # sandbox path resolvers otherwise duplicate a relative parent segment.
    output = Path(os.path.abspath(output)).resolve()
    if target not in TARGETS:
        raise ValueError(f'Unknown target: {target}')
    if output.exists():
        raise ValueError('Destination already exists; use a new directory. Nothing overwritten.')
    if output.is_relative_to(root) or root.is_relative_to(output):
        raise ValueError('Export destination must be separate from the source tree.')
    files = package_files(root)
    relative_skill = Path(TARGETS[target]) / NAME
    output.mkdir(parents=True)
    manifest = {'format_version': 1, 'target': target,
                'skill_path': relative_skill.as_posix(),
                'verification': 'layout_and_bytes_only_not_host_execution', 'files': []}
    for source in files:
        relative = source.relative_to(root)
        destination = output / relative_skill / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        source_bytes, copied_bytes = source.read_bytes(), destination.read_bytes()
        if source_bytes != copied_bytes:
            raise RuntimeError(f'Export verification failed: {relative.as_posix()}')
        manifest['files'].append({'path': relative.as_posix(), 'bytes': len(copied_bytes),
                                  'sha256': hashlib.sha256(copied_bytes).hexdigest()})
    (output / 'EXPORT.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (output / 'START-HERE.md').write_text(
        f'# {target} export\n\nSkill path: `{relative_skill.as_posix()}`\n\n'
        'Copy the complete Skill directory into the corresponding project location. '
        'Do not replace an existing installation without preserving it. '
        'For the generic package, use the host\'s documented Skill loader.\n\n'
        'This export verifies file layout and byte identity only. Host discovery, '
        'tool access, scientific quality, and model behavior require separate tests. '
        'No installation, network request, or global configuration change was performed.\n',
        encoding='utf-8')
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', choices=sorted(TARGETS), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args.target, args.output)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f'Export failed: {exc}\n')
    print(json.dumps({'target': result['target'], 'skill_path': result['skill_path'],
                      'file_count': len(result['files']), 'verification': result['verification']}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
