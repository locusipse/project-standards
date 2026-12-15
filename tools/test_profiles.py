"""Exercise the command line, consumer profiles and release safety."""

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import profiles
import rule_index as catalog


class Profiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads(catalog.INDEX.read_text())
        cls.example = catalog.ROOT / 'templates/standards.toml'

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, catalog.__file__, *args], capture_output=True, text=True, timeout=15, check=False
        )
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout

    def test_manifest_and_status(self):
        data = json.loads(self.cli('--manifest', self.example, '--status', 'decided', '--json'))
        self.assertEqual([c['path'] for c in data['component']], ['.', 'web'])
        self.assertTrue(data['repository'])
        for group in [data['repository'], *(c['rules'] for c in data['component'])]:
            self.assertTrue(group)
            self.assertEqual({r['status'] for r in group}, {'decided'})
            self.assertFalse(any(r['subject'] in ('catalog', 'organization') for r in group))

    def test_component_boundaries(self):
        for target, expected in [('web/src/page.ts', 'web'), ('website/main.ts', '.'), ('web', 'web')]:
            items = profiles.read_manifest(self.example, self.index['version'], target)
            self.assertEqual([item['path'] for item in items], [expected])

    def test_invalid_manifests(self):
        text = self.example.read_text()
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'standards.toml'
            for old, new in [
                ('"web"', '"."'),
                ('"web"', '"/abs"'),
                ('"web"', '"a/../b"'),
                ('"web"', '"./web"'),
                ('"web"', '"C:/a"'),
                ('"web"', '"web/"'),
                ('schema_version = 1', 'schema_version = true'),
                ('schema_version = 1', 'schema_version = 2'),
                ('version = "0.1.0"', 'version = "9.0.0"'),
                ('"typescript"', '"unknown"'),
                ('"sql"', '"typescript"'),
                ('"production"', '"test"'),
                ('"service"', '"bad"'),
                ('capabilities', 'capability'),
                ('"http-client"', '"unknown"'),
                ('areas =', 'tags ='),
                ('[[component]]', '[component]'),
            ]:
                with self.subTest(new=new), self.assertRaises(ValueError):
                    file.write_text(text.replace(old, new))
                    profiles.read_manifest(file, self.index['version'])

    def test_uncovered_path(self):
        with tempfile.TemporaryDirectory() as temp:
            file = Path(temp) / 'standards.toml'
            file.write_text(self.example.read_text().replace('"."', '"api"'))
            with self.assertRaisesRegex(ValueError, 'no component'):
                profiles.read_manifest(file, self.index['version'], 'other')

    def test_actual_profiles(self):
        for profile, included, excluded in [
            ('swift:library:production', 'swift:no-force', 'swift:gate'),
            ('zig:cli:production', 'zig:cli-main', 'zig:docs-step'),
            ('python,sql:cli:production', 'python:cli-output', 'shapes:library-contracts'),
            ('typescript:web-app:vertical-slice', 'typescript:flow-tests', 'shapes:service-health'),
        ]:
            output = self.cli('--profile', profile)
            ids = {line.split('\t')[-1] for line in output.splitlines()}
            self.assertIn(included, ids)
            self.assertNotIn(excluded, ids)
            self.assertNotIn('std:rule-index', ids)
            self.assertNotIn('std:rule-entry', ids)

    def test_capability_across_scopes(self):
        for scope in profiles.SCOPES:
            args = ('--profile', 'typescript:service:' + scope, '--status', 'proposed')
            self.assertNotIn('shapes:service-tenant-explicit', self.cli(*args))
            result = self.cli(*args, '--capability', 'multi-tenant', '--capability', 'persistence')
            self.assertIn('proposed\tshapes:service-tenant-explicit', result)
            self.assertEqual('shapes:production-recoverable' in result, scope == 'production')

    def test_bad_queries_do_not_write(self):
        before = catalog.INDEX.stat().st_mtime_ns
        for args in [
            ('--profile', ''),
            ('--profile', 'python:wrong:production'),
            ('--json',),
            ('--path', 'web'),
            ('--manifest', ''),
        ]:
            self.cli(*args, success=False)
        self.assertEqual(before, catalog.INDEX.stat().st_mtime_ns)

    def test_compare(self):
        result = json.loads(self.cli('--compare', catalog.INDEX))
        self.assertEqual(result['changes'], {})
        previous = copy.deepcopy(self.index)
        first, second = previous['rules'][:2]
        first['status'] = 'former'
        first['digest'] = 'different'
        first['applies']['scopes'] = ['production']
        second['id'] = 'former:id'
        changes = catalog.compare(previous, self.index)['changes']
        self.assertEqual(changes[first['id']], ['status', 'applies', 'text'])
        self.assertEqual(changes[second['id']], ['removed'])
        self.assertEqual(changes[self.index['rules'][1]['id']], ['added'])
        previous['schema_version'] = 2
        with self.assertRaises(ValueError):
            catalog.compare(previous, self.index)

    def test_anchors(self):
        anchors = {r['id']: r['anchor'] for r in self.index['rules']}
        for key, suffix in [
            ('lua:naming', 'thing_methods-_-for-unused-values'),
            ('lua:activity-names', 'namespacenameversion'),
            ('python:test-beside-module', 'test_modulepy'),
        ]:
            self.assertTrue(anchors[key].endswith(suffix))
        self.assertEqual(catalog.anchor_for('x <name>'), 'x-')
        self.assertEqual(catalog.anchor_for('x `<name>`'), 'x-name')

    def test_stale_index_and_missing_id(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ['rule_index.py', 'profiles.py']:
                (root / 'tools').mkdir(exist_ok=True)
                shutil.copy(catalog.ROOT / 'tools' / name, root / 'tools')
            (root / 'index').mkdir()
            shutil.copy(catalog.INDEX, root / 'index/rules.json')
            shutil.copy(catalog.ROOT / 'VERSION', root)
            for args in [
                ('init', '-q'),
                ('add', '.'),
                (
                    '-c',
                    'user.name=Test',
                    '-c',
                    'user.email=test@example.invalid',
                    'commit',
                    '-qm',
                    'test',
                    '--no-gpg-sign',
                ),
            ]:
                subprocess.run(['git', *args], cwd=root, check=True, timeout=15)
            shutil.copy(catalog.ROOT / 'CHANGELOG.md', root)
            shutil.copy(catalog.ROOT / 'general/git.md', root)
            tool = [sys.executable, 'tools/rule_index.py']

            def fail(fragment, *args):
                result = subprocess.run(
                    [*tool, *args], cwd=root, text=True, capture_output=True, timeout=15, check=False
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(fragment, result.stderr)

            fail('missing IDs')
            fail('missing IDs', '--check')
            for path in catalog.tracked_markdown(catalog.ROOT):
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(catalog.ROOT / path, root / path)
            (root / 'git.md').unlink()
            (root / 'index/rules.json').write_text('{}')
            fail('stale index', '--check')
            subprocess.run(tool, cwd=root, check=True, timeout=15, capture_output=True)
            self.assertEqual((root / 'index/rules.json').read_bytes(), catalog.INDEX.read_bytes())
