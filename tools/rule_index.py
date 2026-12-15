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
                                     show applicable rules by status

Standard library only.
"""

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

import profiles
from profiles import CAPABILITIES, GENERAL_AREAS, OPT_IN_AREAS, SCOPES, SHAPES, SUBJECTS, VERSION, EntryError

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index' / 'rules.json'

# Directories whose Markdown holds no rule of the catalog: templates carry
# placeholder entries, and the index directory describes the index itself.
SKIPPED_DIRS = ('templates/', 'index/')

STATUSES = ('decided', 'proposed')
DETECT_KINDS = ('lint', 'search', 'judgement')

HEADING = re.compile(r'^### (?P<area>[a-z]+):(?P<name>[a-z0-9]+(?:-[a-z0-9]+)*) — (?P<title>.+)$')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')
FIELD = re.compile(r'^\*(Status|Subject|Check|Detect|Applies|Since|Changed):\*\s*(.*)$')


def tracked_markdown(root: Path) -> list[str]:
    """Return the tracked and new Markdown files that can hold rule entries."""
    listed = subprocess.run(
        ['git', '-C', str(root), 'ls-files', '-z', '--cached', '--others', '--exclude-standard', '*.md'],
        check=True,
        capture_output=True,
        timeout=60,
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
        elif (
            match
            and match.group(1)[0] == opener[0]
            and len(match.group(1)) >= len(opener)
            and not line[match.end() :].strip()
        ):
            opener = None
            masked.append(True)
        else:
            masked.append(opener is not None)
    if opener is not None:
        raise EntryError('unclosed code fence')
    return masked


def anchor_for(heading_text: str) -> str:
    """Return the anchor GitHub gives a heading."""
    # GitHub renders bare HTML tags away but keeps inline code literal.
    heading_text = re.sub(
        r'`[^`]*`|</?[A-Za-z][\w-]*>', lambda m: m[0] if m[0].startswith('`') else '', heading_text
    )
    kept = re.sub(r'[^\w\- ]', '', heading_text.lower())
    return kept.replace(' ', '-')


def parse_applies(value: str, rule_id: str) -> dict:
    """Parse an *Applies:* value such as 'cli, service; scope: production'."""
    shapes: list[str] = []
    scopes: list[str] = []
    capabilities: list[str] = []
    for part in (p.strip() for p in value.rstrip('.').split(';')):
        if not part:
            raise EntryError(f'{rule_id}: empty *Applies:* selector')
        if part.startswith('scope:'):
            names, allowed, target = part[len('scope:') :], SCOPES, scopes
        elif part.startswith('capability:'):
            names, allowed, target = part[len('capability:') :], CAPABILITIES, capabilities
        else:
            names, allowed, target = part, SHAPES, shapes
        if target:
            raise EntryError(f'{rule_id}: repeated selector group')
        for name in (n.strip() for n in names.split(',')):
            if name not in allowed:
                raise EntryError(
                    f'{rule_id}: *Applies:* names {name!r}; expected one of {", ".join(allowed)}'
                )
            if name in target:
                raise EntryError(f'{rule_id}: duplicate selector {name}')
            target.append(name)
    return {'shapes': sorted(shapes), 'scopes': sorted(scopes), 'capabilities': sorted(capabilities)}


def parse_entry(path: str, heading: re.Match, body: list[str], fenced: list[bool]) -> dict:
    """Turn one entry's lines into an index record, or raise EntryError."""
    rule_id = f'{heading["area"]}:{heading["name"]}'
    fields: dict[str, str] = {}
    current = None
    labels = ('Why', 'Good', 'Bad')
    positions = {}
    for i, (line, in_fence) in enumerate(zip(body, fenced)):
        if in_fence:
            current = None
            continue
        match = FIELD.match(line)
        if match:
            current = match.group(1)
            if current in fields:
                raise EntryError(f'{rule_id}: two *{current}:* lines')
            fields[current] = match.group(2).strip()
        elif re.match(r'^\s*\*+[\w-]+\*?:\*', line) or re.match(
            r'^\*+(?:Status|Check|Subject|Applies|Since|Changed|Detect)\b', line
        ):
            raise EntryError(f'{rule_id}: unknown or malformed field {line!r}')
        elif current and line.strip():
            fields[current] += ' ' + line.strip()
        else:
            current = None
        for label in labels:
            if line.startswith((label + ':', label + ' (')):
                if label == 'Why' and not any(part.strip() for part in body[:i]):
                    raise EntryError(f'{rule_id}: missing requirement')
                positions.setdefault(label, i)

    missing = [label for label in labels if label not in positions]
    missing += [f'*{name}:*' for name in ('Status', 'Check') if name not in fields]
    if missing:
        raise EntryError(f'{rule_id} ({path}): missing {", ".join(missing)}')

    if list(positions) != list(labels):
        raise EntryError(f'{rule_id}: expected Why, Good, Bad in order')
    for label, start in positions.items():
        if not body[start].rstrip().endswith(':'):
            continue
        for j in range(start + 1, len(body)):
            if not body[j].strip() or (fenced[j] and FENCE.match(body[j])):
                continue
            if j in positions.values() or (not fenced[j] and FIELD.match(body[j])):
                raise EntryError(f'{rule_id}: empty {label}')
            break
        else:
            raise EntryError(f'{rule_id}: empty {label}')
    if not heading['title'].strip() or any(not v for v in fields.values()):
        raise EntryError(f'{rule_id}: empty title or field')
    default = (
        'repository' if heading['area'] in GENERAL_AREAS and heading['area'] != 'shapes' else 'component'
    )
    subject = fields.get('Subject', default)
    if subject not in SUBJECTS:
        raise EntryError(f'{rule_id}: unknown subject {subject!r}')
    status = fields['Status'].rstrip('.')
    if status not in STATUSES:
        raise EntryError(f'{rule_id}: *Status:* is {status!r}; expected decided or proposed')

    check = fields['Check']
    detect = None
    if 'Detect' in fields:
        kind = fields['Detect'].split(':', 1)[0].strip()
        if kind not in DETECT_KINDS or not fields['Detect'].partition(':')[2].strip():
            raise EntryError(f'{rule_id}: *Detect:* starts {kind!r}; expected lint, search or judgement')
        detect = {'kind': kind, 'text': fields['Detect']}

    for name in ('Since', 'Changed'):
        if name in fields and not VERSION.fullmatch(fields[name].rstrip('.')):
            raise EntryError(f'{rule_id}: *{name}:* is not a version such as 1.2.0')

    text = '\n'.join([heading.group(0), *body]).strip() + '\n'
    return {
        'id': rule_id,
        'subject': subject,
        'area': heading['area'],
        'title': heading['title'].strip(),
        'file': path,
        'anchor': anchor_for(heading.group(0)[4:]),
        'status': status,
        'check': {'kind': 'review' if check.lower().startswith('review') else 'declared', 'text': check},
        'detect': detect,
        'applies': parse_applies(fields['Applies'], rule_id)
        if 'Applies' in fields
        else {'shapes': [], 'scopes': [], 'capabilities': []},
        'since': fields['Since'].rstrip('.') if 'Since' in fields else None,
        'changed': fields['Changed'].rstrip('.') if 'Changed' in fields else None,
        'digest': hashlib.sha256(text.encode('utf-8')).hexdigest(),
    }


