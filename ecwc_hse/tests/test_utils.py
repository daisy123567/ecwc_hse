import unittest
from datetime import date

from ecwc_hse.ecwc_hse import utils as u


class TestRules(unittest.TestCase):
    def test_contribution_always_adds_up(self):
        for amt in (100.05, 333.33, 1234.57, 0.01, 150000):
            e, c = u.split_contribution(amt, 10)
            self.assertAlmostEqual(e + c, amt, places=2)
        self.assertEqual(u.split_contribution(1000, 10), (100.0, 900.0))

    def test_insurer_request_amount(self):
        self.assertEqual(u.insurer_request_amount("Permanent", 1), 10000)
        self.assertEqual(u.insurer_request_amount("Management", 1), 3000)
        self.assertEqual(u.insurer_request_amount("Permanent", 0), 0)
        self.assertEqual(u.insurer_request_amount("Daily Labourer", 1), 0)

    def test_accident_compensation(self):
        self.assertEqual(u.accident_compensation("Permanent", 10000, 0, 50)[0], 10000 * 12 * 5 * 0.5)
        self.assertEqual(u.accident_compensation("Management", 10000, 0, 100)[0], 10000 * 12 * 3)
        self.assertEqual(u.accident_compensation("Daily Labourer", 0, 300, 100)[0], 300 * 26 * 12 * 5)
        self.assertEqual(u.accident_compensation("Unknown", 1, 1, 100), (0, ""))
        self.assertEqual(u.accident_payer("Contract", 1), "ECWC")
        self.assertEqual(u.accident_payer("Contract", 0), "EIC")

    def test_death_five_rules(self):
        self.assertEqual(u.death_compensation("Natural", "Permanent", 9000, 0)[0], 50000)
        self.assertEqual(u.death_compensation("Natural", "Management", 20000, 0)[0], 20000 * 36)
        self.assertEqual(u.death_compensation("Work-Related Accident", "Permanent", 9000, 0)[0], 9000 * 60)
        self.assertEqual(u.death_compensation("Work-Related Accident", "Management", 20000, 0)[0], 20000 * 72)
        self.assertEqual(u.death_compensation("Work-Related Accident", "Daily Labourer", 0, 250)[0], 250 * 26 * 12 * 5)
        self.assertIsNone(u.death_compensation("Natural", "Daily Labourer", 0, 250)[0])
        self.assertIsNone(u.death_compensation("Natural", "Contract", 5000, 0)[0])
        self.assertEqual(u.death_insurer_channel("Work-Related Accident", "Contract"), "ECWC")
        self.assertEqual(u.death_insurer_channel("Natural", "Contract"), "EIC")

    def test_insurance_status(self):
        t = date(2026, 12, 13)
        self.assertEqual(u.insurance_status("2026-12-12", t), "Expired")
        self.assertEqual(u.insurance_status("2026-12-13", t), "Expiring Soon")
        self.assertEqual(u.insurance_status("2027-01-12", t), "Expiring Soon")
        self.assertEqual(u.insurance_status("2027-01-13", t), "Active")

    def test_expiry_and_misc(self):
        t = date(2026, 12, 13)
        self.assertEqual(u.expired_labels([("Insurance", "2026-12-01"), ("Cert", "2027-01-01"), ("X", None)], t), ["Insurance"])
        self.assertEqual(u.week_end("2026-12-14"), date(2026, 12, 20))
        self.assertEqual(u.okr_progress(150, 100), 100)
        self.assertEqual(u.okr_progress(1, 3), 33.3)
        self.assertEqual(u.okr_progress(1, 0), 0)
        self.assertEqual(u.emission_within_limit(60, 70), 1)
        self.assertEqual(u.emission_within_limit(80, 70), 0)
        self.assertEqual(u.emission_within_limit(80, 0), 0)


if __name__ == "__main__":
    unittest.main()
