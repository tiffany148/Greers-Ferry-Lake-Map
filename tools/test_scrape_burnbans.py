import datetime as dt
import unittest
from scrape_burnbans import parse

NOW = dt.datetime(2026, 12, 31, 19, tzinfo=dt.timezone.utc)
HEAD = "<h2>Burn Bans as of 12/31/2026 7:53 AM</h2>"
FOOT = "<a>Privacy Policy</a>"

class ParserTests(unittest.TestCase):
    def test_valid_bans(self):
        result = parse(HEAD + "<h3>Burn Ban Counties (2)</h3>Cleburne, Saint Francis" + FOOT, NOW)
        self.assertEqual(result["counties_under_ban"], ["Cleburne", "St. Francis"])
        self.assertEqual(result["reported_count"], 2)
    def test_explicit_zero(self):
        self.assertEqual(parse(HEAD + "<h3>Burn Ban Counties (0)</h3>" + FOOT, NOW)["reported_count"], 0)
    def test_missing_section_rejected(self):
        with self.assertRaises(ValueError):
            parse(HEAD + FOOT, NOW)
    def test_bad_counts_and_names_rejected(self):
        for body in ("(2) Cleburne", "(1) Invalid", "(2) Cleburne, Cleburne", "(0) Cleburne"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                parse(HEAD + "Burn Ban Counties " + body + FOOT, NOW)
    def test_future_report_rejected(self):
        with self.assertRaises(ValueError):
            parse(HEAD.replace("12/31/2026","1/2/2027") + "Burn Ban Counties (0)" + FOOT, NOW)

if __name__ == "__main__":
    unittest.main()