def parse_file(path: str, text: str) -> tuple[list[dict], list[str]]:
    """Return the records of one file and the errors found in it."""
    lines = text.split('\n')
    try:
        fenced = mask_fences(lines)
    except EntryError as exc:
        return [], [f'{path}: {exc}']
    starts = [i for i, line in enumerate(lines) if not fenced[i] and HEADING.match(line)]
    records, errors = [], []
    inside = False
    for i, line in enumerate(lines):
        if fenced[i]:
            continue
        if re.match(r'^#{1,3} ', line):
            inside = bool(HEADING.match(line))
        if not inside and FIELD.match(line):
            errors.append(f'{path}:{i + 1}: field without a valid rule heading')
        if re.match(r'^\s*#{2,}\s*[\w-]+\s*:[\w-]', line) and not HEADING.match(line):
            errors.append(f'{path}:{i + 1}: malformed rule heading')
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        for i in range(start + 1, end):
            if not fenced[i] and re.match(r'^#{1,3} ', lines[i]):
                end = i
                break
        try:
            records.append(
                parse_entry(
                    path, HEADING.match(lines[start]), lines[start + 1 : end], fenced[start + 1 : end]
                )
            )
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

    version_path = root / 'VERSION'
    version = version_path.read_text(encoding='utf-8').strip() if version_path.exists() else ''
    if not VERSION.fullmatch(version):
        errors.append(f'VERSION holds {version!r}; expected a version such as 1.2.0')
    else:
        for r in records:
            since = r['since'] or '0.1.0'
            changed = r['changed'] or since
            versions = [tuple(map(int, v.split('.'))) for v in (since, changed, version)]
            if versions != sorted(versions):
                errors.append(f'{r["id"]}: expected Since <= Changed <= VERSION')
    records.sort(key=lambda record: record['id'])
    return {'schema_version': 1, 'version': version, 'summary': summarize(records), 'rules': records}, errors


