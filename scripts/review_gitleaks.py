#!/usr/bin/env python3
"""Classify exact reviewed fixture keys and integrity-digest observations."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import NamedTuple

FIXTURE = 'examples/changeset-v1/config.json'
FIXTURE_SHA256 = '087a2e70149641044ff02e3ebc3f6e52a59cb811f77a85b464044beda681c2b9'
LINES = {11, 19, 29, 32}
FIXTURE_COLUMNS = {11: (9, 89), 19: (9, 89), 29: (9, 89), 32: (5, 85)}
REVIEWED_STATUSES = {'REVIEWED_PUBLIC_KEYS_ONLY', 'REVIEWED_EXACT_OBSERVATIONS'}


class DigestObservation(NamedTuple):
    line: int
    columns: tuple[int, int]
    field: tuple[str, ...]
    source: str
    source_sha256: str
    span_sha256: str


# D1 run 46867369815, job 143412186865. The pins cover the referenced
# bytes and reported spans, independently of the renewable inventory.
DIGEST_OBSERVATIONS = {
    'docs/rc2-increment-01-bandit-review.json': DigestObservation(
        826, (15, 102), ('source_inventory', 'scripts/secret_preflight.py'),
        'scripts/secret_preflight.py',
        '9710b08175e197b7a0bb71febb89d1899f948f7fdea212b604cd03d40e815aaa',
        '5f831251b8253b96b6c7ca045078894a8319d5012903155ece87b09cbf610084',
    ),
    'docs/rc2-increment-06-final-qualification/qualification-status.json': DigestObservation(
        36, (18, 114),
        ('increment_05', 'candidate_files_preserved', 'docs/adr/0007-release-authenticity.md'),
        'docs/adr/0007-release-authenticity.md',
        # The ADR bytes at Increment 05 commit 18237e7607dc45a0279310a5c142b8ae9c6179c2.
        '923aed620dcb301d4a132e7917d2e6c935b7e8de63e21b5110e8604e139d47c9',
        'fb75204f694b438f9cc0446c120145745c484db56cb7630fb4086a1fb3cebc91',
    ),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical_file(root, name, reported_root=None):
    if not isinstance(name, str) or not name:
        return None
    path = Path(name)
    if path.as_posix() != name or '..' in path.parts:
        return None
    if reported_root is not None and path.is_absolute() and path.is_relative_to(reported_root):
        path = path.relative_to(reported_root)
    candidate = path if path.is_absolute() else root / path
    try:
        if candidate != candidate.resolve():
            return None
        return candidate.relative_to(root).as_posix()
    except (ValueError, OSError, RuntimeError):
        return None


def read_source(root, path):
    source = root / path
    if canonical_file(root, path) != path or not source.is_file():
        raise ValueError('missing or noncanonical reviewed file')
    return source.read_bytes()


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate JSON field')
    return obj


def invalid_constant(_value):
    raise ValueError('invalid JSON constant')


def decode_json(data):
    return json.loads(data, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def exact_digest(root, path, obs):
    try:
        source_digest = sha(read_source(root, obs.source))
        if source_digest != obs.source_sha256:
            return False
        original = read_source(root, path)
        document = decode_json(original)
        if original != (json.dumps(document, indent=2) + '\n').encode():
            return False
        parent = document
        for key in obs.field[:-1]:
            parent = parent[key]
        key = obs.field[-1]
        if parent[key] != source_digest:
            return False
        lines = original.splitlines()
        line = lines[obs.line - 1]
        start, end = obs.columns
        if len(line) < end or sha(line[start - 1:end]) != obs.span_sha256:
            return False
        # Locate the semantic field in the same reviewed line, even if another
        # object contains the same property name and digest.
        parent[key] = None
        edited = json.dumps(document, indent=2).encode().splitlines()
        return len(lines) == len(edited) and [
            number for number, (before, after) in enumerate(zip(lines, edited), 1) if before != after
        ] == [obs.line]
    except (OSError, ValueError, KeyError, IndexError, TypeError, RecursionError):
        return False


def positive_int(value):
    return type(value) is int and value > 0


def classify(root, report):
    reported_root = Path(root).absolute()
    root = reported_root.resolve()
    try:
        exact_fixture = sha(read_source(root, FIXTURE)) == FIXTURE_SHA256
    except (OSError, ValueError):
        exact_fixture = False
    if not isinstance(report, list):
        raise ValueError('expected scanner findings list')
    reviewed, remaining, seen = [], [], set()
    reviewed_digest = False
    for item in report:
        if not isinstance(item, dict):
            remaining.append({'rule': None, 'file': None, 'line': None, 'end': None})
            continue
        rule = item.get('RuleID')
        rule = rule if isinstance(rule, str) and re.fullmatch(r'[a-zA-Z0-9_-]+', rule) else None
        path = canonical_file(root, item.get('File'), reported_root)
        line, end = item.get('StartLine'), item.get('EndLine')
        line = line if positive_int(line) else None
        end = end if positive_int(end) else None
        meta = {'rule': rule, 'file': path, 'line': line, 'end': end}
        columns = (item.get('StartColumn'), item.get('EndColumn'))
        valid_columns = all(positive_int(column) for column in columns)
        legacy_columns = 'StartColumn' not in item and 'EndColumn' not in item
        identity = (path, line)
        if rule != 'generic-api-key' or line is None or end != line or identity in seen:
            remaining.append(meta)
            continue
        obs = DIGEST_OBSERVATIONS.get(path)
        if (exact_fixture and path == FIXTURE and line in LINES
                and (legacy_columns or (valid_columns and columns == FIXTURE_COLUMNS[line]))):
            reviewed.append(meta)
        elif (obs is not None and line == obs.line and valid_columns and columns == obs.columns
              and exact_digest(root, path, obs)):
            reviewed.append(meta | {'start_column': columns[0], 'end_column': columns[1]})
            reviewed_digest = True
        else:
            remaining.append(meta)
            continue
        seen.add(identity)

    status = 'REVIEW_REQUIRED'
    if reviewed and not remaining:
        status = 'REVIEWED_EXACT_OBSERVATIONS' if reviewed_digest else 'REVIEWED_PUBLIC_KEYS_ONLY'
    return {'status': status, 'reviewed': reviewed, 'remaining': remaining,
            'fixture_digest_matches': exact_fixture,
            'publication_ready': False, 'merge_authority': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    a = p.parse_args()
    try:
        r = classify(a.root, decode_json(a.report.read_bytes()))
    except (OSError, ValueError, RecursionError):
        r = {'status': 'REVIEW_REQUIRED', 'publication_ready': False, 'merge_authority': False}
    print(json.dumps(r, indent=2))
    return 0 if r['status'] in REVIEWED_STATUSES else 2


if __name__ == '__main__':
    raise SystemExit(main())
