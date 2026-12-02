#!/usr/bin/env python3
"""Classify an actual Bandit report against the reviewed, exact-source lab baseline."""
import argparse
import hashlib
import json
from pathlib import Path


CURRENT_BASELINE = 'docs/rc2-increment-01-bandit-review.json'
CURRENT_PROFILE = 'itm-bandit-review-rc2-increment-01-v1'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source_changes(root, expected):
    paths = {root / 'pyproject.toml', root / 'uv.lock'}
    for directory in ('src', 'scripts', 'tests'):
        paths.update(
            path for path in (root / directory).rglob('*')
            if path.is_symlink() or path.suffix == '.py'
        )
    actual = {}
    for path in paths:
        if path.is_file() or path.is_symlink():
            name = path.relative_to(root).as_posix()
            linked = path.is_symlink() or any(
                parent.is_symlink()
                for parent in path.parents if parent.is_relative_to(root)
            )
            actual[name] = None if linked else sha(path.read_bytes())
    return sorted(name for name in expected.keys() | actual.keys()
                  if name not in expected or actual.get(name) != expected[name])


def classify(root, report, baseline):
    root = Path(root).resolve()
    if report.get('errors') != [] or not isinstance(report.get('results'), list):
        raise ValueError('missing results or scanner errors')
    profile = baseline.get('profile')
    if profile == CURRENT_PROFILE:
        changes = source_changes(root, baseline['source_inventory'])
    elif profile == 'itm-bandit-review-v1':
        changes = []
    else:
        raise ValueError('unsupported review baseline')
    def key(x):
        return (x['file'], x['line'], x['rule'], x['severity'], x['confidence'])
    expected = [x for x in baseline['findings'] if x['disposition'] != 'remediated_pending_rescan']
    known = {key(x): x for x in expected}
    if len(known) != len(expected):
        raise ValueError('duplicate reviewed finding')
    reviewed, unresolved, seen = [], [], set()
    for x in report['results']:
        p = (root / x['filename']).resolve()
        try:
            name = p.relative_to(root).as_posix()
        except ValueError:
            name = None
        meta = dict(file=name, line=x['line_number'], rule=x['test_id'], severity=x['issue_severity'], confidence=x['issue_confidence'])
        k = key(meta)
        prior = known.get(k)
        if (prior and k not in seen and meta['severity'] != 'HIGH' and p.is_file()
                and sha(p.read_bytes()) == prior['source_sha256']
                and sha(p.read_text().splitlines()[meta['line']-1].encode()) == prior['line_sha256']):
            reviewed.append(meta | {'disposition': prior['disposition']})
            seen.add(k)
        else:
            unresolved.append(meta)
    missing = [known[k] for k in sorted(known.keys()-seen)]
    review_required = bool(unresolved or missing or changes)
    result = {
        'status': 'REVIEW_REQUIRED' if review_required else 'REVIEWED_LAB_BASELINE',
        'reviewed': reviewed,
        'unresolved': unresolved,
        'missing_reviewed_findings': missing,
        'publication_ready': False,
        'production_ready': False,
        'merge_authority': False,
    }
    if profile == CURRENT_PROFILE:
        result.update(changed_source_paths=changes, integration_authorized=False)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        baseline = json.loads((root / CURRENT_BASELINE).read_text())
        if baseline['profile'] != CURRENT_PROFILE:
            raise ValueError('current development review baseline required')
        r = classify(root, json.loads(args.report.read_text()), baseline)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        r = {
            'status': 'REVIEW_REQUIRED',
            'detail': str(exc),
            'integration_authorized': False,
            'publication_ready': False,
            'production_ready': False,
            'merge_authority': False,
        }
    print(json.dumps(r, indent=2))
    return 0 if r['status'] == 'REVIEWED_LAB_BASELINE' else 2


if __name__ == '__main__':
    raise SystemExit(main())
