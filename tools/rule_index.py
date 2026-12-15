#!/usr/bin/env python3
"""Build and check the rule index.

Reads every rule entry in the guides (the form is defined in
general/standards.md, "The rule entry") and writes index/rules.json: one
record per rule with its ID, title, file, anchor, status, what checks it, how
to detect a break, which shapes and scopes it applies to, and a digest of its
text.

    tools/rule_index.py              write index/rules.json
    tools/rule_index.py --check      fail on a malformed entry or a stale index
    tools/rule_index.py --profile python,sql:cli:production
                                     print the rule IDs a project of that
                                     profile follows

Standard library only.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index' / 'rules.json'
VERSION_FILE = ROOT / 'VERSION'

# Directories whose Markdown holds no rule of the catalog: templates carry
# placeholder entries, and the index directory describes the index itself.
SKIPPED_DIRS = ('templates/', 'index/')

# Areas every repository follows, whatever its language (std:areas).
GENERAL_AREAS = ('agents', 'deps', 'docs', 'git', 'log', 'shapes', 'std', 'verify')

# Areas a repository follows when it names them in its profile (std:areas).
OPT_IN_AREAS = (
    'cpp', 'go', 'lua', 'plugins', 'python', 'shell', 'sql', 'swift',
    'typescript', 'zig',
)

# Shape and scope names an *Applies:* line may use (std:applies-line).
SHAPES = ('cli', 'library', 'service', 'workflow', 'app', 'web-app', 'plugin', 'test-harness')
SCOPES = ('vertical-slice', 'production')

STATUSES = ('decided', 'proposed')
DETECT_KINDS = ('lint', 'search', 'judgement')

HEADING = re.compile(r'^### (?P<area>[a-z]+):(?P<name>[a-z0-9-]+) — (?P<title>.+)$')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')
FIELD = re.compile(r'^\*(Status|Check|Detect|Applies|Since|Changed):\*\s*(.*)$')
VERSION = re.compile(r'^\d+\.\d+\.\d+$')


class EntryError(ValueError):
    """A rule entry, or the catalog as a whole, breaks the entry form."""


def tracked_markdown(root: Path) -> list[str]:
    """Return the tracked Markdown files that can hold rule entries."""
    listed = subprocess.run(
        ['git', '-C', str(root), 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '*.md'],
        check=True, capture_output=True, timeout=60,
    ).stdout.decode('utf-8')
    paths = sorted(p for p in listed.split('\0') if p)
    return [p for p in paths if not p.startswith(SKIPPED_DIRS) and not (root / p).is_symlink()]


def mask_fences(lines: list[str]) -> list[bool]:
    """Say, for each line, whether it is a fence line or inside a fenced block."""
    masked = []
    opener = None
    for line in lines:
        match = FENCE.match(line)
        if match and opener is None:
            opener = match.group(1)
            masked.append(True)
        elif match and match.group(1)[0] == opener[0] and len(match.group(1)) >= len(opener):
            opener = None
            masked.append(True)
        else:
            masked.append(opener is not None)
    return masked


def anchor_for(heading_text: str) -> str:
    """Return the anchor GitHub gives a heading."""
    kept = re.sub(r'[^\w\- ]', '', heading_text.lower())
    return kept.replace(' ', '-')


def parse_applies(value: str, rule_id: str) -> dict:
    """Parse an *Applies:* value such as 'cli, service; scope: production'."""
    shapes: list[str] = []
    scopes: list[str] = []
    for part in (p.strip() for p in value.rstrip('.').split(';')):
        if not part:
            continue
        if part.startswith('scope:'):
            names, allowed, target = part[len('scope:'):], SCOPES, scopes
        else:
            names, allowed, target = part, SHAPES, shapes
        for name in (n.strip() for n in names.split(',')):
            if name not in allowed:
                raise EntryError(f'{rule_id}: *Applies:* names {name!r}; expected one of {", ".join(allowed)}')
            target.append(name)
    return {'shapes': sorted(set(shapes)), 'scopes': sorted(set(scopes))}


def parse_entry(path: str, heading: re.Match, body: list[str], fenced: list[bool]) -> dict:
    """Turn one entry's lines into an index record, or raise EntryError."""
    rule_id = f'{heading["area"]}:{heading["name"]}'
    fields: dict[str, str] = {}
    current = None
    has = {'Why': False, 'Good': False, 'Bad': False}
    for line, in_fence in zip(body, fenced):
        if in_fence:
            current = None
            continue
        match = FIELD.match(line)
        if match:
            current = match.group(1)
            if current in fields:
                raise EntryError(f'{rule_id}: two *{current}:* lines')
            fields[current] = match.group(2).strip()
        elif current and line.strip():
            fields[current] += ' ' + line.strip()
        else:
            current = None
        for label in has:
            if line.startswith((label + ':', label + ' (')):
                has[label] = True

    missing = [label for label, found in has.items() if not found]
    missing += [f'*{name}:*' for name in ('Status', 'Check') if name not in fields]
    if missing:
        raise EntryError(f'{rule_id} ({path}): missing {", ".join(missing)}')

    status = fields['Status'].rstrip('.')
    if status not in STATUSES:
        raise EntryError(f'{rule_id}: *Status:* is {status!r}; expected decided or proposed')

    check = fields['Check']
    detect = None
    if 'Detect' in fields:
        kind = fields['Detect'].split(':', 1)[0].strip()
        if kind not in DETECT_KINDS:
            raise EntryError(f'{rule_id}: *Detect:* starts {kind!r}; expected lint, search or judgement')
        detect = {'kind': kind, 'text': fields['Detect']}

    for name in ('Since', 'Changed'):
        if name in fields and not VERSION.match(fields[name].rstrip('.')):
            raise EntryError(f'{rule_id}: *{name}:* is not a version such as 1.2.0')

    text = '\n'.join([heading.group(0), *body]).strip() + '\n'
    return {
        'id': rule_id,
        'area': heading['area'],
        'title': heading['title'].strip(),
        'file': path,
        'anchor': anchor_for(heading.group(0)[4:]),
        'status': status,
        'check': {'kind': 'review' if check.lower().startswith('review') else 'automated', 'text': check},
        'detect': detect,
        'applies': parse_applies(fields.get('Applies', ''), rule_id),
        'since': fields['Since'].rstrip('.') if 'Since' in fields else None,
        'changed': fields['Changed'].rstrip('.') if 'Changed' in fields else None,
        'digest': hashlib.sha256(text.encode('utf-8')).hexdigest(),
    }


