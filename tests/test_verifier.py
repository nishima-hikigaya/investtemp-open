import unittest

from verify_thermometer import (
    compute_composite_temperature,
    compute_forward_12m_odds,
    evaluate_three_personas,
    rolling_20y_percentile,
)


class TestInvestTempVerifier(unittest.TestCase):
    def test_zero_lookahead_causality(self):
        """Adding extreme future data must NEVER change earlier historical percentiles."""
        base_dates = ["2015-01-01", "2016-01-01", "2017-01-01", "2018-01-01", "2019-01-01"]
        base_vals = [10.0, 20.0, 30.0, 25.0, 15.0]
        extended_dates = base_dates + ["2020-01-01", "2021-01-01"]
        extended_vals = base_vals + [999.0, 1.0]

        p_base = rolling_20y_percentile(base_dates, base_vals, direction="same")
        p_ext = rolling_20y_percentile(extended_dates, extended_vals, direction="same")
        self.assertEqual(p_base, p_ext[: len(base_vals)])

    def test_inverse_direction_mapping(self):
        """Higher ERP (cheaper equities) must map to lower heat percentile."""
        dates = ["2020-01-01", "2021-01-01", "2022-01-01", "2023-01-01"]
        vals = [1.0, 2.0, 3.0, 4.0]
        heats = rolling_20y_percentile(dates, vals, direction="inverse")
        self.assertEqual(heats[-1], 0.0)

    def test_70_30_0_composite_weight_and_watch_exclusion(self):
        """Watch-tier (0% weight) indicators must never alter composite temperature."""
        temp_a, sigma_a = compute_composite_temperature([(70, 80.0), (30, 40.0)])
        temp_b, sigma_b = compute_composite_temperature([(70, 80.0), (30, 40.0), (0, 0.0), (0, 100.0)])
        self.assertEqual(temp_a, 68.0)
        self.assertEqual(temp_a, temp_b)
        self.assertEqual(sigma_a, sigma_b)

    def test_conservative_one_veto_rule(self):
        """Even at 30°C composite, one strong indicator >65% must block conservative buy."""
        clean = evaluate_three_personas(30.0, strong_heats=[25.0, 35.0], weak_heats=[40.0])
        vetoed = evaluate_three_personas(30.0, strong_heats=[25.0, 72.0], weak_heats=[40.0])
        self.assertEqual(clean["conservative"], "ACCUMULATE")
        self.assertEqual(vetoed["conservative"], "WAIT_HOLD")
        self.assertEqual(vetoed["balanced"], "ACCUMULATE")

    def test_forward_12m_odds_bucketing(self):
        dates = [f"{2020 + (m // 12):04d}-{(m % 12) + 1:02d}-28" for m in range(24)]
        temps = [30.0] * 12 + [70.0] * 12
        prices = [100.0 + i * 2.0 for i in range(24)]
        odds = compute_forward_12m_odds(dates, temps, prices)
        self.assertEqual(odds["cold (<40°C)"]["samples"], 12)
        self.assertEqual(odds["cold (<40°C)"]["win_rate_pct"], 100.0)


if __name__ == "__main__":
    unittest.main()
