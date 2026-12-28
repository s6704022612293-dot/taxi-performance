import tempfile
import unittest
from pathlib import Path

from taxi import make_trips, run


class TaxiTest(unittest.TestCase):
    def test_same_seed_same_data(self):
        self.assertEqual(list(make_trips(10)), list(make_trips(10)))

    def test_report_is_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp, "REPORT.md")
            run(5000, ":memory:", out)
            self.assertIn("idx_pickup", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
