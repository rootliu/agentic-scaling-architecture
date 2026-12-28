import json
import unittest
from pathlib import Path
from unittest.mock import patch

import audit


class AuditTest(unittest.TestCase):
    def test_full_replay(self):
        result = audit.audit()
        self.assertEqual(json.loads(Path(__file__).with_name("results.json").read_text()), result)
        masks = result["masks"]
        self.assertEqual((1024, 1, 1023, 1013, 5120, 4097), tuple(masks[k] for k in
                         ("cases", "accepted", "first_reasons", "multiple_fault_cases",
                          "injected_occurrences", "occurrences_not_named")))
        self.assertTrue(all(v["injected"] == 512 for v in masks["by_dimension"].values()))
        self.assertEqual([1 << i for i in reversed(range(10))],
                         [v["first"] for v in masks["by_dimension"].values()])

    def test_inventory_errors(self):
        rows = audit.load_rows()
        for sample in (rows[:-1], rows[:-1] + [rows[0]], rows + [dict(rows[0], mask="1024")]):
            with self.assertRaisesRegex(ValueError, "mask"):
                audit.census(sample)

    def test_stale_snapshot(self):
        with patch.dict(audit.PINS, {"evaluate.py": "different"}):
            with self.assertRaisesRegex(ValueError, "Snapshot"):
                audit.census(audit.load_rows())

    def test_incorrect_labels_or_verdict(self):
        rows = audit.load_rows()
        for edit in (dict(faults="domain"), dict(code="STALE"), dict(accepted="1")):
            with self.assertRaisesRegex(ValueError, "mask 1"):
                audit.census([rows[0], dict(rows[1], **edit)] + rows[2:])

    def test_read_and_ticket_are_distinct(self):
        hold = "withdraw_or_withhold"
        expected = [
            ("OK", "OK", True, "keep", "keep"),
            ("REVALIDATE", "OK", True, "reissue", "keep"),
            ("REVALIDATE", "UNAUTHORIZED", None, hold, hold),
            ("REVALIDATE", "SOURCE_CHANGED", None, hold, hold),
            ("STALE", "STALE", None, hold, hold),
        ]
        self.assertEqual(expected, [tuple(r[k] for k in
                         ("old_ticket", "fresh_request", "same_read_projection",
                          "ticket_action", "projection_action")) for r in audit.lifecycle()])
