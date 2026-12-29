"""Synthetic CSV-analysis regressions; no experiment data needed."""
import unittest

from scripts.analyze_results import summarize


class SummaryTests(unittest.TestCase):
    def test_missing_fairness_is_unknown(self):
        rows = [{"policy": "cfs", "p95_latency": 20},
                {"policy": "brs", "p95_latency": 15}]
        result = summarize(rows)["_brs_vs_cfs"]
        self.assertEqual(result["p95_reduction_pct"], 25.0)
        self.assertIsNone(result["fairness_floor_ok"])

    def test_measured_fairness_flag(self):
        for fairness, expected in [(0.95, False), (0.96, True), (0.97, True)]:
            with self.subTest(fairness=fairness):
                rows = [{"policy": "cfs", "p95_latency": 20},
                        {"policy": "brs", "p95_latency": 15, "fairness_jain": fairness}]
                self.assertIs(summarize(rows)["_brs_vs_cfs"]["fairness_floor_ok"], expected)


if __name__ == "__main__":
    unittest.main()
