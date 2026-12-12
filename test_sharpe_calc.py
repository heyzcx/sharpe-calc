#!/usr/bin/env python3
"""Tests for sharpe_calc. Run: python3 -m unittest test_sharpe_calc"""
import io
import math
import os
import tempfile
import unittest

import sharpe_calc as sc


class ParseTest(unittest.TestCase):
    def test_decimal_and_percent(self):
        self.assertAlmostEqual(sc.parse_value("0.012"), 0.012)
        self.assertAlmostEqual(sc.parse_value("1.2%"), 0.012)
        self.assertAlmostEqual(sc.parse_value(" -3% "), -0.03)
        self.assertIsNone(sc.parse_value("  "))


class ComputeTest(unittest.TestCase):
    def test_known_series(self):
        # mean 1%, sample stdev sqrt(0.0002) -> daily sharpe 0.7071
        s = sc.compute([0.02, 0.0, 0.02, 0.0], periods_per_year=252, risk_free=0.0)
        self.assertEqual(s["periods"], 4)
        self.assertAlmostEqual(s["mean_period"], 0.01)
        expected = 0.01 / math.sqrt(4 * 0.01**2 / 3) * math.sqrt(252)
        self.assertAlmostEqual(s["sharpe_annual"], expected)
        self.assertAlmostEqual(s["win_rate"], 0.5)
        self.assertAlmostEqual(s["total_return"], 1.02 * 1.02 - 1)

    def test_all_positive_sortino_inf(self):
        s = sc.compute([0.01, 0.02, 0.03], periods_per_year=12, risk_free=0.0)
        self.assertEqual(s["sortino_annual"], float("inf"))
        self.assertGreater(s["sharpe_annual"], 0)

    def test_risk_free_lowers_sharpe(self):
        r = [0.01, -0.005, 0.02, 0.0, 0.015]
        base = sc.compute(r, 252, 0.0)["sharpe_annual"]
        with_rf = sc.compute(r, 252, 0.05)["sharpe_annual"]
        self.assertLess(with_rf, base)


class ReadTest(unittest.TestCase):
    def test_csv_with_header_and_column(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("date,ret\n2026-01-01,1.0%\n2026-01-02,-0.5%\n")
            path = f.name
        try:
            self.assertEqual(sc.read_returns(path, "ret"), [0.01, -0.005])
            self.assertEqual(sc.read_returns(path, None), [0.01, -0.005])
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
