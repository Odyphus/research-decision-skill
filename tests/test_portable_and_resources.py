from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build_portable
import check_package
import research_state
import resource_catalog


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads((ROOT / 'templates/lab-resources.example.json').read_text(encoding='utf-8'))

    def test_unknown_price_and_access_stay_unknown(self):
        result = resource_catalog.validate(self.catalog)
        self.assertEqual(result['unknown_price_ids'], ['example-method'])
        self.assertEqual(result['unconfirmed_access_ids'], ['example-method'])
        self.assertIsNone(self.catalog['resources'][0]['price'])

    def test_a_sourced_zero_price_is_distinct_from_unknown(self):
        self.catalog['resources'][0]['price'] = {'amount': 0, 'currency': 'CNY', 'unit': 'per sample', 'source': 'Synthetic test fixture', 'checked_on': '2026-10-08'}
        self.assertEqual(resource_catalog.validate(self.catalog)['unknown_price_ids'], [])

    def test_invalid_price_is_rejected(self):
        for amount in (-1, True, float('nan'), float('inf')):
            with self.subTest(amount=amount):
                self.catalog['resources'][0]['price'] = {'amount': amount, 'currency': 'CNY', 'unit': 'sample', 'source': 'fixture', 'checked_on': '2026-10-08'}
                with self.assertRaises(ValueError):
                    resource_catalog.validate(self.catalog)

    def test_confirmed_access_needs_provenance(self):
        self.catalog['resources'][0]['access'] = 'confirmed'
        with self.assertRaises(ValueError):
            resource_catalog.validate(self.catalog)

    def test_listing_does_not_become_confirmed_access(self):
        item = self.catalog['resources'][0]
        item['access'] = 'listed'
        item['provenance'] = {'source': 'Synthetic official listing fixture', 'checked_on': '2026-10-08'}
        self.assertEqual(resource_catalog.validate(self.catalog)['unconfirmed_access_ids'], ['example-method'])

    def test_duplicate_ids_and_unattributed_wait_rejected(self):
        duplicate = deepcopy(self.catalog)
        duplicate['resources'].append(deepcopy(duplicate['resources'][0]))
        with self.assertRaises(ValueError):
            resource_catalog.validate(duplicate)
        self.catalog['resources'][0]['lead_time_days'] = 0
        with self.assertRaises(ValueError):
            resource_catalog.validate(self.catalog)


class PackageTests(unittest.TestCase):
    def test_cli_relative_destination_is_a_sibling(self):
        with tempfile.TemporaryDirectory() as directory:
            caller = Path(directory) / 'caller'
            caller.mkdir()
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/build_portable.py'),
                                     '--target', 'generic', '--output', '../export'],
                                    cwd=caller, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((Path(directory) / 'export/research-decision-skill/SKILL.md').is_file())
            self.assertEqual(list(caller.iterdir()), [])

    def test_every_export_preserves_content_and_resolves_links(self):
        with tempfile.TemporaryDirectory() as directory:
            for target in build_portable.TARGETS:
                with self.subTest(target=target):
                    output = Path(directory) / target
                    manifest = build_portable.build(target, output)
                    skill = output / manifest['skill_path']
                    self.assertEqual((skill / 'SKILL.md').read_bytes(), (ROOT / 'SKILL.md').read_bytes())
                    for item in manifest['files']:
                        self.assertEqual(hashlib.sha256((skill / item['path']).read_bytes()).hexdigest(), item['sha256'])
                    self.assertTrue(check_package.check(skill)['valid'])
                    self.assertFalse((skill / '.git').exists())
                    self.assertFalse((skill / '.research-decision').exists())

    def test_existing_destination_is_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            marker = output / 'keep.txt'
            marker.write_text('existing user content', encoding='utf-8')
            with self.assertRaises(ValueError):
                build_portable.build('codex', output)
            self.assertEqual(marker.read_text(encoding='utf-8'), 'existing user content')
            self.assertEqual(list(output.iterdir()), [marker])

    def test_export_cannot_enter_source_tree(self):
        with self.assertRaises(ValueError):
            build_portable.build('generic', ROOT / 'forbidden-export')
        self.assertFalse((ROOT / 'forbidden-export').exists())