def parse_file(path: str, text: str) -> tuple[list[dict], list[str]]:
    """Return the records of one file and the errors found in it."""
    lines = text.split('\n')
    fenced = mask_fences(lines)
    starts = [i for i, line in enumerate(lines) if not fenced[i] and HEADING.match(line)]
    records, errors = [], []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        for i in range(start + 1, end):
            if not fenced[i] and re.match(r'^#{1,3} ', lines[i]):
                end = i
                break
        try:
            records.append(parse_entry(path, HEADING.match(lines[start]), lines[start + 1:end], fenced[start + 1:end]))
        except EntryError as error:
            errors.append(str(error))
    return records, errors


def build(root: Path) -> tuple[dict, list[str]]:
    """Return the index of the catalog under root and every error found."""
    records, errors = [], []
    for path in tracked_markdown(root):
        found, bad = parse_file(path, (root / path).read_text(encoding='utf-8'))
        records += found
        errors += bad

    seen: dict[str, str] = {}
    for record in records:
        if record['id'] in seen:
            errors.append(f'{record["id"]}: defined in {seen[record["id"]]} and in {record["file"]}')
        seen[record['id']] = record['file']
        if record['area'] not in GENERAL_AREAS + OPT_IN_AREAS:
            errors.append(f'{record["id"]}: area {record["area"]!r} is not listed in std:areas')

    version = VERSION_FILE.read_text(encoding='utf-8').strip() if VERSION_FILE.exists() else ''
    if not VERSION.match(version):
        errors.append(f'VERSION holds {version!r}; expected a version such as 1.2.0')

    records.sort(key=lambda record: record['id'])
    return {'version': version, 'summary': summarize(records), 'rules': records}, errors


