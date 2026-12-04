"""Reproduce the COF-999 retrospective benchmark with Python's standard library."""
import argparse
import csv
import hashlib
import io
import json
import math
import statistics
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from zipfile import ZipFile

from cycle_audit import RH, UPTAKE, estimate, fit_humidity, make_plan


ROOT = Path(__file__).resolve().parent
SOURCE = ("https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-024-08080-x/"
          "MediaObjects/41586_2024_8080_MOESM5_ESM.xlsx")
DIGEST = "c066dacabe0c99c3a93c60df0d3781f7db81710b68cd431ad76bdb95dffb9df5"
SHEET = "Fig 4a and 4b"
NS = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
HEADERS = {"A": "Cycle", "B": "Time (Day)", "C": "Rel. Humidity (%)",
           "H": "Time (Day)", "I": "CO2 Uptake (mmol/g)"}


def source_bytes(local, cache):
    path = local if local is not None else cache
    if path.is_file():
        data = path.read_bytes()
    elif local is not None:
        raise ValueError(f"workbook does not exist: {local}")
    else:
        request = Request(SOURCE, headers={"User-Agent": "CarbonSwarm DAC cycle audit/1.0"})
        with urlopen(request, timeout=45) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != DIGEST:
        raise ValueError(f"source workbook SHA-256 mismatch: got {digest}, expected {DIGEST}")
    if local is None and not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(data)
    return data


def extract(data):
    """Read the first sheet of this byte-pinned workbook and confirm sheet, labels and keys."""
    with ZipFile(io.BytesIO(data)) as book:
        info = ElementTree.fromstring(book.read("xl/workbook.xml"))
        first = info.find("x:sheets/x:sheet", NS)
        if first is None or first.get("name") != SHEET or first.get("sheetId") != "1":
            raise ValueError("source sheet differs from the published layout")
        strings = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        keys = ["".join(t.text or "" for t in si.findall(".//x:t", NS)) for si in strings]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for row in sheet.findall("x:sheetData/x:row", NS):
        data_row = {}
        for cell in row.findall("x:c", NS):
            column = cell.attrib["r"].rstrip("0123456789")
            value = cell.findtext("x:v", namespaces=NS)
            if column in HEADERS and value is not None:
                data_row[column] = keys[int(value)] if cell.get("t") == "s" else value
        if row.get("r") == "1":
            if data_row != HEADERS:
                raise ValueError("unexpected column headers")
            continue
        if set(data_row) != set(HEADERS):
            raise ValueError(f"incomplete source row {row.get('r')}")
        cycle = int(data_row["A"])
        if cycle != len(rows) + 1:
            raise ValueError("source cycles must be consecutive and unique")
        rows[cycle] = {RH: float(data_row["C"]), UPTAKE: float(data_row["I"]),
                       "rh_day": float(data_row["B"]), "uptake_day": float(data_row["H"])}
    if len(rows) != 100 or any(not math.isfinite(x) for r in rows.values() for x in r.values()):
        raise ValueError("expected 100 complete finite source observations")
    return rows


def monotone_audit(series):
    """Half of the largest later rise is the smallest uniform isotonic tolerance."""
    ordered = sorted(series)
    min_id = ordered[0]
    witness = None
    rise = 0.0
    for i in ordered[1:]:
        difference = series[i] - series[min_id]
        if difference > rise:
            rise, witness = difference, [min_id, i]
        if series[i] < series[min_id]:
            min_id = i
    adjacent = sum(series[b] > series[a] for a, b in zip(ordered, ordered[1:]))
    return {"adjacent_rises": adjacent, "adjacent_pairs": len(ordered) - 1,
            "max_later_rise_mmol_g": rise, "witness_cycle_ids": witness,
            "minimum_uniform_tolerance_mmol_g": rise / 2}


