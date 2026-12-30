#!/usr/bin/env python3
"""
InvestTemp° (https://investtemp.com/) — Zero-Dependency Open Methodology Verifier

Independently verifies:
  1. Causal 20-year rolling percentile calculation (strict zero-lookahead: uses only samples <= t).
  2. 70% strong / 30% weak / 0% watch composite temperature & cross-indicator dispersion (sigma).
  3. Three-persona (conservative / balanced / aggressive) 5-tier action codes with conservative 1-veto guard.
  4. Zero-lookahead 12-month forward return odds across low / mid / high temperature regimes.

Usage:
  python3 verify_thermometer.py --fetch-live sp500
  python3 verify_thermometer.py --csv exported-indicator.csv --direction same
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import statistics
import sys
import urllib.request
from typing import Iterable, Sequence

LIVE_SERIES_BASE = "https://investtemp.com/data/series/thermometers"
VALID_SLUGS = ("sp500", "nasdaq-100", "gold", "us-treasury", "crude-oil")


def parse_iso_date(date_str: str) -> dt.date:
    return dt.date.fromisoformat(date_str.strip()[:10])


def rolling_20y_percentile(
    dates: Sequence[str],
    values: Sequence[float | None],
    direction: str = "same",
    window_years: int = 20,
) -> list[float | None]:
    """
    Compute causal rolling percentile in [0, 100] at every date t using strictly
    historical observations within [t - window_years, t] (zero lookahead bias).

    direction:
      - "same":    higher raw value -> higher heat percentile (e.g., Shiller CAPE)
      - "inverse": higher raw value -> lower heat percentile  (e.g., Equity Risk Premium)
    """
    if direction not in ("same", "inverse"):
        raise ValueError(f"Unsupported direction: {direction}")
    if len(dates) != len(values):
        raise ValueError("dates and values must have equal length")

    parsed_dates = [parse_iso_date(d) for d in dates]
    window_days = int(window_years * 365.25)
    result: list[float | None] = []

    for i, (curr_date, curr_val) in enumerate(zip(parsed_dates, values)):
        if curr_val is None or not math.isfinite(curr_val):
            result.append(None)
            continue

        cutoff = curr_date - dt.timedelta(days=window_days)
        hist = [
            v
            for j in range(i + 1)
            if parsed_dates[j] >= cutoff and (v := values[j]) is not None and math.isfinite(v)
        ]
        if len(hist) < 2:
            result.append(50.0)
            continue

        below = sum(1 for v in hist if v < curr_val)
        equal = sum(1 for v in hist if v == curr_val)
        raw_pct = ((below + 0.5 * max(equal - 1, 0)) / (len(hist) - 1)) * 100.0
        raw_pct = max(0.0, min(100.0, raw_pct))
        heat = raw_pct if direction == "same" else (100.0 - raw_pct)
        result.append(round(heat, 2))

    return result


def compute_composite_temperature(
    weighted_heats: Sequence[tuple[float, float]],
) -> tuple[float, float]:
    """
    Given a sequence of (weight, heat_percentile) pairs for active indicators
    (strong = 70 total, weak = 30 total, watch = 0), compute:
      - weighted composite temperature in [0, 100]
      - population dispersion sigma across weighted indicators
    """
    active = [(w, h) for w, h in weighted_heats if w > 0 and math.isfinite(h)]
    if not active:
        raise ValueError("At least one indicator with positive weight is required")
    total_w = sum(w for w, _ in active)
    temp = sum(w * h for w, h in active) / total_w
    heats = [h for _, h in active]
    sigma = statistics.pstdev(heats) if len(heats) > 1 else 0.0
    return round(temp, 1), round(sigma, 1)


def evaluate_three_personas(
    temperature: float,
    strong_heats: Iterable[float],
    weak_heats: Iterable[float] = (),
    sahm_triggered: bool = False,
) -> dict[str, str]:
    """
    Apply InvestTemp°'s white-box 5-tier action codes:
      STRONG_BUY | ACCUMULATE | WAIT_HOLD | TRIM | AVOID
    """
    strong_veto = any(h > 65.0 for h in strong_heats)
    weak_veto = any(h > 85.0 for h in weak_heats)
    veto_active = strong_veto or weak_veto or sahm_triggered

    # Conservative (strict safety margin + 1-veto buy block)
    if temperature > 75.0:
        cons = "AVOID"
    elif temperature > 65.0:
        cons = "TRIM"
    elif veto_active:
        cons = "WAIT_HOLD"
    elif temperature <= 20.0:
        cons = "STRONG_BUY"
    elif temperature <= 35.0:
        cons = "ACCUMULATE"
    else:
        cons = "WAIT_HOLD"

    # Balanced
    if temperature > 80.0:
        bal = "AVOID"
    elif temperature > 65.0:
        bal = "TRIM"
    elif temperature <= 25.0:
        bal = "STRONG_BUY"
    elif temperature <= 42.0:
        bal = "ACCUMULATE"
    else:
        bal = "WAIT_HOLD"

    # Aggressive
    if temperature > 88.0:
        agg = "AVOID"
    elif temperature > 75.0:
        agg = "TRIM"
    elif temperature <= 35.0:
        agg = "STRONG_BUY"
    elif temperature <= 55.0:
        agg = "ACCUMULATE"
    else:
        agg = "WAIT_HOLD"

    return {"conservative": cons, "balanced": bal, "aggressive": agg}


def compute_forward_12m_odds(
    dates: Sequence[str],
    temps: Sequence[float | None],
    prices: Sequence[float | None],
) -> dict[str, dict[str, float | int | None]]:
    """
    Sample month-end points and compute non-lookahead forward 12-month return
    statistics grouped into Cold (<40), Mid (40-65), and Hot (>65) regimes.
    """
    monthly: list[tuple[dt.date, float, float]] = []
    seen_ym: dict[tuple[int, int], tuple[dt.date, float, float]] = {}
    for d_str, t, p in zip(dates, temps, prices):
        if t is None or p is None or p <= 0:
            continue
        d = parse_iso_date(d_str)
        seen_ym[(d.year, d.month)] = (d, t, p)
    for ym in sorted(seen_ym.keys()):
        monthly.append(seen_ym[ym])

    buckets: dict[str, list[float]] = {"cold (<40°C)": [], "neutral (40-65°C)": [], "hot (>65°C)": []}
    for i in range(len(monthly) - 12):
        _, t0, p0 = monthly[i]
        _, _, p12 = monthly[i + 12]
        ret_pct = ((p12 / p0) - 1.0) * 100.0
        if t0 < 40.0:
            buckets["cold (<40°C)"].append(ret_pct)
        elif t0 <= 65.0:
            buckets["neutral (40-65°C)"].append(ret_pct)
        else:
            buckets["hot (>65°C)"].append(ret_pct)

    summary: dict[str, dict[str, float | int | None]] = {}
    for label, vals in buckets.items():
        if not vals:
            summary[label] = {"samples": 0, "avg_1y_pct": None, "median_1y_pct": None, "win_rate_pct": None}
            continue
        wins = sum(1 for v in vals if v > 0)
        summary[label] = {
            "samples": len(vals),
            "avg_1y_pct": round(statistics.mean(vals), 2),
            "median_1y_pct": round(statistics.median(vals), 2),
            "win_rate_pct": round((wins / len(vals)) * 100.0, 1),
        }
    return summary


def verify_live_asset(slug: str) -> None:
    url = f"{LIVE_SERIES_BASE}/{slug}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "investtemp-open-verifier/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    dates = payload["dates"]
    bench = payload["benchmarkSeries"]
    ver_map = payload.get("versionSeries") or payload.get("versions") or {}
    default_ver = sorted(ver_map.keys())[-1]
    temps = ver_map[default_ver]["temperatureSeries"]

    latest_idx = max(i for i, t in enumerate(temps) if t is not None)
    odds = compute_forward_12m_odds(dates, temps, bench)

    print(f"=== InvestTemp° Live Verification: {slug} ({default_ver}) ===")
    print(f"Source URL : {url}")
    print(f"Points     : {len(dates)} ({dates[0]} -> {dates[latest_idx]})")
    print(f"Latest Temp: {temps[latest_idx]:.1f}°C | Benchmark: {bench[latest_idx]}")
    print("Zero-Lookahead 12M Forward Return Odds (Month-End Samples):")
    for regime, stats in odds.items():
        print(
            f"  - {regime:18s}: n={stats['samples']:3d} | "
            f"avg={stats['avg_1y_pct']}% | median={stats['median_1y_pct']}% | win_rate={stats['win_rate_pct']}%"
        )


def verify_csv_file(csv_path: str, direction: str) -> None:
    dates: list[str] = []
    values: list[float | None] = []
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError("Empty CSV file")
        date_col = next((c for c in reader.fieldnames if "date" in c.lower() or "日期" in c), reader.fieldnames[0])
        val_col = next(
            (c for c in reader.fieldnames if c != date_col and ("raw" in c.lower() or "value" in c.lower() or "数值" in c or "读数" in c)),
            reader.fieldnames[1],
        )
        for row in reader:
            d = (row.get(date_col) or "").strip()
            raw_s = (row.get(val_col) or "").strip()
            if not d:
                continue
            dates.append(d)
            try:
                values.append(float(raw_s))
            except ValueError:
                values.append(None)

    heats = rolling_20y_percentile(dates, values, direction=direction)
    valid = [(d, v, h) for d, v, h in zip(dates, values, heats) if v is not None and h is not None]
    if not valid:
        raise ValueError("No valid numeric observations found in CSV")
    last_d, last_v, last_h = valid[-1]
    print(f"=== InvestTemp° CSV Causal 20Y Percentile Verification ===")
    print(f"File       : {csv_path} (direction={direction})")
    print(f"Valid Rows : {len(valid)} ({valid[0][0]} -> {last_d})")
    print(f"Latest     : raw={last_v} | causal_20y_heat={last_h:.2f}%")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="InvestTemp° Open Methodology Verifier")
    parser.add_argument("--fetch-live", choices=VALID_SLUGS, help="Verify live public JSON series from investtemp.com")
    parser.add_argument("--csv", help="Path to an indicator CSV exported from investtemp.com")
    parser.add_argument("--direction", choices=("same", "inverse"), default="same", help="Indicator heat direction")
    args = parser.parse_args(argv)

    if args.fetch_live:
        verify_live_asset(args.fetch_live)
        return 0
    if args.csv:
        verify_csv_file(args.csv, args.direction)
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
