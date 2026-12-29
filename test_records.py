import unittest
from unittest.mock import patch
from scripts import records


class RecordPolicy(unittest.TestCase):
    def setUp(self):
        self.start = records.working()
        self.event = b'| 2026-12-29 | S-EXAMPLE | Tester | CR-001 | verify | Example only. |\n'
        self.end = dict(self.start, sessions=self.start['sessions'] + self.event)

    def test_accepts_appended_events_and_latest_status(self):
        self.end['requests'] += b'| 2026-12-29 | CR-001 | planned | local | Follow-up | Test |\n'
        records.check_change(self.start,self.end)
        self.assertEqual(records.validate(self.end)['CR-001'][2],'planned')

    def test_rejects_rewrite_or_deletion_even_with_new_event(self):
        for name in records.FILES:
            with self.subTest(name=name):
                rewritten = self.end.copy()
                rewritten[name] = rewritten[name].replace(b'# ', b'# Changed ',1)
                with self.assertRaisesRegex(ValueError,'append-only'):
                    records.check_change(self.start,rewritten)
                del rewritten[name]
                with self.assertRaisesRegex(ValueError,'append-only'):
                    records.check_change(self.start,rewritten)

    def test_change_requires_session_entry(self):
        records.check_change(self.start,self.start,require_entry=False)
        with self.assertRaisesRegex(ValueError,'session event'):
            records.check_change(self.start,self.start)

    def test_unknown_request_is_not_a_valid_entry(self):
        self.end['sessions'] += self.event.replace(b'CR-001',b'UNKNOWN')
        with self.assertRaisesRegex(ValueError,'unknown request'):
            records.check_change(self.start,self.end)

    def test_windows_worktree_uses_git_line_endings(self):
        with patch('pathlib.Path.read_bytes',return_value=b'first\r\nsecond\n'):
            self.assertEqual(records.working()['sessions'],b'first\nsecond\n')

    def test_malformed_row_rejected(self):
        self.end['requests'] += b'| incomplete |\n'
        with self.assertRaisesRegex(ValueError,'six nonempty'):
            records.check_change(self.start,self.end)