def random_design(groups, n):
    """Exact design-space variance and error extrema on a fully known finite population."""
    var_terms, low_terms, high_terms = [], [], []
    for group in groups:
        size = len(group)
        if not 1 <= n <= size:
            raise ValueError("sample size must be in the range 1..stratum size")
        ordered = sorted(group)
        total = math.fsum(group)
        if n < size:
            var_terms.append(size * (size - n) * statistics.variance(group) / n)
        low_terms.append(size * statistics.mean(ordered[:n]) - total)
        high_terms.append(size * statistics.mean(ordered[-n:]) - total)
    return math.sqrt(math.fsum(var_terms)), math.fsum(low_terms), math.fsum(high_terms)


def phase_errors(values, budget):
    if not 1 <= budget <= len(values) or len(values) % budget:
        raise ValueError("a complete set of equal-size phases requires budget to divide population")
    step = len(values) // budget
    total = math.fsum(values)
    return [step * math.fsum(values[start::step]) - total for start in range(step)]


def slope_diagnostics(y, x, budget, slope):
    """Post-hoc variance decomposition. Evaluation slopes are never used to make predictions."""
    def design_cov(a, b, block_size, per_block):
        factor = block_size * (block_size - per_block) / per_block
        return math.fsum(factor * statistics.covariance(a[i:i + block_size], b[i:i + block_size])
                         for i in range(0, len(a), block_size))

    x_phases = phase_errors(x, budget)
    y_phases = phase_errors(y, budget)
    moments = {
        "simple_random": (design_cov(x, x, len(x), budget), design_cov(x, y, len(x), budget)),
        "blocked_random": (design_cov(x, x, 10, budget // 5), design_cov(x, y, 10, budget // 5)),
        "systematic_random_start": (statistics.mean(v * v for v in x_phases),
                                    statistics.mean(a * b for a, b in zip(x_phases, y_phases))),
    }
    rows = []
    for design, (variance_x, covariance_xy) in moments.items():
        crossover = 2 * covariance_xy / variance_x if variance_x else None
        change = slope ** 2 * variance_x - 2 * slope * covariance_xy
        rows.append({"assays": budget, "design": design, "frozen_rh_slope": report_number(slope),
                     "other_equal_rmse_slope": None if crossover is None else report_number(crossover),
                     "rh_expansion_error_variance": report_number(variance_x),
                     "rh_uptake_expansion_error_covariance": report_number(covariance_xy),
                     "assisted_minus_raw_error_variance": report_number(change)})
    return rows


def write_csv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def report_number(x):
    return round(x, 9) + 0.0


def benchmark(data, results, work):
    results.mkdir(parents=True, exist_ok=True)
    example = work / "example"
    example.mkdir(parents=True, exist_ok=True)
    train = {i: v for i, v in data.items() if i <= 50}
    test = {i: v for i, v in data.items() if i > 50}
    census = {i: {RH: v[RH]} for i, v in test.items()}
    uptake = {i: v[UPTAKE] for i, v in test.items()}
    intercept, slope = fit_humidity(train)
    preds = {i: intercept + slope * v[RH] for i, v in census.items()}
    target = math.fsum(uptake.values())
    predicted = math.fsum(preds.values())
    train_humidity = [v[RH] for v in train.values()]
    test_humidity = [v[RH] for v in census.values()]
    rh_min, rh_max = min(train_humidity), max(train_humidity)
    full_series = {i: v[UPTAKE] for i, v in data.items()}
    summary = {
        "source_doi": "10.1038/s41586-024-08080-x", "workbook_url": SOURCE,
        "workbook_sha256": DIGEST, "worksheet": SHEET,
        "unit": "mmol CO2 per g sorbent unless marked otherwise",
        "calibration_cycles": [1, 50], "evaluation_cycles": [51, 100],
        "calibration_rh_range_percent": [rh_min, rh_max],
        "evaluation_rh_range_percent": [min(test_humidity), max(test_humidity)],
        "evaluation_cycles_outside_calibration_rh_range": sum(not rh_min <= x <= rh_max for x in test_humidity),
        "rh_reading_to_uptake_reading_minutes_range": [
            report_number(f((v["uptake_day"] - v["rh_day"]) * 1440 for v in data.values())) for f in (min, max)],
        "intercept": report_number(intercept), "slope_per_rh_percentage_point": report_number(slope),
        "all_cycles_reference_total": report_number(math.fsum(full_series.values())),
        "evaluation_reference_total": report_number(target), "rh_only_prediction": report_number(predicted),
        "rh_only_signed_error": report_number(predicted - target),
        "rh_only_signed_error_percent": report_number(100 * (predicted - target) / target),
        "monotonicity": {
            "all": monotone_audit(full_series),
            "calibration": monotone_audit({i: v[UPTAKE] for i, v in train.items()}),
            "evaluation": monotone_audit(uptake),
        },
    }
    for diagnostic in summary["monotonicity"].values():
        for key in ("max_later_rise_mmol_g", "minimum_uniform_tolerance_mmol_g"):
            diagnostic[key] = report_number(diagnostic[key])
    write_json(results / "summary.json", summary)
    methods, phases, diagnostics = [], [], []
    for budget in (5, 10):
        diagnostics.extend(slope_diagnostics(list(uptake.values()), test_humidity, budget, slope))
        for method in ("uptake_only", "rh_assisted"):
            values = [q - (preds[i] if method == "rh_assisted" else 0) for i, q in uptake.items()]
            phases_here = phase_errors(values, budget)
            for offset, error in enumerate(phases_here):
                phases.append({"assays": budget, "method": method, "first_cycle": 51 + offset,
                               "interval_cycles": len(values) // budget,
                               "total_estimate_mmol_g": report_number(target + error),
                               "signed_error_mmol_g": report_number(error)})
            groups = [values[i:i + 10] for i in range(0, len(values), 10)]
            designs = {
                "simple_random": random_design([values], budget),
                "blocked_random": random_design(groups, budget // len(groups)),
                "systematic_random_start": (math.sqrt(statistics.mean(e * e for e in phases_here)),
                                            min(phases_here), max(phases_here)),
            }
            for design, (rmse, low, high) in designs.items():
                methods.append({"assays": budget, "design": design, "method": method,
                                "rmse_mmol_g": report_number(rmse),
                                "rmse_percent_of_total": report_number(100 * rmse / target),
                                "min_signed_error_mmol_g": report_number(low),
                                "max_signed_error_mmol_g": report_number(high)})
    write_csv(results / "design_metrics.csv", list(methods[0]), methods)
    write_csv(results / "systematic_phases.csv", list(phases[0]), phases)
    write_csv(results / "slope_diagnostics.csv", list(diagnostics[0]), diagnostics)

    # Example inputs mirror the files a lab would possess. Only selected outcomes enter estimate().
    plan = make_plan(51, 50, 5, 2, "cof999-example-v1")
    picked = sorted(i for h in plan["blocks"] for i in h["selected"])
    observed = {i: {UPTAKE: uptake[i]} for i in picked}
    write_json(example / "plan.json", plan)
    write_csv(example / "calibration.csv", ["cycle", RH, UPTAKE],
              ({"cycle": i, RH: row[RH], UPTAKE: row[UPTAKE]} for i, row in train.items()))
    write_csv(example / "census.csv", ["cycle", RH], ({"cycle": i, **row} for i, row in census.items()))
    write_csv(example / "observed.csv", ["cycle", UPTAKE], ({"cycle": i, **observed[i]} for i in picked))
    write_json(example / "estimate.json", estimate(plan, train, census, observed))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, help="offline copy of the exact publisher workbook")
    parser.add_argument("--work", type=Path, default=ROOT / "work", help="source cache and operational example")
    parser.add_argument("--results", type=Path, default=ROOT / "results", help="destination for benchmark tables")
    args = parser.parse_args()
    try:
        data = source_bytes(args.workbook, args.work / "source-data-fig4.xlsx")
        result = benchmark(extract(data), args.results, args.work)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"reproduce: {exc}\n")
    print(f"Evaluation cycles 51–100: {result['evaluation_reference_total']:.5f} mmol CO2/g. "
          f"Tables: {args.results}")


if __name__ == "__main__":
    main()
