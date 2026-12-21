"""Run the bundled skill reference auditor on four disposable skill variants."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


AUDITOR = Path(__file__).resolve().parents[2] / 'csp-skill-adoption/scripts/audit_references.py'


def probe(root, evidence, guide, asset):
    fixture = root / evidence
    fixture.mkdir()
    (fixture / 'guide.md').write_text('Review the change.', encoding='utf8')
    (fixture / 'data.csv').write_text('value\n1\n', encoding='utf8')
    (fixture / 'SKILL.md').write_text(
        f'[Guide]({guide})\n[Sample]({asset})\n[Control](guide.md)\n', encoding='utf8')
    result = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(AUDITOR), str(fixture)],
                            capture_output=True, timeout=10)
    if result.returncode not in (0, 1):
        raise ValueError('Reference auditor failed')
    report, = json.loads(result.stdout)['reports']
    # Keep the known-good reference as a control. Missing coverage is an error.
    items = report['references']
    if len(items) != 3 or [item['line'] for item in items] != [1, 2, 3] or report['outside_skill']:
        raise ValueError('Expected the same three local references')
    checks = {name: 'pass' if item['exists'] else 'fail'
              for name, item in zip(('guide', 'asset', 'control'), items, strict=True)}
    return dict(task='sample1', suite='links-v1', evidence=evidence, checks=checks)


def main():
    with tempfile.TemporaryDirectory(prefix='reference-replay-') as directory:
        root = Path(directory)
        baseline = probe(root, 'base1', 'old.md', 'old.csv')
        guide = probe(root, 'guide1', 'guide.md', 'old.csv')
        asset = probe(root, 'asset1', 'old.md', 'data.csv')
        joint = probe(root, 'joint1', 'guide.md', 'data.csv')
        joint['from'] = ['guide-link', 'asset-name']
        print(json.dumps(dict(version=1, scope='example', cue='broken-links', baseline=baseline,
                              candidates=[dict(guide, id='guide-link', kind='general'),
                                          dict(asset, id='asset-name', kind='domain')],
                              composition=dict(joint, id='both-links'))))


if __name__ == '__main__':
    main()
