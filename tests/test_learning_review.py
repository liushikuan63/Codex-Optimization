import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'csp-learning-review'
SCRIPT = SKILL / 'scripts' / 'compare-probes.cjs'


def compare(data, *args, code=0):
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    result = subprocess.run(['node', str(SCRIPT), *args], input=raw, capture_output=True, timeout=10)
    if result.returncode != code:
        raise AssertionError((result.returncode, result.stdout, result.stderr))
    if code:
        if result.stdout or not result.stderr.startswith(b'compare-probes: '):
            raise AssertionError((result.stdout, result.stderr))
        return result.stderr
    return json.loads(result.stdout)


def trial():
    baseline = dict(task='t1', suite='routing-v1', evidence='base1',
                    checks=dict(control='pass', zh='fail', en='fail'))
    return dict(version=1, scope='pack', cue='routing', baseline=baseline, candidates=[
        dict(baseline, id='a', kind='general', evidence='fix1',
             checks=dict(control='pass', zh='pass', en='fail')),
        dict(baseline, id='b', kind='domain', evidence='fix2',
             checks=dict(control='pass', zh='fail', en='pass')),
    ])


class LearningReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('node'):
            raise unittest.SkipTest('The comparison CLI needs Node.js 18 or later')
        version = subprocess.check_output(['node', '--version'], text=True).strip()
        if int(version.removeprefix('v').split('.')[0]) < 18:
            raise unittest.SkipTest(f'The comparison CLI needs Node.js 18 or later, found {version}')

    def test_shipped_replay_observes_the_real_reference_auditor(self):
        raw = subprocess.check_output([sys.executable, '-X', 'utf8', str(SCRIPT.with_name('replay-references.py'))],
                                      cwd=SKILL, timeout=20)
        data = json.loads(raw)
        self.assertEqual(data['baseline']['checks'], {'guide': 'fail', 'asset': 'fail', 'control': 'pass'})
        combined = data.pop('composition')
        self.assertEqual(compare(data)['composeFrom'], ['guide-link', 'asset-name'])
        report = compare(dict(data, composition=combined))
        self.assertEqual(report['decision'], 'review-composition')
        self.assertEqual(report['selected'], 'both-links')
        self.assertEqual([row['id'] for row in report['observations']], ['guide-link', 'asset-name', 'both-links'])

    def test_duplicate_fields_cannot_hide_a_regression_or_retraction(self):
        data = json.dumps(trial())
        for masked in [data.replace('"control":', r'"\u0063ontrol":"fail","control":'),
                       data[:-1] + ', "history":[{}], "history":[]}']:
            self.assertIn(b'duplicate-key', compare(masked.encode(), code=2))

    def test_previous_evidence_cannot_be_credited_to_a_different_task_or_edit(self):
        data = trial()
        row = dict(scope='pack', cue='routing', suite='routing-v1', id='a', task='old',
                   evidence='old1', outcome='supported')
        for reused in [[row, dict(row, id='b')], [dict(row, evidence='base1')],
                       [dict(row, evidence='fix1')]]:
            with self.subTest(history=reused):
                self.assertIn(b'reused-history-evidence', compare(dict(data, history=reused), code=2))

    def test_composition_requires_the_retained_parts_and_a_fresh_successful_run(self):
        data = trial()
        data['candidates'].append(dict(data['candidates'][0], id='redundant', evidence='fix3'))
        plan = compare(data)
        self.assertEqual(plan['decision'], 'probe-composition')
        self.assertEqual(plan['composeFrom'], ['a', 'b'])
        combined = dict(data['baseline'], id='ab', evidence='joint1',
                        checks=dict(control='pass', zh='pass', en='pass'))
        combined['from'] = ['a', 'b', 'redundant']
        data['composition'] = combined
        self.assertEqual(compare(data)['decision'], 'keep-base')
        combined['from'] = ['b', 'a']
        self.assertEqual(compare(data)['decision'], 'review-composition')
        for key, value in [('control', 'fail'), ('en', 'fail'), ('zh', 'unknown')]:
            with self.subTest(key=key):
                checks = dict(combined['checks'], **{key: value})
                report = compare(dict(data, composition=dict(combined, checks=checks)))
                self.assertEqual(report['decision'], 'keep-base')
                self.assertNotIn('ab', [r['id'] for r in report['observations'] if r['outcome'] == 'supported'])

    def test_recall_is_scoped_counts_tasks_once_and_honors_negative_evidence(self):
        data = trial()
        row = compare(data)['observations'][0]
        previous = dict(row, task='earlier', evidence='last1')
        stop = dict(row, task='other', evidence='last2', outcome='retracted')
        history = [previous, previous, row, dict(stop, scope='other'), dict(stop, suite='other'), dict(stop, cue='other')]
        query = dict(version=1, scope='pack', cue='routing', suite='routing-v1', task='t1', history=history)
        self.assertEqual(compare(query, '--recall')['hints'], [dict(id='a', priorTasks=1, blocked=False)])
        for outcome in ['regressed', 'retracted']:
            data['history'] = [dict(stop, outcome=outcome)] + history
            report = compare(data)
            self.assertEqual(report['selected'], 'b')
            self.assertEqual(report['probes'][0]['status'], 'blocked')

    def test_mixed_unknown_and_uncontrolled_improvements_are_not_promoted(self):
        data = trial()
        data['candidates'][0]['checks']['control'] = 'fail'
        data['candidates'][1]['checks']['control'] = 'unknown'
        report = compare(data)
        self.assertEqual(report['decision'], 'keep-base')
        self.assertEqual([p['status'] for p in report['probes']], ['mixed', 'inconclusive'])
        self.assertEqual([r['outcome'] for r in report['observations']], ['regressed'])
        data['baseline']['checks']['control'] = 'fail'
        self.assertEqual(compare(data)['decision'], 'keep-base')

    def test_invalid_input_is_rejected_without_echoing_it(self):
        data = trial()
        for change in [dict(task='x'), dict(suite='x'), dict(id='b'), dict(evidence='base1'),
                       dict(checks={'zh': 'pass', 'control': 'pass'}), dict(kind='other')]:
            with self.subTest(change=change):
                candidate = dict(data['candidates'][0], **change)
                compare(dict(data, candidates=[candidate, data['candidates'][1]]), code=2)
        raw = json.dumps(data).encode().ljust(32768)
        self.assertEqual(compare(raw)['decision'], 'probe-composition')
        for invalid in [raw + b' ', b'\xff', b'{"PRIVATE_FIXTURE":', dict(data, context='PRIVATE_FIXTURE')]:
            self.assertNotIn(b'PRIVATE_FIXTURE', compare(invalid, code=2))
