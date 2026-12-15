"""Tests for rule_index: parsing entries, rejecting malformed ones, profiles."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rule_index  # noqa: E402

ENTRY = """# Guide

### demo:first-rule — the first rule in one line

What must hold.

Why: a reason.

Good:

```python
### demo:inside-a-fence — not a rule
ok()
```

Bad (a note about the snippet):

```python
not_ok()
```

*Status:* decided
*Check:* lint
(`demo:first-rule`).
*Detect:* search: `not_ok\\(` in `src/**/*.py`.
*Applies:* cli, service; scope: production
*Since:* 0.2.0

## Next section

Prose that belongs to no entry. Why: it follows a heading.
"""


def record(text: str = ENTRY) -> dict:
    records, errors = rule_index.parse_file('demo/README.md', text)
    if errors:
        raise AssertionError(errors)
    return records[0]


class ParseEntryTest(unittest.TestCase):
    def test_reads_every_field_of_a_complete_entry(self):
        found = record()
        self.assertEqual(found['id'], 'demo:first-rule')
        self.assertEqual(found['title'], 'the first rule in one line')
        self.assertEqual(found['status'], 'decided')
        self.assertEqual(found['check'], {'kind': 'declared', 'text': 'lint (`demo:first-rule`).'})
        self.assertEqual(found['detect']['kind'], 'search')
        self.assertEqual(
            found['applies'], {'shapes': ['cli', 'service'], 'scopes': ['production'], 'capabilities': []}
        )
        self.assertEqual(found['since'], '0.2.0')

    def test_a_heading_inside_a_fenced_block_is_not_an_entry(self):
        records, errors = rule_index.parse_file('demo/README.md', ENTRY)
        self.assertEqual([r['id'] for r in records], ['demo:first-rule'])
        self.assertEqual(errors, [])

    def test_an_entry_ends_at_the_next_heading(self):
        # The only other "Why:" is in the prose after the next heading.
        shorter = ENTRY.replace('Why: a reason.\n', '')
        _, errors = rule_index.parse_file('demo/README.md', shorter)
        self.assertEqual(len(errors), 1)
        self.assertIn('missing Why', errors[0])

    def test_review_check_is_classified_as_review(self):
        text = ENTRY.replace('*Check:* lint\n(`demo:first-rule`).', '*Check:* review.')
        self.assertEqual(record(text)['check']['kind'], 'review')

    def test_the_anchor_matches_the_heading_slug(self):
        self.assertEqual(record()['anchor'], 'demofirst-rule--the-first-rule-in-one-line')

    def test_the_digest_changes_when_the_rule_text_changes(self):
        changed = ENTRY.replace('What must hold.', 'What must hold now.')
        self.assertNotEqual(record()['digest'], record(changed)['digest'])


class RejectTest(unittest.TestCase):
    def assert_rejected(self, text: str, fragment: str):
        records, errors = rule_index.parse_file('demo/README.md', text)
        self.assertEqual(records, [])
        self.assertEqual(len(errors), 1)
        self.assertIn(fragment, errors[0])

    def test_missing_bad_snippet(self):
        self.assert_rejected(ENTRY.replace('Bad (a note about the snippet):', 'Worse:'), 'missing Bad')

    def test_missing_status(self):
        self.assert_rejected(ENTRY.replace('*Status:* decided\n', ''), 'missing *Status:*')

    def test_unknown_status(self):
        self.assert_rejected(ENTRY.replace('*Status:* decided', '*Status:* maybe'), "'maybe'")

    def test_unknown_detect_kind(self):
        self.assert_rejected(ENTRY.replace('*Detect:* search:', '*Detect:* look:'), "'look'")

    def test_unknown_shape(self):
        self.assert_rejected(ENTRY.replace('cli, service;', 'cli, daemon;'), "'daemon'")

    def test_unknown_scope(self):
        self.assert_rejected(ENTRY.replace('scope: production', 'scope: someday'), "'someday'")

    def test_since_is_a_version(self):
        self.assert_rejected(ENTRY.replace('*Since:* 0.2.0', '*Since:* soon'), '*Since:*')

    def test_malformed_heading_and_fields(self):
        for old, new in [
            (' — ', ' - '),
            ('demo:first-rule', 'demo:first--rule'),
            ('*Applies:*', '*Applies*'),
            ('```python', '````python'),
            ('*Applies:*', '*Apply:*'),
            ('What must hold.', ''),
            ('*Check:* lint\n(`demo:first-rule`).', '*Check:*'),
            ('a reason.', ''),
            ('not_ok()', ''),
            ('cli, service; scope: production', ''),
            ('scope: production', 'scope: production; scope: vertical-slice'),
            ('*Status:*', '*Subject:* consumer\n*Status:*'),
        ]:
            with self.subTest(old=old):
                records, errors = rule_index.parse_file('demo.md', ENTRY.replace(old, new))
                self.assertTrue(errors)
                self.assertFalse(records)


class CatalogTest(unittest.TestCase):
    """The catalog in this repository parses, and its committed index is current."""

    def test_every_entry_is_well_formed_and_ids_are_unique(self):
        index, errors = rule_index.build(rule_index.ROOT)
        self.assertEqual(errors, [])
        self.assertGreater(len(index['rules']), 400)

    def test_the_committed_index_is_current(self):
        index, _ = rule_index.build(rule_index.ROOT)
        self.assertEqual(rule_index.INDEX.read_text(encoding='utf-8'), rule_index.render(index))


if __name__ == '__main__':
    unittest.main()