def summarize(records: list[dict]) -> dict:
    """Count the rules of each area by status, check kind and detect line."""
    areas: dict[str, dict] = {}
    for record in records:
        row = areas.setdefault(
            record['area'],
            {
                'rules': 0,
                'decided': 0,
                'proposed': 0,
                'declared': 0,
                'review': 0,
                'detect': 0,
            },
        )
        row['rules'] += 1
        row[record['status']] += 1
        row[record['check']['kind']] += 1
        row['detect'] += 1 if record['detect'] else 0
    total = {
        key: sum(row[key] for row in areas.values())
        for key in ('rules', 'decided', 'proposed', 'declared', 'review', 'detect')
    }
    return {'areas': areas, 'total': total}


def render(index: dict) -> str:
    """Serialize the index for people and for diffs: indented, sorted, one trailing newline."""
    return json.dumps(index, indent=2, sort_keys=True, ensure_ascii=False) + '\n'


def by_id(index: dict) -> dict:
    """Validate the snapshot before using its IDs as a baseline."""
    if not isinstance(index, dict) or not isinstance(index.get('rules'), list):
        raise EntryError('invalid index')
    result = {}
    for rule in index['rules']:
        if not isinstance(rule, dict) or not isinstance(rule.get('id'), str) or rule['id'] in result:
            raise EntryError('invalid or duplicate baseline ID')
        result[rule['id']] = rule
    return result


def compare(old: dict, new: dict) -> dict:
    """Report observable changes. A digest alone cannot classify a text edit."""
    if type(old.get('schema_version')) is not int or old['schema_version'] != new['schema_version']:
        raise EntryError('incompatible index schema')
    before, after = by_id(old), by_id(new)
    changes = {}
    for key in sorted(before.keys() | after.keys()):
        if key not in before or key not in after:
            changes[key] = ['added' if key in after else 'removed']
            continue
        left, right = before[key], after[key]
        fields = [
            name
            for name in (
                'status',
                'subject',
                'applies',
                'check',
                'detect',
                'since',
                'changed',
                'file',
                'anchor',
            )
            if left[name] != right[name]
        ]
        if left['digest'] != right['digest']:
            fields.append('text')
        if fields:
            changes[key] = fields
    return {'from': old['version'], 'to': new['version'], 'changes': changes}