def summarize(records: list[dict]) -> dict:
    """Count the rules of each area by status, check kind and detect line."""
    areas: dict[str, dict] = {}
    for record in records:
        row = areas.setdefault(record['area'], {
            'rules': 0, 'decided': 0, 'proposed': 0, 'automated': 0, 'review': 0, 'detect': 0,
        })
        row['rules'] += 1
        row[record['status']] += 1
        row[record['check']['kind']] += 1
        row['detect'] += 1 if record['detect'] else 0
    total = {key: sum(row[key] for row in areas.values()) for key in
             ('rules', 'decided', 'proposed', 'automated', 'review', 'detect')}
    return {'areas': areas, 'total': total}


def render(index: dict) -> str:
    """Serialize the index for people and for diffs: indented, sorted, one trailing newline."""
    return json.dumps(index, indent=2, sort_keys=True, ensure_ascii=False) + '\n'


def rules_for_profile(index: dict, profile: str) -> list[str]:
    """Return the IDs a project with the profile 'areas:shape:scope' follows."""
    parts = profile.split(':')
    if len(parts) != 3:
        raise EntryError('a profile is <areas>:<shape>:<scope>, such as python,sql:cli:production')
    areas = [a for a in parts[0].split(',') if a]
    shape, scope = parts[1], parts[2]
    unknown = [a for a in areas if a not in OPT_IN_AREAS]
    if unknown or shape not in SHAPES or scope not in SCOPES:
        raise EntryError(f'unknown profile part in {profile!r}; areas: {", ".join(OPT_IN_AREAS)}; '
                         f'shapes: {", ".join(SHAPES)}; scopes: {", ".join(SCOPES)}')
    chosen = []
    for record in index['rules']:
        if record['area'] not in GENERAL_AREAS and record['area'] not in areas:
            continue
        applies = record['applies']
        if applies['shapes'] and shape not in applies['shapes']:
            continue
        if applies['scopes'] and scope not in applies['scopes']:
            continue
        chosen.append(record['id'])
    return chosen


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description='Build and check the rule index.')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true',
                       help='fail on a malformed entry or when index/rules.json is stale')
    group.add_argument('--profile', metavar='AREAS:SHAPE:SCOPE',
                       help='print the rule IDs a project of this profile follows')
    args = parser.parse_args(argv)

    index, errors = build(ROOT)
    for error in errors:
        print(f'FAIL std:rule-entry {error}', file=sys.stderr)
    if errors:
        return 1

    if args.profile:
        try:
            print('\n'.join(rules_for_profile(index, args.profile)))
        except EntryError as error:
            print(f'error: {error}', file=sys.stderr)
            return 2
        return 0

    rendered = render(index)
    if args.check:
        current = INDEX.read_text(encoding='utf-8') if INDEX.exists() else ''
        if current != rendered:
            print('FAIL std:rule-index index/rules.json is stale; run `make index`', file=sys.stderr)
            return 1
        total = index['summary']['total']
        print(f'ok: {total["rules"]} rules, {total["decided"]} decided, {total["proposed"]} proposed; '
              f'index is current at version {index["version"]}')
        return 0

    INDEX.parent.mkdir(exist_ok=True)
    INDEX.write_text(rendered, encoding='utf-8')
    print(f'wrote {INDEX.relative_to(ROOT)}: {index["summary"]["total"]["rules"]} rules')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