class StateCompatibilityTests(unittest.TestCase):
    def test_initialize_and_read_back_six_files(self):
        with tempfile.TemporaryDirectory() as directory:
            research_state.init_workspace(directory, project_id='fixture', project_name='Synthetic fixture')
            result = research_state.validate_workspace(directory)
            self.assertEqual(result['status'], 'pass')
            names = {p.name for p in (Path(directory) / '.research-decision').iterdir()}
            self.assertEqual(names, {'research-state.yaml', 'decision-trace.md', 'evidence-ledger.md',
                                    'open-questions.md', 'expert-experience-ledger.md', 'learning-ledger.md'})

    def test_legacy_ledger_header_is_accepted_without_rewriting(self):
        with tempfile.TemporaryDirectory() as directory:
            research_state.init_workspace(directory, project_id='fixture', project_name='Synthetic fixture')
            folder = Path(directory) / '.research-decision'
            ledger = folder / 'expert-experience-ledger.md'
            ledger.write_text(research_state.LEGACY_EXPERT_HEADER, encoding='utf-8', newline='\n')
            state_path = folder / 'research-state.yaml'
            state = json.loads(state_path.read_text(encoding='utf-8'))
            state['skill_version'] = '0.5.0-preview'
            state_path.write_text(json.dumps(state), encoding='utf-8')
            before = {p.name: p.read_bytes() for p in folder.iterdir()}
            self.assertEqual(research_state.validate_workspace(directory)['status'], 'pass')
            self.assertEqual(before, {p.name: p.read_bytes() for p in folder.iterdir()})

    def test_corrupt_ledger_header_still_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            research_state.init_workspace(directory, project_id='fixture', project_name='Synthetic fixture')
            ledger = Path(directory) / '.research-decision/expert-experience-ledger.md'
            ledger.write_text('# Unrecognized ledger\n', encoding='utf-8')
            with self.assertRaises(research_state.CorruptStateError):
                research_state.validate_workspace(directory)
            self.assertEqual(ledger.read_text(encoding='utf-8'), '# Unrecognized ledger\n')

    def test_both_headers_parse_nonempty_example_records(self):
        text = (ROOT / 'templates/expert-experience-ledger.md').read_text(encoding='utf-8')
        for header in (research_state.EXPERT_HEADER, research_state.LEGACY_EXPERT_HEADER):
            with self.subTest(header=header[:80]):
                records = text.replace(research_state.EXPERT_HEADER, header, 1)
                searches, judgments = research_state._parse_expert_experience_text(records)
                self.assertEqual(searches[0]['search_run_id'], 'SR-YYYYMMDD-001')
                self.assertEqual(judgments[0]['expert_judgment_id'], 'EJ-YYYYMMDD-001')
                self.assertEqual(len(searches), 1)
                self.assertEqual(len(judgments), 1)

    def test_old_producer_versions_remain_valid_without_rewriting(self):
        for version in ('0.3.0-preview', '0.4.0-preview', '0.5.0-preview', '0.6.0-preview', '0.7.0-preview'):
            with self.subTest(version=version):
                state = research_state.initial_state('fixture', 'Synthetic fixture')
                state['skill_version'] = version
                before = deepcopy(state)
                research_state.validate_state(state)
                self.assertEqual(state, before)

    def test_new_state_uses_candidate_version(self):
        state = research_state.initial_state('fixture', 'Synthetic fixture')
        self.assertEqual(state['skill_version'], '0.8.0-preview')
        self.assertEqual(state['schema_version'], 3)
        research_state.validate_state(state)


if __name__ == '__main__':
    unittest.main()