def check_removed(index: dict, base: str) -> None:
    """Check against committed data even after the working index is rebuilt."""
    revision = subprocess.run(
        ['git', 'rev-parse', '--verify', '--end-of-options', base + '^{commit}'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if revision.returncode:
        raise EntryError(f'cannot resolve baseline {base!r}')
    sha = revision.stdout.strip()
    tracked = subprocess.run(
        ['git', 'ls-tree', '--name-only', sha, 'index/rules.json'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    if tracked.stdout:
        previous = subprocess.run(
            ['git', 'show', sha + ':index/rules.json'], cwd=ROOT, capture_output=True, timeout=30, check=True
        )
        ids = by_id(json.loads(previous.stdout)).keys()
    else:
        # Bootstrap against the Markdown catalog before the first release.
        archive = subprocess.run(
            ['git', 'archive', sha, '--', '*.md'], cwd=ROOT, capture_output=True, timeout=30, check=True
        )
        ids = set()
        with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as files:
            for entry in files:
                if not entry.isfile() or entry.name.startswith(SKIPPED_DIRS):
                    continue
                records, errors = parse_file(entry.name, files.extractfile(entry).read().decode())
                if errors:
                    raise EntryError(errors[0])
                ids.update(r['id'] for r in records)
    removed = ids - by_id(index).keys()
    if removed:
        log = (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8')
        acknowledged = set(re.findall(r'^- Removed: `([a-z]+:[a-z0-9-]+)`\.$', log, re.M))
        if removed - acknowledged:
            raise EntryError('missing IDs: ' + ', '.join(sorted(removed - acknowledged)))


def query(index: dict, args: argparse.Namespace) -> None:
    """Print a profile without touching the generated file."""
    if args.manifest is not None:
        items = profiles.read_manifest(Path(args.manifest), index['version'], args.path)
    else:
        parts = args.profile.split(':')
        if len(parts) != 3:
            raise EntryError('expected areas:shape:scope')
        items = [
            profiles.component(
                {
                    'path': '.',
                    'areas': parts[0].split(',') if parts[0] else [],
                    'shape': parts[1],
                    'scope': parts[2],
                    'capabilities': args.capability or [],
                }
            )
        ]
    result = profiles.select(index, items, args.status or 'all')
    if args.json:
        print(render(result), end='')
        return
    for rule in result['repository']:
        print('repository', rule['status'], rule['id'], sep='\t')
    for item in result['component']:
        for rule in item['rules']:
            print(item['path'], rule['status'], rule['id'], sep='\t')


def main(argv: list[str]) -> int:
    """Run one operation. Only the default operation writes the index."""
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true')
    group.add_argument('--profile', metavar='AREAS:SHAPE:SCOPE')
    group.add_argument('--manifest', metavar='FILE')
    group.add_argument('--compare', metavar='PREVIOUS_JSON')
    parser.add_argument('--base', metavar='GIT_REVISION', default='HEAD')
    parser.add_argument('--path')
    parser.add_argument('--capability', action='append', choices=CAPABILITIES)
    parser.add_argument('--status', choices=STATUSES + ('all',))
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    selecting = args.profile is not None or args.manifest is not None
    if args.path is not None and args.manifest is None:
        parser.error('--path requires --manifest')
    if args.capability and args.profile is None:
        parser.error('--capability requires --profile')
    if (args.json or args.status) and not selecting:
        parser.error('--json and --status require a profile or manifest')
    try:
        index, errors = build(ROOT)
        if not index['rules']:
            errors.append('empty catalog')
        if errors:
            for error in errors:
                print(f'FAIL std:rule-entry {error}', file=sys.stderr)
            return 1
        if selecting:
            check_removed(index, args.base)
            query(index, args)
            return 0
        if args.compare is not None:
            previous = json.loads(Path(args.compare).read_text(encoding='utf-8'))
            by_id(previous)
            print(render(compare(previous, index)), end='')
            return 0
        check_removed(index, args.base)
        rendered = render(index)
        if args.check:
            if not INDEX.exists() or INDEX.read_bytes() != rendered.encode('utf-8'):
                print('FAIL std:rule-index stale index; run make index', file=sys.stderr)
                return 1
            print(f'ok: {index["summary"]["total"]} at version {index["version"]}')
            return 0
        INDEX.parent.mkdir(exist_ok=True)
        INDEX.write_bytes(rendered.encode('utf-8'))
        print(f'wrote {INDEX.relative_to(ROOT)}: {len(index["rules"])} rules')
        return 0
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
