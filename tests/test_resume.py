"""Exercise the optional reader through real six-file transactions and its CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import research_state as rs


def example(template):
    text = (ROOT / 'templates' / (template + '.md')).read_text(encoding='utf-8')
    return json.loads(text.split('```json')[1].split('```')[0])


class ResumeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / rs.STATE_DIR_NAME
        rs.init_workspace(self.root, project_id='fixture', project_name='Synthetic only',
                          research_goal='验证分类结果能否迁移', domain_name='ai_ml',
                          domain_support_status='public_source_decision_support_preview')

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.folder.iterdir()}

    def digest(self, name=rs.STATE_FILE_NAME):
        return rs.sha256_file(self.folder / name)

    def cli(self, *options, returncode=0):
        before = self.snapshot()
        p = subprocess.run([sys.executable, '-B', '-X', 'utf8', rs.__file__, 'resume',
                            str(self.root), *options], capture_output=True, encoding='utf-8')
        self.assertEqual(before, self.snapshot())
        self.assertEqual(p.returncode, returncode, p.stderr + p.stdout)
        self.assertNotIn('Traceback', p.stderr)
        return p.stdout

    def evidence(self):
        state, _ = rs.load_state_read_only(self.folder / rs.STATE_FILE_NAME)
        state['claims'].append(dict(id='C-001', summary='Synthetic claim', status='open'))
        state['state_revision'] += 1
        rs.update_state(self.root, state, expected_state_sha256=self.digest())
        for i in [1, 2]:
            source = example('evidence-ledger')
            if i == 2:
                source.update(evidence_id='E-002', usage_ids=['EU-002'], relation='oppose',
                              access_status='blocked', verification_status='unknown',
                              limitations=['尚未排除同一个人的重复记录'])
            rs.append_evidence(self.root, source, expected_ledger_sha256=self.digest(rs.EVIDENCE_FILE_NAME),
                               expected_state_sha256=self.digest())

    def decision(self, number, commit=True, supersedes=None):
        ident = 'DR-' + str(number)
        run = example('expert-experience-ledger')
        run.update(search_run_id='SR-' + str(number), decision_record_id=ident)
        rs.append_search_run(self.root, run, expected_state_sha256=self.digest(),
                             expected_expert_ledger_sha256=self.digest(rs.EXPERT_FILE_NAME))
        record = example('decision-record')
        record.update(decision_record_id=ident, search_run_ids=[run['search_run_id']],
                      expert_judgment_ids=[], supersedes=supersedes, evidence_against=['E-002'],
                      current_choice='按人分组 ' + str(number), next_high_information_action='排查重复记录')
        record['decision_support']['action_status'] = '暂缓定论'
        if commit:
            route = dict(primary_decision='D18', secondary_decisions=[], why_now='Compare models',
                         evidence_used=['E-001'], unknowns=['跨批次是否稳定'], confidence='low',
                         next_method_module='ai_ml_evidence_integrity')
            rs.commit_route(self.root, route, record, expected_state_sha256=self.digest(),
                            expected_trace_sha256=self.digest(rs.TRACE_FILE_NAME))
        else:
            rs.append_decision(self.root, record, expected_trace_sha256=self.digest(rs.TRACE_FILE_NAME))

    def test_empty_history_and_history_without_selected_route(self):
        self.assertIn('尚未指定当前决策', self.cli())
        self.evidence()
        self.decision(1, commit=False)
        result = json.loads(self.cli('--format', 'json'))
        self.assertEqual(result['decision_record_count'], 1)
        self.assertIsNone(result['decision'])
        self.assertEqual(result['route_status'], 'no_committed_route')

    def test_route_not_last_append_and_counterevidence_is_visible(self):
        self.evidence()
        self.decision(1)
        self.decision(2, commit=False)
        parsed = json.loads(self.cli('--format', 'json'))
        self.assertEqual(parsed['decision']['decision_record_id'], 'DR-1')
        self.assertEqual(parsed['evidence'][0]['roles'], ['for', 'route'])
        self.assertEqual(parsed['evidence'][1]['roles'], ['against'])
        md = self.cli()
        for text in ['按人分组 1', '暂缓定论', '反对', '尚未核验', '访问受阻',
                     '跨批次是否稳定', '排查重复记录', '尚未排除同一个人的重复记录']:
            self.assertIn(text, md)
        self.assertNotIn('按人分组 2', md)
        self.assertNotIn('example.org', md)

    def test_stale_pointer_does_not_select_a_successor_or_suggest_old_action(self):
        self.evidence()
        self.decision(1)
        self.decision(2, commit=False, supersedes='DR-1')
        parsed = json.loads(self.cli('--format', 'json'))
        self.assertEqual(parsed['route_status'], 'superseded')
        self.assertIsNone(parsed['decision'])
        self.assertEqual(parsed['revisit'], [])
        self.assertNotIn('排查重复记录', self.cli())

    def test_resolved_questions_and_markdown_do_not_leak(self):
        for i, status in enumerate(['open', 'answered', 'blocked', 'closed']):
            q = example('open-questions')
            q.update(question_id=f'Q-{i}', status=status, blocking=i != 0,
                     question='\n# [click](file:///test)<img>\x1b' if i == 0 else f'question{i}')
            rs.append_question(self.root, q, expected_state_sha256=self.digest(),
                               expected_questions_sha256=self.digest(rs.QUESTIONS_FILE_NAME))
        report = json.loads(self.cli('--format', 'json'))
        self.assertEqual([q['question_id'] for q in report['pending']], ['Q-2', 'Q-0'])
        self.assertEqual(report['blocking_count'], 1)
        md = self.cli()
        self.assertIn('question2', md)
        for forbidden in ('question1', 'question3', '<img>', '[click]', '\x1b', '\n# ['):
            self.assertNotIn(forbidden, md)

    def test_replacement_route_is_selected_only_on_commit(self):
        self.evidence()
        self.decision(1)
        self.decision(2, supersedes='DR-1')
        result = rs.resume_workspace(self.root)
        self.assertEqual(result['decision']['decision_record_id'], 'DR-2')
        self.assertEqual([r['decision_record_id'] for r in result['revisit']], ['DR-2'])

    def test_bad_ledger_never_shows_a_partial_proposal(self):
        self.evidence()
        self.decision(1)
        (self.folder / rs.EVIDENCE_FILE_NAME).write_text('broken', encoding='utf-8')
        report = json.loads(self.cli(returncode=1))
        self.assertEqual(report['status'], 'blocked')
        self.assertEqual(report['write_status'], 'not_written')
        self.assertNotIn('decision', report)

    def test_invalid_json_field_types_are_reported_without_a_traceback(self):
        path = self.folder / rs.STATE_FILE_NAME
        state = rs.load_state(path)
        for key, wrong in [('skill_version', []), ('schema_version', {}),
                           ('evidence_index', [None]), ('learning_record_index', [5])]:
            with self.subTest(key=key):
                path.write_text(json.dumps({**state, key: wrong}), encoding='utf-8')
                result = json.loads(self.cli(returncode=1))
                self.assertEqual(result['status'], 'blocked')
                self.assertEqual(result['write_status'], 'not_written')

    def test_concurrent_change_during_read_is_detected(self):
        parse = rs.parse_learning_ledger

        def edit(path):
            data = parse(path)
            with (self.folder / rs.STATE_FILE_NAME).open('ab') as handle:
                handle.write(b'\n')
            return data

        with patch.object(rs, 'parse_learning_ledger', side_effect=edit):
            with self.assertRaises(rs.ConcurrentModificationError):
                rs.resume_workspace(self.root)

    def make_question(self, ident):
        q = example('open-questions')
        q.update(question_id=ident, question=f'找齐 {ident} 的原始数据了吗？')
        rs.append_question(self.root, q, expected_state_sha256=self.digest(),
                           expected_questions_sha256=self.digest(rs.QUESTIONS_FILE_NAME))
        return q

    def set_status(self, status, ident='Q-01'):
        return rs.set_question_status(
            self.root, ident, status, expected_state_sha256=self.digest(),
            expected_questions_sha256=self.digest(rs.QUESTIONS_FILE_NAME))

    def test_resolve_and_reopen_one_question_preserves_every_other_entry(self):
        original = self.make_question('Q-01')
        self.make_question('Q-010')
        others = self.snapshot()[rs.QUESTIONS_FILE_NAME].split(b'## Q-010')[1]
        digests = rs.validate_workspace(self.root)['files']
        p = subprocess.run([sys.executable, '-B', '-X', 'utf8', rs.__file__, 'set-question-status',
                            str(self.root), '--question-id', 'Q-01', '--status', 'answered',
                            '--expected-state-sha256', digests[rs.STATE_FILE_NAME],
                            '--expected-questions-sha256', digests[rs.QUESTIONS_FILE_NAME]],
                           capture_output=True, encoding='utf-8', check=True)
        self.assertEqual(json.loads(p.stdout)['state_revision'], 4)
        self.assertEqual(rs.resume_workspace(self.root)['blocking_count'], 1)
        saved = self.snapshot()
        self.assertEqual(self.set_status('answered')['mode'], 'unchanged')
        with self.assertRaises(rs.ConcurrentModificationError):
            rs.set_question_status(self.root, 'Q-01', 'closed', expected_state_sha256=self.digest(),
                                   expected_questions_sha256=digests[rs.QUESTIONS_FILE_NAME])
        with self.assertRaises(rs.ValidationError):
            self.set_status('closed', 'Q-404')
        self.assertEqual(saved, self.snapshot())
        self.set_status('open')
        self.assertEqual(rs.resume_workspace(self.root)['pending'][0], original)
        self.assertEqual(self.snapshot()[rs.QUESTIONS_FILE_NAME].split(b'## Q-010')[1], others)

    def test_raw_crlf_hashes_work_through_writes_and_rollback(self):
        for path in self.folder.iterdir():
            path.write_bytes(path.read_bytes().replace(b'\n', b'\r\n'))
        self.evidence()
        self.decision(1)
        self.decision(2, commit=False)
        self.make_question('Q-01')
        before = self.snapshot()
        write = rs.atomic_write_text

        def fail_once(path, text, **kwargs):
            if path.name == rs.STATE_FILE_NAME:
                raise OSError('simulated state write failure')
            return write(path, text, **kwargs)

        with patch.object(rs, 'atomic_write_text', side_effect=fail_once):
            with self.assertRaises(OSError):
                self.set_status('answered')
        self.assertEqual(self.snapshot(), before)
        self.set_status('answered')
        for content in self.snapshot().values():
            self.assertNotIn(b'\n', content.replace(b'\r\n', b''))
        self.assertEqual(rs.resume_workspace(self.root)['pending'], [])
        self.assertEqual(rs.validate_workspace(self.root)['decision_record_count'], 2)


if __name__ == '__main__':
    unittest.main()
