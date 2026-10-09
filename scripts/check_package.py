#!/usr/bin/env python3
"""Check links, structured practice records, and public fixture integrity (not behavior)."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlparse

from build_portable import ROOT, package_files
from resource_catalog import validate as validate_resources
from experience_reuse import validate_catalog


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(root: Path = ROOT) -> dict:
    # Windows temporary directories may use an 8.3 alias (e.g. RUNNER~1).
    # Compare paths and render relative diagnostics from the same real root.
    root = root.resolve()
    files = package_files(root)
    for path in files:
        if path.suffix == '.json':
            json.loads(path.read_text(encoding='utf-8'))
        if path.suffix == '.md':
            for link in re.findall(r'\[[^\]]*\]\(([^\s)]+)\)', path.read_text(encoding='utf-8')):
                if urlparse(link).scheme or link.startswith('#'):
                    continue
                target = (path.parent / unquote(link.split('#')[0])).resolve()
                require(target.is_relative_to(root) and target.exists(), f'Broken local link in {path.relative_to(root)}: {link}')
    skill = (root / 'SKILL.md').read_text(encoding='utf-8')
    description = re.search(r'^description: (.+)$', skill, re.M)
    require(description is not None, 'Skill description is missing')
    # Keep the maintained one-line field a JSON-quoted YAML string; catches unquoted colons.
    description_value = json.loads(description[1])
    require(isinstance(description_value, str) and 0 < len(description_value) <= 1024, 'Invalid Skill description')
    practices = json.loads((root / 'references/research-practices.json').read_text(encoding='utf-8'))
    sources = practices['sources']
    source_ids = [s['id'] for s in sources]
    require(len(source_ids) == len(set(source_ids)), 'Duplicate source IDs')
    for source in sources:
        for key in ('title', 'authors', 'locator', 'scope', 'independence_group'):
            require(isinstance(source[key], str) and source[key].strip(), f'Missing source {key}')
        for key in ('url', 'inspected_url'):
            require(urlparse(source[key]).scheme == 'https' and bool(urlparse(source[key]).netloc), f'Invalid source URL: {source["id"]}')
        date.fromisoformat(source['inspected_on'])
        require(source['access'] in ('abstract_verified', 'passage_verified'), 'Unrecognized access scope')
    card_ids = []
    for card in practices['cards']:
        card_ids.append(card['id'])
        for key in ('trigger', 'source_principle', 'application', 'limits', 'check_question'):
            require(isinstance(card[key], str) and card[key].strip(), f'Missing card {key}')
        require(bool(card['source_ids']) and set(card['source_ids']) <= set(source_ids), f'Unknown card source: {card["id"]}')
        require(all(re.fullmatch(r'D(?:[1-9]|1[0-9]|2[0-9])', d) for d in card['decision_ids']), 'Invalid D ID')
    require(len(card_ids) == len(set(card_ids)), 'Duplicate practice IDs')
    cases = [json.loads(line) for line in (root / 'evals/cases.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
    require(len(cases) == len({c['id'] for c in cases}), 'Duplicate eval IDs')
    require(all(c['origin'] == 'synthetic_author_created' and c['split'] in ('development', 'holdout') and c['review_criteria'] for c in cases), 'Invalid eval provenance or split')
    validate_resources(json.loads((root / 'templates/lab-resources.example.json').read_text(encoding='utf-8')))
    reused = validate_catalog(json.loads((root / 'references/reused-experience.json').read_text(encoding='utf-8')))
    return {'valid': True, 'files': len(files), 'practice_cards': len(card_ids), 'sources': len(source_ids),
            'reused_cards': reused['reused_cards'], 'reused_sources': reused['reused_sources'],
            'synthetic_cases': len(cases), 'verification': 'structure_links_and_data_only'}


if __name__ == '__main__':
    try:
        print(json.dumps(check(), ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        raise SystemExit(f'Package check failed: {exc}')
