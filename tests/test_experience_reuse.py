import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import experience_reuse as reuse


class ExperienceSelectionTests(unittest.TestCase):
    def test_explanation_loads_only_the_relevant_recipe(self):
        selected = reuse.select('explain-reasoning')
        self.assertEqual([c['id'] for c in selected['cards']], ['RX-06'])
        self.assertEqual(len(selected['sources']), 1)
        self.assertFalse(selected['live_source_check'])
        self.assertFalse(selected['upstream_installation_required'])

    def test_a_method_source_cannot_be_promoted_to_project_finding(self):
        catalog = reuse.load_catalog()
        catalog['sources'][0]['evidence_role'] = 'scientific_finding'
        with self.assertRaises(ValueError):
            reuse.validate_catalog(catalog)

    def test_an_unpinned_moving_source_cannot_replace_the_inspected_recipe(self):
        catalog = reuse.load_catalog()
        source = catalog['sources'][0]
        source['url'] = source['url'].replace(source['commit'], 'main')
        with self.assertRaises(ValueError):
            reuse.validate_catalog(catalog)


class ArtifactReceiptTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / 'project'
        self.root.mkdir()
        (self.root / 'context.json').write_text('{"question":"choose a controller","deadline_ms":600}', encoding='utf-8')
        (self.root / 'data.csv').write_text('controller,p99_ms\na,560\n', encoding='utf-8')
        (self.root / 'analysis.json').write_text('{"p99_ms":560}', encoding='utf-8')

    def bind(self, **changes):
        args = dict(root=self.root, task='audit-results', context=Path('context.json'),
                    inputs=[Path('data.csv')], outputs=[Path('analysis.json')],
                    provider='synthetic-local-analysis', receipt=Path('receipt.json'))
        args.update(changes)
        return reuse.bind(**args)

    def test_real_files_bind_and_verify_but_do_not_certify_the_analysis(self):
        result = self.bind()
        self.assertEqual(reuse.verify(self.root, Path('receipt.json')), result)
        self.assertEqual(result['checked_artifacts'], 3)
        self.assertEqual(result['scientific_validity'], 'not_assessed')
        self.assertEqual(result['execution_attestation'], 'not_provided')

    def test_new_constraint_invalidates_the_old_context_binding(self):
        self.bind()
        (self.root / 'context.json').write_text('{"question":"choose a controller","deadline_ms":300}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'Stale or mismatched context'):
            reuse.verify(self.root, Path('receipt.json'))

    def test_changed_inputs_and_outputs_require_new_analysis_or_review(self):
        self.bind()
        for name in ('data.csv', 'analysis.json'):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.write_bytes(original + b'\nchanged')
                with self.assertRaisesRegex(ValueError, 'Stale or mismatched'):
                    reuse.verify(self.root, Path('receipt.json'))
                path.write_bytes(original)

    def test_missing_output_cannot_be_reported_as_a_bound_result(self):
        (self.root / 'analysis.json').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing output'):
            self.bind()
        self.assertFalse((self.root / 'receipt.json').exists())

    def test_copied_receipt_cannot_silently_belong_to_another_project(self):
        self.bind()
        other = Path(self.directory.name) / 'other'
        shutil.copytree(self.root, other)
        with self.assertRaisesRegex(ValueError, 'different project root'):
            reuse.verify(other, Path('receipt.json'))

    def test_a_catalog_update_requires_rechecking_the_recipe(self):
        self.bind()
        changed = Path(self.directory.name) / 'updated-catalog.json'
        changed.write_bytes(reuse.CATALOG_PATH.read_bytes() + b'\n')
        with patch.object(reuse, 'CATALOG_PATH', changed):
            with self.assertRaisesRegex(ValueError, 'catalog changed'):
                reuse.verify(self.root, Path('receipt.json'))

    def test_existing_receipt_and_artifacts_are_not_overwritten(self):
        self.bind()
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        with self.assertRaises(ValueError):
            self.bind()
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_receipts_stay_outside_the_existing_six_file_store(self):
        for name in ('.research-decision', '.research-exploration'):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, 'six-file state store'):
                    self.bind(receipt=Path(name) / 'receipt.json')
                self.assertFalse((self.root / name).exists())

    def test_external_artifact_is_rejected_without_creating_a_receipt(self):
        outside = Path(self.directory.name) / 'outside.csv'
        outside.write_text('private unrelated data', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'leaves the project root'):
            self.bind(inputs=[outside])
        self.assertFalse((self.root / 'receipt.json').exists())


if __name__ == '__main__':
    unittest.main()
