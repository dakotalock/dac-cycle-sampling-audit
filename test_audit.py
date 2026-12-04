"""Offline verification using enumerated designs and independent identities."""
import copy
import itertools
import statistics
import tempfile
import unittest
from pathlib import Path

from cycle_audit import RH, UPTAKE, estimate, fit_humidity, make_plan, read_measurements, validate_plan
from reproduce import monotone_audit, phase_errors, random_design, slope_diagnostics, source_bytes


def measurement_tables():
    # The calibration slope is deliberately poor for this evaluation population.
    calibration = {21: {RH: 10, UPTAKE: 3}, 22: {RH: 20, UPTAKE: 5}}
    census = {i: {RH: x} for i, x in enumerate([21, 13, 20, 8, 31, 16, 17], start=1)}
    measured = {i: {UPTAKE: y} for i, y in enumerate([3, 1, 2, 7, 6, 4, 2], start=1)}
    return calibration, census, measured


class SamplingTest(unittest.TestCase):
    def test_all_draws_include_correct_mean_extremes_variance_and_estimated_variance(self):
        train, census, ys = measurement_tables()
        groups = [range(1, 4), range(4, 8)]
        outcomes = {"raw": [], "rh_assisted": []}
        squared_se = {m: [] for m in outcomes}
        for picks in itertools.product(*(itertools.combinations(group, 2) for group in groups)):
            blocks = [{"first": g.start, "last": g.stop - 1, "selected": list(s)}
                      for g, s in zip(groups, picks)]
            plan = {"version": 1, "blocks": blocks}
            obs = {i: ys[i] for sample in picks for i in sample}
            result = estimate(plan, train, census, obs)
            for method in outcomes:
                outcomes[method].append(result[method]["total"])
                squared_se[method].append(result[method]["estimated_design_se"] ** 2)
        true_total = sum(row[UPTAKE] for row in ys.values())
        for method, totals in outcomes.items():
            errors = [total - true_total for total in totals]
            self.assertAlmostEqual(statistics.mean(errors), 0)
            self.assertAlmostEqual(statistics.mean(squared_se[method]), statistics.pvariance(totals))
            signals = [[ys[i][UPTAKE] - (1 + 0.2 * census[i][RH] if method == "rh_assisted" else 0)
                        for i in group] for group in groups]
            rmse, low, high = random_design(signals, 2)
            self.assertAlmostEqual(rmse ** 2, statistics.pvariance(totals))
            self.assertAlmostEqual(low, min(errors))
            self.assertAlmostEqual(high, max(errors))

    def test_expansion_when_model_is_exact(self):
        train, census, _ = measurement_tables()
        all_y = {i: {UPTAKE: 1 + 0.2 * row[RH]} for i, row in census.items()}
        plan = make_plan(1, 7, 2, 2, "sample")
        obs = {i: all_y[i] for b in plan["blocks"] for i in b["selected"]}
        got = estimate(plan, train, census, obs)["rh_assisted"]
        self.assertAlmostEqual(got["total"], sum(r[UPTAKE] for r in all_y.values()))
        self.assertAlmostEqual(got["estimated_design_se"], 0)

    def test_one_per_noncensus_block_has_no_internal_se(self):
        train, census, y = measurement_tables()
        plan = make_plan(1, 7, 2, 1, "sample")
        obs = {i: y[i] for b in plan["blocks"] for i in b["selected"]}
        result = estimate(plan, train, census, obs)
        self.assertIsNone(result["raw"]["estimated_design_se"])
        self.assertIsNone(result["rh_assisted"]["estimated_design_se"])

    def test_full_census_including_singleton_blocks(self):
        train, census, y = measurement_tables()
        plan = make_plan(1, 7, 7, 1, "sample")
        result = estimate(plan, train, census, y)
        for method in ("raw", "rh_assisted"):
            self.assertAlmostEqual(result[method]["total"], 25)
            self.assertEqual(result[method]["estimated_design_se"], 0)

    def test_incomplete_extra_or_leaked_outcomes(self):
        train, census, y = measurement_tables()
        plan = make_plan(1, 7, 2, 1, "abcd")
        obs = {i: y[i] for b in plan["blocks"] for i in b["selected"]}
        for invalid in ({}, y):
            with self.assertRaisesRegex(ValueError, "saved random draw"):
                estimate(plan, train, census, invalid)
        with self.assertRaisesRegex(ValueError, "census"):
            estimate(plan, train, {2: census[2]}, obs)
        with self.assertRaisesRegex(ValueError, "distinct cycle IDs"):
            estimate(plan, {**train, 1: train[21]}, census, obs)

    def test_plans_and_validation(self):
        p = make_plan(51, 7, 2, 2, "recorded")
        self.assertEqual(p, make_plan(51, 7, 2, 2, "recorded"))
        self.assertEqual([(h["first"], h["last"]) for h in p["blocks"]], [(51, 54), (55, 57)])
        for key, value in [("selected", [52, 52]), ("selected", []), ("selected", [54, 55]), ("last", 52)]:
            broken = copy.deepcopy(p)
            broken["blocks"][0][key] = value
            with self.assertRaises(ValueError):
                validate_plan(broken)
        with self.assertRaises(ValueError):
            make_plan(1, 3, 2, 2, "x")
        with self.assertRaises(ValueError):
            make_plan(1, 3, 0, 2, "x")

    def test_constant_humidity(self):
        self.assertEqual(fit_humidity({1: {RH: 10, UPTAKE: 1}, 2: {RH: 10, UPTAKE: 5}}), (3, 0))
        with self.assertRaises(ValueError):
            fit_humidity({})

    def test_all_systematic_phases_weight_all_cycles_equally(self):
        y = [3, 9, 8, 2, -1, 0]
        self.assertEqual(phase_errors(y, 2), [-6, 3, 3])
        with self.assertRaises(ValueError):
            phase_errors(y, 4)

    def test_monotonicity_tolerance_is_attained(self):
        for values in itertools.product(range(3), repeat=4):
            series = dict(enumerate(values, start=1))
            diag = monotone_audit(series)
            exact_rise = max([0] + [values[j] - values[i] for i in range(4) for j in range(i + 1, 4)])
            eps = diag["minimum_uniform_tolerance_mmol_g"]
            self.assertEqual(eps, exact_rise / 2)
            falling = [max(values[i:]) - eps for i in range(4)]
            self.assertTrue(all(a >= b for a, b in zip(falling, falling[1:])))
            self.assertTrue(all(abs(a - b) <= eps for a, b in zip(values, falling)))

    def test_slope_diagnostics_against_design_errors(self):
        x = [10 + (3 * i % 13) for i in range(50)]
        y = [(i * 7 % 9) / 3 + 0.2 * x[i] for i in range(50)]
        slope = 0.45
        residual = [v - slope * w for v, w in zip(y, x)]
        for n in (5, 10):
            for row in slope_diagnostics(y, x, n, slope):
                def mse(values):
                    if row["design"] == "systematic_random_start":
                        return statistics.mean(e * e for e in phase_errors(values, n))
                    if row["design"] == "simple_random":
                        return random_design([values], n)[0] ** 2
                    return random_design([values[i:i + 10] for i in range(0, 50, 10)], n // 5)[0] ** 2
                self.assertAlmostEqual(row["assisted_minus_raw_error_variance"], mse(residual) - mse(y), places=7)
                cross = row["other_equal_rmse_slope"]
                self.assertAlmostEqual(mse([v - cross * w for v, w in zip(y, x)]), mse(y), places=5)

    def test_bad_workbook_stops_before_extraction(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "wrong.xlsx"
            p.write_bytes(b"different source")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                source_bytes(p, Path(d) / "unused")
            self.assertFalse((Path(d) / "unused").exists())

    def test_csv_rejects_duplicates_missing_and_nonfinite_values(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "census.csv"
            for body in ["cycle,rh_percent\n1,50\n1,50", "cycle,rh_percent\n1,nan",
                         "cycle,rh_percent\n1,150", "cycle,rh_percent\n1,",
                         "cycle,foo\n1,3", "cycle,rh_percent,rh_percent\n1,43,54"]:
                p.write_text(body, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_measurements(p, (RH,))


if __name__ == "__main__":
    unittest.main()
