"""Small examples with hand-counted overlap and ordering violations."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from audit_split import audit


class AuditTests(unittest.TestCase):
    def test_shipped_case_counts_rows_and_distinct_groups_separately(self):
        with (ROOT / 'examples/good/split-demo.csv').open(encoding='utf-8', newline='') as f:
            pair = audit(f, group='batch', time='day')['pairs'][0]
        self.assertEqual(pair['later_rows'], 4)
        self.assertEqual(pair['group'], dict(shared_groups=2, later_rows_with_overlap=3,
                                             example_line_pairs=[[2, 6], [4, 7], [4, 8]]))
        self.assertEqual(pair['time']['later_rows_not_strictly_after'], 0)

    def test_validation_aliases_distinct_ids_and_physical_line_numbers(self):
        s = 'fold,key,notes\ntrain," A ","one\ntwo"\nval,A,\ntest,a,\ntest,A,\n'
        pairs = audit(io.StringIO(s), split='fold', group='key')['pairs']
        self.assertEqual([p['group']['example_line_pairs'] for p in pairs],
                         [[[2, 4]], [[2, 6]], [[4, 6]]])
        self.assertNotIn('time', pairs[0])

    def test_ties_and_offsets_use_the_same_instant(self):
        s = ('split,t\ntrain,2025-01-01T10:00+08:00\ntest,2025-01-01T02:00Z\n'
             'test,2025-01-01T01:59Z\ntest,2025-01-01T02:01Z\n')
        pair = audit(io.StringIO(s), time='t')['pairs'][0]
        self.assertEqual(pair['time']['example_lines'], [3, 4])
        self.assertNotIn('group', pair)

    def test_invalid_manifest_never_suggests_zero_overlap(self):
        for data in ('', 'split,k,k\ntrain,A,A\ntest,A,A', 'split,k\ntrain,A\n',
                     'split,k\ntrain,A\ntest,  \n', 'split,k\ntrain,A\ntest,B,C\n',
                     'split,k\ntrain,A\nunused,B\ntest,B', 'split,k\ntrain,A\ntest'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                audit(io.StringIO(data), group='k')
        for entry in ['2026-02-29', '2026-01-01T01:00Z', '2026-04-01 24:01', '01/12/26']:
            with self.subTest(entry=entry), self.assertRaises(ValueError):
                audit(io.StringIO(f'split,t\ntrain,2025-01-01\ntest,{entry}'), time='t')
        with self.assertRaises(ValueError):
            audit(io.StringIO('split\ntrain\ntest'))
        with self.assertRaises(ValueError):
            audit(io.StringIO('split\ntrain\ntest'), group='split')

    def test_cli_bom_no_identifiers_bounded_examples_and_no_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / 'demo.csv'
            for last, expected in [('test,ENTITY_84742_PRIVATE\n' * 30, 0), ('test,"ENTITY_84742_PRIVATE', 2)]:
                data = ('split,k\ntrain,ENTITY_84742_PRIVATE\n' + last).encode('utf-8-sig')
                manifest.write_bytes(data)
                p = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/audit_split.py'),
                                    str(manifest), '--group', 'k'], capture_output=True, text=True)
                self.assertEqual(p.returncode, expected, p.stderr)
                self.assertEqual(manifest.read_bytes(), data)
                self.assertEqual(list(Path(tmp).iterdir()), [manifest])
                self.assertNotIn('ENTITY_84742_PRIVATE', p.stdout + p.stderr)
                report = json.loads(p.stdout)
                if expected == 0:
                    summary = report['pairs'][0]['group']
                    self.assertEqual(len(summary['example_line_pairs']), 10)
                    self.assertEqual(summary['later_rows_with_overlap'], 30)
                else:
                    self.assertEqual(report['status'], 'blocked')


if __name__ == '__main__':
    unittest.main()
