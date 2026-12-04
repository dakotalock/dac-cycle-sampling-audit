"""Estimate cumulative CO2 uptake from prospectively selected cycle assays."""
import argparse
import csv
import json
import math
import random
import secrets
import statistics
from pathlib import Path


RH = "rh_percent"
UPTAKE = "uptake_mmol_g"


def read_measurements(path, columns):
    """Read a keyed cycle table. Extra columns are ignored."""
    records = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        expected = {"cycle", *columns}
        if not expected.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: required columns are {sorted(expected)}")
        if len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path}: duplicate column name")
        for row in reader:
            try:
                key = int(row["cycle"])
                values = {col: float(row[col]) for col in columns}
            except (TypeError, ValueError) as exc:
                raise ValueError(f"{path}, line {reader.line_num}: invalid cycle or measurement") from exc
            if key < 1 or key in records:
                raise ValueError(f"{path}: invalid or duplicate cycle {key}")
            if not all(math.isfinite(value) for value in values.values()):
                raise ValueError(f"{path}: non-finite value on cycle {key}")
            if RH in values and not 0 <= values[RH] <= 100:
                raise ValueError(f"{path}: RH outside [0, 100] on cycle {key}")
            records[key] = values
    if not records:
        raise ValueError(f"{path}: no observations")
    return records


def fit_humidity(calibration):
    """An intercept-only fit is well-defined when calibration RH is constant."""
    if len(calibration) < 2:
        raise ValueError("at least two calibration cycles are required")
    pairs = [(v[RH], v[UPTAKE]) for v in calibration.values()]
    xbar = statistics.mean(x for x, _ in pairs)
    ybar = statistics.mean(y for _, y in pairs)
    ssx = math.fsum((x - xbar) ** 2 for x, _ in pairs)
    cross = math.fsum((x - xbar) * (y - ybar) for x, y in pairs)
    slope = cross / ssx if ssx else 0.0
    return ybar - slope * xbar, slope


def make_plan(first, count, blocks, per_block, seed):
    """Randomize separately within consecutive, balanced blocks. Endpoints are inclusive."""
    if min(first, count, blocks, per_block) < 1 or per_block > count // blocks:
        raise ValueError("use positive sizes with at least per-block cycles in every block")
    rng = random.Random(seed)
    size, remainder = divmod(count, blocks)
    start = first
    strata = []
    for h in range(blocks):
        stop = start + size + (h < remainder)
        picked = sorted(rng.sample(range(start, stop), per_block))
        strata.append({"first": start, "last": stop - 1, "selected": picked})
        start = stop
    return {"version": 1, "seed": seed, "blocks": strata}


def validate_plan(plan):
    """Use saved cycle IDs so archived draws remain portable across Python versions."""
    if not isinstance(plan, dict) or plan.get("version") != 1 or not isinstance(plan.get("blocks"), list) or not plan["blocks"]:
        raise ValueError("expected a version 1 sampling plan with blocks")
    previous_end = None
    for block in plan["blocks"]:
        if not isinstance(block, dict):
            raise ValueError("invalid sampling block")
        first, last, selected = (block.get(k) for k in ("first", "last", "selected"))
        if type(first) is not int or type(last) is not int or not 1 <= first <= last:
            raise ValueError("invalid block boundaries")
        if previous_end is not None and first != previous_end + 1:
            raise ValueError("sampling blocks must be contiguous and disjoint")
        if not isinstance(selected, list) or not selected or any(
            type(i) is not int or not first <= i <= last for i in selected
        ) or len(set(selected)) != len(selected):
            raise ValueError("each block needs distinct selected cycle IDs within its boundaries")
        previous_end = last


def expansion(groups):
    """Return the expanded total and its estimated sampling SE from (N_h, observed) pairs."""
    contributions, variances = [], []
    available = True
    for size, observed in groups:
        n = len(observed)
        contributions.append(size * statistics.mean(observed))
        if n == size:
            continue
        if n < 2:
            available = False
        else:
            variances.append(size * (size - n) * statistics.variance(observed) / n)
    return math.fsum(contributions), math.sqrt(math.fsum(variances)) if available else None


def estimate(plan, calibration, census, observed):
    validate_plan(plan)
    blocks = plan["blocks"]
    ids = set(range(blocks[0]["first"], blocks[-1]["last"] + 1))
    selected = {i for block in blocks for i in block["selected"]}
    if ids != set(census):
        raise ValueError("RH census must contain exactly the planned population")
    if selected != set(observed):
        raise ValueError("observed cycle IDs must match the saved random draw exactly")
    if ids.intersection(calibration):
        raise ValueError("use distinct cycle IDs for calibration and evaluation")
    intercept, slope = fit_humidity(calibration)
    pred = {i: intercept + slope * v[RH] for i, v in census.items()}
    raw_groups, residual_groups = [], []
    for block in blocks:
        size = block["last"] - block["first"] + 1
        sample = block["selected"]
        raw_groups.append((size, [observed[i][UPTAKE] for i in sample]))
        residual_groups.append((size, [observed[i][UPTAKE] - pred[i] for i in sample]))
    raw, raw_se = expansion(raw_groups)
    correction, assisted_se = expansion(residual_groups)
    baseline = math.fsum(pred.values())
    return {
        "unit": "mmol CO2 per g sorbent, cumulative",
        "population_cycles": len(ids), "assayed_cycles": len(selected),
        "calibration_cycles": len(calibration),
        "humidity_model": {"intercept": intercept, "slope_per_rh_percentage_point": slope},
        "raw": {"total": raw, "estimated_design_se": raw_se},
        "rh_only": {"total": baseline},
        "rh_assisted": {"total": baseline + correction, "estimated_design_se": assisted_se},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    draw = sub.add_parser("plan", help="save an outcome-blind sampling plan as JSON on stdout")
    for name in ("first", "cycles", "blocks", "per-block"):
        draw.add_argument("--" + name, type=int, required=True)
    draw.add_argument("--seed", help="text seed; omit to choose and record a random seed")
    calc = sub.add_parser("estimate", help="estimate a total from calibration, RH and selected assays")
    for name in ("plan", "calibration", "census", "observed"):
        calc.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "plan":
            seed = secrets.token_hex(16) if args.seed is None else args.seed
            output = make_plan(args.first, args.cycles, args.blocks, args.per_block, seed)
        else:
            plan = json.loads(args.plan.read_text(encoding="utf-8"))
            output = estimate(plan, read_measurements(args.calibration, (RH, UPTAKE)),
                              read_measurements(args.census, (RH,)), read_measurements(args.observed, (UPTAKE,)))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"cycle audit: {exc}\n")
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
