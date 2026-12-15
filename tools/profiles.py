"""Validate consumer manifests and select rules from a catalog snapshot."""

import re
import tomllib
from pathlib import Path, PurePosixPath

GENERAL_AREAS = ('agents', 'deps', 'docs', 'git', 'log', 'shapes', 'std', 'verify')
OPT_IN_AREAS = (
    'cpp',
    'go',
    'lua',
    'plugins',
    'python',
    'shell',
    'sql',
    'swift',
    'typescript',
    'zig',
)
SHAPES = ('cli', 'library', 'service', 'workflow', 'app', 'web-app', 'plugin', 'test-harness')
SCOPES = ('vertical-slice', 'production')
CAPABILITIES = ('http-api', 'rpc-api', 'http-client', 'persistence', 'multi-tenant')
SUBJECTS = ('catalog', 'organization', 'repository', 'component')
VERSION = re.compile(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}')


class EntryError(ValueError):
    """A catalog entry or a consumer profile is invalid."""


def relative_path(value: str) -> PurePosixPath:
    """Accept only canonical, repository-relative paths on every host."""
    if not isinstance(value, str) or not value or value != value.strip():
        raise EntryError(f'invalid path {value!r}')
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or '..' in path.parts
        or str(path) != value
        or any(c in value for c in '\\:\0\n\r\t')
    ):
        raise EntryError(f'invalid path {value!r}')
    return path


def names(values: list, allowed: tuple, field: str) -> list[str]:
    """Reject duplicate and unknown selectors, including non-string values."""
    if not isinstance(values, list) or any(v not in allowed for v in values):
        raise EntryError(f'{field} must be a list drawn from {", ".join(allowed)}')
    if len(set(values)) != len(values):
        raise EntryError(f'duplicate {field}')
    return sorted(values)


def component(data: dict) -> dict:
    """Validate a single component, including its optional capabilities."""
    required = {'path', 'areas', 'shape', 'scope'}
    if not isinstance(data, dict) or not required <= data.keys() <= required | {'capabilities'}:
        raise EntryError('expected path, areas, shape, scope and optional capabilities')
    relative_path(data['path'])
    if data['shape'] not in SHAPES or data['scope'] not in SCOPES:
        raise EntryError('unknown shape or scope')
    return {
        **data,
        'areas': names(data['areas'], OPT_IN_AREAS, 'areas'),
        'capabilities': names(data.get('capabilities', []), CAPABILITIES, 'capabilities'),
    }


def read_manifest(path: Path, version: str, target: str | None = None) -> list[dict]:
    """Load a pinned manifest and optionally select the nearest enclosing component."""
    with path.open('rb') as stream:
        data = tomllib.load(stream)
    if (
        set(data) != {'schema_version', 'version', 'component'}
        or type(data['schema_version']) is not int
        or data['schema_version'] != 1
    ):
        raise EntryError('expected schema_version = 1, version and [[component]]')
    if data['version'] != version:
        raise EntryError(f'profile pins {data["version"]!r}, catalog is {version}')
    if not isinstance(data['component'], list) or not data['component']:
        raise EntryError('expected at least one [[component]]')
    items = sorted(map(component, data['component']), key=lambda item: item['path'])
    if len({item['path'] for item in items}) != len(items):
        raise EntryError('duplicate component path')
    if target is None:
        return items
    file = relative_path(target)
    matches = [item for item in items if file.is_relative_to(item['path'])]
    if not matches:
        raise EntryError(f'no component covers {target!r}')
    return [max(matches, key=lambda item: len(PurePosixPath(item['path']).parts))]


def applies(record: dict, item: dict) -> bool:
    """Match every specified dimension. Capability alternatives use any-of."""
    if record['subject'] in ('catalog', 'organization'):
        return False
    if record['area'] not in GENERAL_AREAS and record['area'] not in item['areas']:
        return False
    filters = record['applies']
    return (
        (not filters['shapes'] or item['shape'] in filters['shapes'])
        and (not filters['scopes'] or item['scope'] in filters['scopes'])
        and (not filters['capabilities'] or bool(set(filters['capabilities']) & set(item['capabilities'])))
    )


def select(index: dict, items: list[dict], status: str) -> dict:
    """Emit repository rules once and preserve component ownership and status."""
    rules = [r for r in index['rules'] if status in ('all', r['status'])]
    return {
        'version': index['version'],
        'schema_version': index['schema_version'],
        'repository': [
            r for r in rules if r['subject'] == 'repository' and any(applies(r, item) for item in items)
        ],
        'component': [
            {**item, 'rules': [r for r in rules if r['subject'] == 'component' and applies(r, item)]}
            for item in items
        ],
    }
