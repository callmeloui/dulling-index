#!/usr/bin/env python3
"""
build_site_data.py - Reproducible data & IRT pipeline for Lame Duck Models.

Reads:
  - data/raw/epoch_capabilities_index/eci_scores.csv
  - data/raw/epoch_capabilities_index/edi_scores.csv
  - data/raw/epoch_capabilities_index/processed_data_for_eci.csv
  - data/raw/epoch_capabilities_index/eci_bootstraps.json
  - data/raw/cyber/eci_scores.csv
  - data/release_lags.csv

Computes (using pure Python 3.12 stdlib - zero external dependencies):
  1. Validated Release-Lag Forensics (L(t)) with per-timestamp source receipts
     and strict null handling (missing dates are never imputed).
  2. Empirical General-ECI frontier pace (r0) and median release lag (L) to
     anchor the Overhang Simulator presets.
  3. Domain-Specific ECI trajectories for Treatment (AI R&D / Frontier SWE)
     vs. Control (General Reasoning / Math / Knowledge) following Epoch AI's
     published domain-ECI methodology:
       - Strict 5%–95% non-saturation filter before fitting
       - Minimum >= 2 non-saturated benchmarks per domain basket
       - Fixed general-ECI benchmark difficulty (EDI) and slope parameters
       - 300-draw joint bootstrap combining Epoch's benchmark parameter draws
         (eci_bootstraps.json) with benchmark-basket resampling with replacement
       - Leave-one-benchmark-out sensitivity diagnostics for 2026 H2
  4. Real 2026 Positive Control from Epoch AI's official Cyber ECI CSVs,
     comparing Public GA/API vs. Restricted/Withheld cyber frontiers and
     Anthropic's Q2 2026 Claude Mythos holdback vs. Claude Opus 4.7/4.8.

Writes:
  - site/data.json
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Configuration & Canonical Benchmark Baskets
# ---------------------------------------------------------------------------

PERIODS = ["2024 H1", "2024 H2", "2025 H1", "2025 H2", "2026 H1", "2026 H2"]
MIN_PERF = 0.05
MAX_PERF = 0.95
MIN_BENCHMARKS_PER_BASKET = 2
TOP_K_FRONTIER = 3
DEFAULT_BOOTSTRAP_DRAWS = 300
DEFAULT_SEED = 42

# Benchmarks in Epoch's official ECI (edi_scores.csv) partitioned by domain.
# Note: CursorBench 4.0 and HLE are excluded because Epoch's benchmark_metadata.csv
# marks in_eci=False for them; OSWorld 2.0 has <10 observations.
TREATMENT_BENCHMARKS: dict[str, str] = {
    "PostTrainBench": "AI R&D",
    "WeirdML v3": "AI R&D",
    "WeirdML": "AI R&D",
    "FrontierSWE": "Agentic SWE",
    "FrontierCode": "Agentic SWE",
    "MirrorCode": "Agentic SWE",
    "GSO-Bench": "Systems / Perf SWE",
    "Terminal Bench": "Agentic SWE",
    "Aider polyglot": "Coding",
    "METR Time Horizons": "Autonomous R&D",
}

CONTROL_BENCHMARKS: dict[str, str] = {
    "FrontierMath-Tier-4-v2-Private": "Mathematics",
    "FrontierMath-Tier-4-2025-07-01-Private": "Mathematics",
    "FrontierMath-Tiers-1-3-v2-Private": "Mathematics",
    "FrontierMath-2025-02-28-Private": "Mathematics",
    "ProofBench": "Mathematics",
    "OTIS Mock AIME 2024-2025": "Mathematics",
    "MATH level 5": "Mathematics",
    "ARC-AGI-2": "Conceptual Reasoning",
    "ARC-AGI": "Conceptual Reasoning",
    "SimpleQA Verified": "World Knowledge",
    "SimpleBench": "Reasoning",
    "LMCA": "Reasoning",
    "DTBench": "Conceptual Reasoning",
    "GPQA diamond": "Science",
    "Chess Puzzles": "Games / Planning",
    "Mystery Game Puzzles": "Games / Planning",
    "EBR-bench": "Games / Planning",
    "Furniture Assembly": "Spatial / Planning",
    "SpireClimb": "Games / Planning",
}

PURE_RD_BENCHMARKS = {"PostTrainBench", "WeirdML v3", "WeirdML", "METR Time Horizons"}
PURE_SWE_BENCHMARKS = {"FrontierSWE", "FrontierCode", "MirrorCode", "GSO-Bench", "Terminal Bench", "Aider polyglot"}
GAMES_CONTROL_BENCHMARKS = {"Chess Puzzles", "Mystery Game Puzzles", "EBR-bench", "Furniture Assembly", "SpireClimb"}

ALLOWED_LABS = {"OpenAI", "Anthropic", "Google DeepMind", "xAI", "DeepSeek", "Alibaba", "MiniMax", "Amazon"}
ALLOWED_ACCESS = {"Closed weights", "Limited access", "Open weights", "Internal (Pre-release)"}


# ---------------------------------------------------------------------------
# Math & Utility Helpers
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def sigmoid(x: float) -> float:
    if x >= 0.0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


def parse_iso_date(val: str | None) -> dt.date | None:
    if not val:
        return None
    s = val.strip()
    if not s:
        return None
    return dt.date.fromisoformat(s)


def days_between(d1: dt.date | None, d2: dt.date | None) -> int | None:
    if d1 is None or d2 is None:
        return None
    return (d2 - d1).days


def date_to_period(date_str: str) -> str | None:
    if not date_str or date_str < "2024-01-01" or date_str > "2026-12-31":
        return None
    yr = int(date_str[:4])
    mo = int(date_str[5:7])
    half = "H1" if mo <= 6 else "H2"
    p = f"{yr} {half}"
    return p if p in PERIODS else None


def quantile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return s[lo]
    frac = pos - lo
    return s[lo] * (1.0 - frac) + s[hi] * frac


def round_or_none(val: float | None, ndigits: int = 2) -> float | None:
    return None if val is None else round(val, ndigits)


def slugify(name: str) -> str:
    out = []
    for ch in name.lower():
        if ch.isalnum():
            out.append(ch)
        else:
            out.append("_")
    slug = "".join(out)
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug.strip("_")


# ---------------------------------------------------------------------------
# Exact Epoch Domain-Specific ECI Refit (Fixed Benchmark Parameters)
# ---------------------------------------------------------------------------

def fit_domain_eci(
    obs: list[tuple[float, float, float]],
    min_benchmarks: int = MIN_BENCHMARKS_PER_BASKET,
    reg: float = 1e-4,
) -> float | None:
    """
    Fits a single model's domain ECI score C given fixed (edi, slope) parameters
    and non-saturated observations y in [0.05, 0.95], minimizing:
        sum_b (sigmoid(slope_b * (C - edi_b)) - y_b)^2 + reg * ((C - 140)/50)^2
    Returns None if fewer than `min_benchmarks` non-saturated scores are present.
    """
    mid = [(d, a, y) for (d, a, y) in obs if MIN_PERF <= y <= MAX_PERF]
    if len(mid) < min_benchmarks:
        return None

    # Fast warm-start from weighted median/mean of single-benchmark implied ECIs
    implied = []
    for d, a, y in mid:
        if a > 1e-6:
            implied.append(d + math.log(y / (1.0 - y)) / a)
    center = statistics.median(implied) if implied else 140.0
    center = max(85.0, min(205.0, center))

    def loss(c: float) -> float:
        total = 0.0
        for d, a, y in mid:
            diff = sigmoid(a * (c - d)) - y
            total += diff * diff
        z = (c - 140.0) / 50.0
        return total + reg * z * z

    # Coarse local scan around warm start to guard against any flatness, then golden-section
    lo_scan = max(75.0, center - 25.0)
    hi_scan = min(215.0, center + 25.0)
    best_c = center
    best_l = loss(center)
    steps = 50
    step_w = (hi_scan - lo_scan) / steps
    for i in range(steps + 1):
        c = lo_scan + i * step_w
        val = loss(c)
        if val < best_l:
            best_l = val
            best_c = c

    lo = best_c - step_w
    hi = best_c + step_w
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    for _ in range(36):
        c1 = hi - gr * (hi - lo)
        c2 = lo + gr * (hi - lo)
        if loss(c1) < loss(c2):
            hi = c2
        else:
            lo = c1
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# Step 1: Load & Validate Release Lags
# ---------------------------------------------------------------------------

def load_and_validate_release_lags(
    csv_path: Path,
    gen_eci_map: dict[str, dict[str, Any]],
    cyber_eci_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    rows_out: list[dict[str, Any]] = []
    errors: list[str] = []

    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for line_no, raw in enumerate(reader, start=2):
            mid = raw["model_id"].strip()
            lab = raw["lab"].strip()
            acc = raw["accessibility"].strip()

            if lab not in ALLOWED_LABS:
                errors.append(f"Line {line_no} ({mid}): invalid lab '{lab}'")
            if acc not in ALLOWED_ACCESS:
                errors.append(f"Line {line_no} ({mid}): invalid accessibility '{acc}'")

            d_cut = parse_iso_date(raw["training_cutoff"])
            d_eval = parse_iso_date(raw["pre_deploy_eval_date"])
            d_prev = parse_iso_date(raw["preview_or_api_date"])
            d_ga = parse_iso_date(raw["ga_date"])

            u_cut = raw["training_cutoff_source_url"].strip() or None
            u_eval = raw["pre_deploy_eval_source_url"].strip() or None
            u_prev = raw["preview_or_api_source_url"].strip() or None
            u_ga = raw["ga_source_url"].strip() or None

            # Enforce source-URL presence for every non-null date
            for label, d_val, u_val in [
                ("training_cutoff", d_cut, u_cut),
                ("pre_deploy_eval_date", d_eval, u_eval),
                ("preview_or_api_date", d_prev, u_prev),
                ("ga_date", d_ga, u_ga),
            ]:
                if d_val is not None and (not u_val or not u_val.startswith("https://")):
                    errors.append(f"Line {line_no} ({mid}): {label} set without valid https:// source URL")

            # Chronological monotonicity checks
            if d_cut and d_eval and d_cut > d_eval:
                errors.append(f"Line {line_no} ({mid}): training_cutoff > pre_deploy_eval_date")
            if d_cut and d_prev and d_cut > d_prev:
                errors.append(f"Line {line_no} ({mid}): training_cutoff > preview_or_api_date")
            if d_cut and d_ga and d_cut > d_ga:
                errors.append(f"Line {line_no} ({mid}): training_cutoff > ga_date")
            if d_eval and d_ga and d_eval > d_ga:
                errors.append(f"Line {line_no} ({mid}): pre_deploy_eval_date > ga_date")
            if d_prev and d_ga and d_prev > d_ga:
                errors.append(f"Line {line_no} ({mid}): preview_or_api_date > ga_date")

            epoch_name = raw["epoch_model_name"].strip()
            gen_info = gen_eci_map.get(epoch_name)
            cyb_info = cyber_eci_map.get(epoch_name)
            withheld = raw["withheld_flag"].strip().lower() == "true"

            rows_out.append({
                "model_id": mid,
                "epoch_model_name": epoch_name or None,
                "display_name": raw["display_name"].strip(),
                "lab": lab,
                "accessibility": acc,
                "is_open_weight": acc == "Open weights",
                "is_internal_prerelease": acc == "Internal (Pre-release)",
                "withheld": withheld,
                "dates": {
                    "training_cutoff": d_cut.isoformat() if d_cut else None,
                    "training_cutoff_precision": raw["training_cutoff_precision"].strip() or None,
                    "pre_deploy_eval_date": d_eval.isoformat() if d_eval else None,
                    "pre_deploy_eval_precision": raw["pre_deploy_eval_precision"].strip() or None,
                    "preview_or_api_date": d_prev.isoformat() if d_prev else None,
                    "ga_date": d_ga.isoformat() if d_ga else None,
                },
                "sources": {
                    "training_cutoff": u_cut,
                    "pre_deploy_eval_date": u_eval,
                    "preview_or_api_date": u_prev,
                    "ga_date": u_ga,
                },
                "intervals_days": {
                    "cutoff_to_ga": days_between(d_cut, d_ga),
                    "eval_to_ga": days_between(d_eval, d_ga),
                    "preview_to_ga": days_between(d_prev, d_ga),
                    "cutoff_to_preview": days_between(d_cut, d_prev),
                },
                "epoch_scores": {
                    "general_eci": round_or_none(gen_info["eci"]) if gen_info else None,
                    "general_eci_ci": (
                        [round(gen_info["eci_ci_low"], 2), round(gen_info["eci_ci_high"], 2)]
                        if gen_info and gen_info["eci_ci_low"] is not None
                        else None
                    ),
                    "cyber_eci": round_or_none(cyb_info["eci"]) if cyb_info else None,
                },
                "notes": raw["notes"].strip(),
            })

    if errors:
        raise ValueError("release_lags.csv validation failed:\n  " + "\n  ".join(errors))

    # Cohort summaries (excluding withheld and internal pre-release models from GA lag medians)
    def summarize_cohort(subset: list[dict[str, Any]]) -> dict[str, Any]:
        c2g = [r["intervals_days"]["cutoff_to_ga"] for r in subset if r["intervals_days"]["cutoff_to_ga"] is not None]
        e2g = [r["intervals_days"]["eval_to_ga"] for r in subset if r["intervals_days"]["eval_to_ga"] is not None]
        p2g = [r["intervals_days"]["preview_to_ga"] for r in subset if r["intervals_days"]["preview_to_ga"] is not None]
        return {
            "n_models": len(subset),
            "cutoff_to_ga": {
                "n_disclosed": len(c2g),
                "n_null": len(subset) - len(c2g),
                "median_days": round_or_none(statistics.median(c2g), 1) if c2g else None,
                "median_months": round_or_none(statistics.median(c2g) / 30.4375, 2) if c2g else None,
                "iqr_days": [round_or_none(quantile(c2g, 0.25), 1), round_or_none(quantile(c2g, 0.75), 1)] if len(c2g) >= 2 else None,
            },
            "eval_to_ga": {
                "n_disclosed": len(e2g),
                "n_null": len(subset) - len(e2g),
                "median_days": round_or_none(statistics.median(e2g), 1) if e2g else None,
                "median_months": round_or_none(statistics.median(e2g) / 30.4375, 2) if e2g else None,
                "min_days": min(e2g) if e2g else None,
                "max_days": max(e2g) if e2g else None,
            },
            "preview_to_ga": {
                "n_disclosed": len(p2g),
                "median_days": round_or_none(statistics.median(p2g), 1) if p2g else None,
            },
        }

    closed_24_25 = [
        r for r in rows_out
        if not r["is_open_weight"] and not r["withheld"] and not r["is_internal_prerelease"]
        and r["dates"]["ga_date"] and r["dates"]["ga_date"] < "2026-01-01"
    ]
    closed_2026 = [
        r for r in rows_out
        if not r["is_open_weight"] and not r["withheld"] and not r["is_internal_prerelease"]
        and r["dates"]["ga_date"] and r["dates"]["ga_date"] >= "2026-01-01"
    ]
    open_controls = [r for r in rows_out if r["is_open_weight"]]
    withheld_rows = [r for r in rows_out if r["withheld"]]
    prerelease_rows = [r for r in rows_out if r["is_internal_prerelease"]]

    return {
        "models": rows_out,
        "summary": {
            "total_models": len(rows_out),
            "withheld_models": len(withheld_rows),
            "internal_prerelease_models": len(prerelease_rows),
            "closed_2024_2025": summarize_cohort(closed_24_25),
            "closed_2026": summarize_cohort(closed_2026),
            "open_weight_controls": summarize_cohort(open_controls),
            "null_audit": {
                "missing_training_cutoff": sum(1 for r in rows_out if r["dates"]["training_cutoff"] is None),
                "missing_pre_deploy_eval_date": sum(1 for r in rows_out if r["dates"]["pre_deploy_eval_date"] is None),
                "missing_ga_date_withheld": sum(1 for r in rows_out if r["withheld"] and r["dates"]["ga_date"] is None),
                "missing_ga_date_internal_prerelease": sum(1 for r in rows_out if r["is_internal_prerelease"] and r["dates"]["ga_date"] is None),
            },
        },
    }


# ---------------------------------------------------------------------------
# Step 2: Empirical General-ECI Frontier Slope (r0)
# ---------------------------------------------------------------------------

def compute_frontier_slope_r0(gen_eci_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """
    Computes the empirical General-ECI frontier pace (points/year) via OLS on
    record-setting frontier models from 2024-09-01 (reasoning era) through 2026-12-09.
    """
    candidates = [
        m for m in gen_eci_map.values()
        if m["date"] >= "2024-09-01" and m["eci"] is not None and not m.get("is_restricted")
    ]
    candidates.sort(key=lambda x: x["date"])

    frontier = []
    best = -1e9
    for m in candidates:
        if m["eci"] > best:
            best = m["eci"]
            d = dt.date.fromisoformat(m["date"])
            t_yr = d.year + (d.timetuple().tm_yday - 1) / 365.25
            frontier.append((t_yr, m["eci"], m["Model"], m["date"]))

    xs = [p[0] for p in frontier]
    ys = [p[1] for p in frontier]
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx > 0 else 14.0

    return {
        "slope_eci_pts_per_year": round(slope, 2),
        "n_frontier_models": len(frontier),
        "window_start": "2024-09-01",
        "latest_frontier_model": frontier[-1][2] if frontier else None,
        "latest_frontier_eci": round(frontier[-1][1], 2) if frontier else None,
        "latest_frontier_date": frontier[-1][3] if frontier else None,
        "frontier_points": [
            {"model": p[2], "date": p[3], "t_yr": round(p[0], 4), "eci": round(p[1], 2)}
            for p in frontier
        ],
    }


# ---------------------------------------------------------------------------
# Step 3: Domain-Specific ECI & Bootstrapped Dulling Index
# ---------------------------------------------------------------------------

def compute_dulling_index_pipeline(
    gen_eci_map: dict[str, dict[str, Any]],
    edi_map: dict[str, dict[str, Any]],
    proc_rows: list[dict[str, str]],
    bootstraps_json: dict[str, Any],
    n_boot: int = DEFAULT_BOOTSTRAP_DRAWS,
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    # Organize scores by model
    model_scores: dict[str, dict[str, float]] = defaultdict(dict)
    bench_period_cov: dict[str, dict[str, int]] = defaultdict(lambda: {p: 0 for p in PERIODS})
    bench_labs: dict[str, set[str]] = defaultdict(set)

    for r in proc_rows:
        m = r["Model"]
        b = r["benchmark"]
        perf = float(r["performance"])
        model_scores[m][b] = perf
        p = date_to_period(r["date"])
        if p and MIN_PERF <= perf <= MAX_PERF:
            bench_period_cov[b][p] += 1
            org = gen_eci_map.get(m, {}).get("Organization")
            if org:
                bench_labs[b].add(org)

    # Helper to compute period Top-K frontier Treatment & Control ECIs for given baskets & EDI params
    def evaluate_baskets(
        treat_set: set[str],
        ctrl_set: set[str],
        param_lookup: dict[str, tuple[float, float]],
        treat_weights: dict[str, int] | None = None,
        ctrl_weights: dict[str, int] | None = None,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        model_fits: list[dict[str, Any]] = []
        for m, scores in model_scores.items():
            meta = gen_eci_map.get(m)
            if not meta or meta.get("is_restricted"):
                continue
            p = date_to_period(meta["date"])
            if not p:
                continue

            t_obs: list[tuple[float, float, float]] = []
            c_obs: list[tuple[float, float, float]] = []
            for b, y in scores.items():
                if b not in param_lookup:
                    continue
                d, a = param_lookup[b]
                if b in treat_set:
                    w = treat_weights[b] if treat_weights is not None else 1
                    for _ in range(w):
                        t_obs.append((d, a, y))
                elif b in ctrl_set:
                    w = ctrl_weights[b] if ctrl_weights is not None else 1
                    for _ in range(w):
                        c_obs.append((d, a, y))

            # Enforce >= 2 DISTINCT non-saturated benchmarks in each basket (even under bootstrap weights)
            t_distinct = sum(1 for b, y in scores.items() if b in treat_set and b in param_lookup and MIN_PERF <= y <= MAX_PERF and (treat_weights is None or treat_weights[b] > 0))
            c_distinct = sum(1 for b, y in scores.items() if b in ctrl_set and b in param_lookup and MIN_PERF <= y <= MAX_PERF and (ctrl_weights is None or ctrl_weights[b] > 0))
            if t_distinct < MIN_BENCHMARKS_PER_BASKET or c_distinct < MIN_BENCHMARKS_PER_BASKET:
                continue

            t_eci = fit_domain_eci(t_obs, min_benchmarks=MIN_BENCHMARKS_PER_BASKET)
            c_eci = fit_domain_eci(c_obs, min_benchmarks=MIN_BENCHMARKS_PER_BASKET)
            if t_eci is None or c_eci is None:
                continue

            model_fits.append({
                "model": m,
                "date": meta["date"],
                "period": p,
                "org": meta["Organization"],
                "accessibility": meta["Accessibility group"],
                "general_eci": meta["eci"],
                "treatment_eci": t_eci,
                "control_eci": c_eci,
                "gap": t_eci - c_eci,
                "n_treatment": t_distinct,
                "n_control": c_distinct,
            })

        period_summary: list[dict[str, Any]] = []
        prev_t: float | None = None
        prev_c: float | None = None
        for p in PERIODS:
            sub = [x for x in model_fits if x["period"] == p]
            if not sub:
                period_summary.append({
                    "period": p, "n_eligible_models": 0, "frontier_models": [],
                    "treatment_eci": None, "control_eci": None, "gap": None,
                    "delta_treatment": None, "delta_control": None, "dulling_index": None,
                })
                continue
            top_k = sorted(sub, key=lambda x: -x["general_eci"])[:TOP_K_FRONTIER]
            t_avg = statistics.mean(x["treatment_eci"] for x in top_k)
            c_avg = statistics.mean(x["control_eci"] for x in top_k)
            d_t = (t_avg - prev_t) if prev_t is not None else None
            d_c = (c_avg - prev_c) if prev_c is not None else None
            di = (d_t / d_c) if (d_t is not None and d_c is not None and d_c > 0.5) else None

            period_summary.append({
                "period": p,
                "n_eligible_models": len(sub),
                "frontier_models": [x["model"] for x in top_k],
                "treatment_eci": t_avg,
                "control_eci": c_avg,
                "gap": t_avg - c_avg,
                "delta_treatment": d_t,
                "delta_control": d_c,
                "dulling_index": di,
            })
            prev_t, prev_c = t_avg, c_avg

        return period_summary, model_fits

    # Point estimate using Epoch's published EDI & slopes
    point_params = {b: (v["edi"], v["slope"]) for b, v in edi_map.items()}
    treat_names = [b for b in TREATMENT_BENCHMARKS if b in point_params]
    ctrl_names = [b for b in CONTROL_BENCHMARKS if b in point_params]
    point_periods, point_models = evaluate_baskets(set(treat_names), set(ctrl_names), point_params)

    # Joint Bootstrap (Epoch parameter draws x benchmark-subset resampling)
    rng = random.Random(seed)
    bs_bench_names = bootstraps_json["benchmark"]["names"]
    bs_diffs = bootstraps_json["benchmark"]["difficulty_samples"]
    bs_slopes = bootstraps_json["benchmark"]["slope_samples"]
    # Shape is [num_samples][num_benchmarks], already linearly mapped onto ECI scale
    n_epoch_draws = len(bs_diffs) if bs_diffs else 0

    boot_t: dict[str, list[float]] = {p: [] for p in PERIODS}
    boot_c: dict[str, list[float]] = {p: [] for p in PERIODS}
    boot_gap: dict[str, list[float]] = {p: [] for p in PERIODS}
    boot_di: dict[str, list[float]] = {p: [] for p in PERIODS}

    for _ in range(n_boot):
        draw_idx = rng.randrange(n_epoch_draws) if n_epoch_draws > 0 else 0
        draw_params: dict[str, tuple[float, float]] = {}
        if n_epoch_draws > 0:
            row_d = bs_diffs[draw_idx]
            row_s = bs_slopes[draw_idx]
            for j, bname in enumerate(bs_bench_names):
                draw_params[bname] = (float(row_d[j]), float(row_s[j]))
        else:
            draw_params = point_params

        # Resample benchmarks with replacement within each basket
        t_counts: dict[str, int] = defaultdict(int)
        for _ in range(len(treat_names)):
            t_counts[rng.choice(treat_names)] += 1
        c_counts: dict[str, int] = defaultdict(int)
        for _ in range(len(ctrl_names)):
            c_counts[rng.choice(ctrl_names)] += 1

        bs_periods, _ = evaluate_baskets(
            set(treat_names), set(ctrl_names), draw_params,
            treat_weights=t_counts, ctrl_weights=c_counts,
        )
        for row in bs_periods:
            p = row["period"]
            if row["treatment_eci"] is not None:
                boot_t[p].append(row["treatment_eci"])
            if row["control_eci"] is not None:
                boot_c[p].append(row["control_eci"])
            if row["gap"] is not None:
                boot_gap[p].append(row["gap"])
            if row["dulling_index"] is not None:
                boot_di[p].append(row["dulling_index"])

    # Attach 90% CIs (5th–95th percentile, matching Epoch ECI convention)
    trajectory_out = []
    for row in point_periods:
        p = row["period"]
        trajectory_out.append({
            "period": p,
            "n_eligible_models": row["n_eligible_models"],
            "frontier_models": row["frontier_models"],
            "treatment_eci": round_or_none(row["treatment_eci"]),
            "treatment_ci_90": [round_or_none(quantile(boot_t[p], 0.05)), round_or_none(quantile(boot_t[p], 0.95))],
            "control_eci": round_or_none(row["control_eci"]),
            "control_ci_90": [round_or_none(quantile(boot_c[p], 0.05)), round_or_none(quantile(boot_c[p], 0.95))],
            "gap": round_or_none(row["gap"]),
            "gap_ci_90": [round_or_none(quantile(boot_gap[p], 0.05)), round_or_none(quantile(boot_gap[p], 0.95))],
            "delta_treatment": round_or_none(row["delta_treatment"]),
            "delta_control": round_or_none(row["delta_control"]),
            "dulling_index": round_or_none(row["dulling_index"], 3),
            "dulling_index_ci_90": (
                [round_or_none(quantile(boot_di[p], 0.05), 3), round_or_none(quantile(boot_di[p], 0.95), 3)]
                if boot_di[p] else None
            ),
            "bootstrap_valid_draws": len(boot_di[p]) if p != PERIODS[0] else len(boot_t[p]),
        })

    # Leave-one-benchmark-out sensitivity for 2026 H2 Dulling Index
    loo_results = []
    for b in treat_names:
        sub_t = set(treat_names) - {b}
        sub_p, _ = evaluate_baskets(sub_t, set(ctrl_names), point_params)
        last = sub_p[-1]
        loo_results.append({
            "dropped_benchmark": b,
            "basket": "treatment",
            "dulling_index_2026_h2": round_or_none(last["dulling_index"], 3),
            "gap_2026_h2": round_or_none(last["gap"]),
            "frontier_models_2026_h2": last["frontier_models"],
        })
    for b in ctrl_names:
        sub_c = set(ctrl_names) - {b}
        sub_p, _ = evaluate_baskets(set(treat_names), sub_c, point_params)
        last = sub_p[-1]
        loo_results.append({
            "dropped_benchmark": b,
            "basket": "control",
            "dulling_index_2026_h2": round_or_none(last["dulling_index"], 3),
            "gap_2026_h2": round_or_none(last["gap"]),
            "frontier_models_2026_h2": last["frontier_models"],
        })

    # Export benchmark catalog & compact model-benchmark matrix for live browser re-basketing
    benchmark_catalog = []
    all_selected_benches = treat_names + ctrl_names
    for b in all_selected_benches:
        role = "treatment" if b in TREATMENT_BENCHMARKS else "control"
        cat = TREATMENT_BENCHMARKS.get(b) or CONTROL_BENCHMARKS.get(b)
        benchmark_catalog.append({
            "id": slugify(b),
            "name": b,
            "default_role": role,
            "category": cat,
            "edi": round(edi_map[b]["edi"], 2),
            "slope": round(edi_map[b]["slope"], 4),
            "release_date": edi_map[b]["release_date"],
            "n_labs": len(bench_labs[b]),
            "coverage_by_period": bench_period_cov[b],
            "total_non_saturated_24_26": sum(bench_period_cov[b].values()),
        })

    # Compact model matrix for browser interactivity (all 2024-2026 models with >=2 non-sat scores in selected set)
    selected_set = set(all_selected_benches)
    compact_models = []
    for m, meta in sorted(gen_eci_map.items(), key=lambda kv: kv[1]["date"]):
        if meta.get("is_restricted"):
            continue
        p = date_to_period(meta["date"])
        if not p:
            continue
        scores = {
            slugify(b): round(y, 4)
            for b, y in model_scores.get(m, {}).items()
            if b in selected_set and MIN_PERF <= y <= MAX_PERF
        }
        if len(scores) >= 4:
            compact_models.append({
                "model": m,
                "date": meta["date"],
                "period": p,
                "org": meta["Organization"],
                "accessibility": meta["Accessibility group"],
                "general_eci": round(meta["eci"], 2),
                "scores": scores,
            })

    # Format top frontier model-level residuals for inspection
    model_audit_rows = [
        {
            "model": x["model"],
            "date": x["date"],
            "period": x["period"],
            "org": x["org"],
            "accessibility": x["accessibility"],
            "general_eci": round(x["general_eci"], 2),
            "treatment_eci": round(x["treatment_eci"], 2),
            "control_eci": round(x["control_eci"], 2),
            "gap": round(x["gap"], 2),
            "n_treatment": x["n_treatment"],
            "n_control": x["n_control"],
        }
        for x in sorted(point_models, key=lambda r: (-r["general_eci"]))
    ]

    # Helper to run joint bootstrap for any named sub-basket preset
    def bootstrap_basket_preset(t_list: list[str], c_list: list[str], preset_seed: int) -> list[dict[str, Any]]:
        pt_periods, _ = evaluate_baskets(set(t_list), set(c_list), point_params)
        r_local = random.Random(preset_seed)
        bt: dict[str, list[float]] = {p: [] for p in PERIODS}
        bc: dict[str, list[float]] = {p: [] for p in PERIODS}
        bg: dict[str, list[float]] = {p: [] for p in PERIODS}
        bdi: dict[str, list[float]] = {p: [] for p in PERIODS}
        for _ in range(n_boot):
            d_idx = r_local.randrange(n_epoch_draws) if n_epoch_draws > 0 else 0
            if n_epoch_draws > 0:
                rd_row = bs_diffs[d_idx]
                rs_row = bs_slopes[d_idx]
                dp = {bname: (float(rd_row[j]), float(rs_row[j])) for j, bname in enumerate(bs_bench_names)}
            else:
                dp = point_params
            tw: dict[str, int] = defaultdict(int)
            for _ in range(len(t_list)):
                tw[r_local.choice(t_list)] += 1
            cw: dict[str, int] = defaultdict(int)
            for _ in range(len(c_list)):
                cw[r_local.choice(c_list)] += 1
            bp, _ = evaluate_baskets(set(t_list), set(c_list), dp, treat_weights=tw, ctrl_weights=cw)
            for row in bp:
                p = row["period"]
                if row["treatment_eci"] is not None:
                    bt[p].append(row["treatment_eci"])
                if row["control_eci"] is not None:
                    bc[p].append(row["control_eci"])
                if row["gap"] is not None:
                    bg[p].append(row["gap"])
                if row["dulling_index"] is not None:
                    bdi[p].append(row["dulling_index"])
        out_rows = []
        for row in pt_periods:
            p = row["period"]
            out_rows.append({
                "period": p,
                "n_eligible_models": row["n_eligible_models"],
                "frontier_models": row["frontier_models"],
                "treatment_eci": round_or_none(row["treatment_eci"]),
                "treatment_ci_90": [round_or_none(quantile(bt[p], 0.05)), round_or_none(quantile(bt[p], 0.95))],
                "control_eci": round_or_none(row["control_eci"]),
                "control_ci_90": [round_or_none(quantile(bc[p], 0.05)), round_or_none(quantile(bc[p], 0.95))],
                "gap": round_or_none(row["gap"]),
                "gap_ci_90": [round_or_none(quantile(bg[p], 0.05)), round_or_none(quantile(bg[p], 0.95))],
                "delta_treatment": round_or_none(row["delta_treatment"]),
                "delta_control": round_or_none(row["delta_control"]),
                "dulling_index": round_or_none(row["dulling_index"], 3),
                "dulling_index_ci_90": (
                    [round_or_none(quantile(bdi[p], 0.05), 3), round_or_none(quantile(bdi[p], 0.95), 3)]
                    if bdi[p] else None
                ),
                "bootstrap_valid_draws": len(bdi[p]) if p != PERIODS[0] else len(bt[p]),
            })
        return out_rows

    pure_rd_list = [b for b in treat_names if b in PURE_RD_BENCHMARKS]
    pure_swe_list = [b for b in treat_names if b in PURE_SWE_BENCHMARKS]
    no_games_ctrl_list = [b for b in ctrl_names if b not in GAMES_CONTROL_BENCHMARKS]

    sub_baskets = {
        "combined": {
            "label": "Combined AI R&D + SWE",
            "description": "All 10 AI R&D & SWE benchmarks vs. 19 General / Math / Reasoning / Planning benchmarks.",
            "treatment_ids": [slugify(b) for b in treat_names],
            "control_ids": [slugify(b) for b in ctrl_names],
            "trajectory": trajectory_out,
        },
        "pure_rd": {
            "label": "Pure AI R&D Only (4)",
            "description": "ML research & autonomy benchmarks only (PostTrainBench, WeirdML, WeirdML v3, METR Time Horizons) vs. 19 General Controls.",
            "treatment_ids": [slugify(b) for b in pure_rd_list],
            "control_ids": [slugify(b) for b in ctrl_names],
            "trajectory": bootstrap_basket_preset(pure_rd_list, ctrl_names, seed + 101),
        },
        "pure_swe": {
            "label": "Pure SWE Only (6)",
            "description": "Software engineering & coding benchmarks only (FrontierSWE, FrontierCode, MirrorCode, GSO-Bench, Terminal Bench, Aider) vs. 19 General Controls.",
            "treatment_ids": [slugify(b) for b in pure_swe_list],
            "control_ids": [slugify(b) for b in ctrl_names],
            "trajectory": bootstrap_basket_preset(pure_swe_list, ctrl_names, seed + 202),
        },
        "no_games": {
            "label": "Math / Science / Reason Control Only",
            "description": "All 10 AI R&D + SWE benchmarks vs. 14 Math, Science & Reasoning controls (excluding Chess, Mystery Game, EBR-bench, Furniture Assembly, SpireClimb).",
            "treatment_ids": [slugify(b) for b in treat_names],
            "control_ids": [slugify(b) for b in no_games_ctrl_list],
            "trajectory": bootstrap_basket_preset(treat_names, no_games_ctrl_list, seed + 303),
        },
    }

    # Per-lab frontier trajectories (within-lab record-setting General ECI models)
    lab_list = ["Anthropic", "OpenAI", "Google DeepMind", "DeepSeek", "Alibaba"]
    per_lab_default: dict[str, Any] = {}
    for org in lab_list:
        org_models = sorted(
            [x for x in point_models if x["org"] == org],
            key=lambda r: (r["date"], r["general_eci"]),
        )
        frontier_seq = []
        best_gen = -1e9
        for x in org_models:
            if x["general_eci"] > best_gen:
                best_gen = x["general_eci"]
                frontier_seq.append({
                    "model": x["model"],
                    "date": x["date"],
                    "period": x["period"],
                    "accessibility": x["accessibility"],
                    "general_eci": round(x["general_eci"], 2),
                    "treatment_eci": round(x["treatment_eci"], 2),
                    "control_eci": round(x["control_eci"], 2),
                    "gap": round(x["gap"], 2),
                    "n_treatment": x["n_treatment"],
                    "n_control": x["n_control"],
                })
        # Compute 2026 H1 -> 2026 H2 within-lab Dulling Index using each period's top model for this lab
        h1_models = [x for x in org_models if x["period"] == "2026 H1"]
        h2_models = [x for x in org_models if x["period"] == "2026 H2"]
        di_26h2 = None
        gap_shift_26 = None
        if h1_models and h2_models:
            top_h1 = max(h1_models, key=lambda r: r["general_eci"])
            top_h2 = max(h2_models, key=lambda r: r["general_eci"])
            dt_lab = top_h2["treatment_eci"] - top_h1["treatment_eci"]
            dc_lab = top_h2["control_eci"] - top_h1["control_eci"]
            if dc_lab > 0.5:
                di_26h2 = round(dt_lab / dc_lab, 3)
            gap_shift_26 = round(top_h2["gap"] - top_h1["gap"], 2)
        per_lab_default[org] = {
            "lab": org,
            "is_open_weight": org in ("DeepSeek", "Alibaba"),
            "n_frontier_releases": len(frontier_seq),
            "latest_model": frontier_seq[-1]["model"] if frontier_seq else None,
            "latest_gap": frontier_seq[-1]["gap"] if frontier_seq else None,
            "dulling_index_2026_h1_to_h2": di_26h2,
            "gap_shift_2026_h1_to_h2": gap_shift_26,
            "frontier_sequence": frontier_seq,
        }

    return {
        "periods": PERIODS,
        "methodology": {
            "non_saturated_range": [MIN_PERF, MAX_PERF],
            "min_benchmarks_per_basket": MIN_BENCHMARKS_PER_BASKET,
            "frontier_aggregation": f"Mean of top-{TOP_K_FRONTIER} models by General ECI per half-year",
            "bootstrap_draws": n_boot,
            "bootstrap_method": "Joint Epoch parameter draws (eci_bootstraps.json) x benchmark resampling with replacement",
            "ci_level": 0.90,
        },
        "benchmarks": benchmark_catalog,
        "rd_trajectory": trajectory_out,
        "sub_baskets": sub_baskets,
        "per_lab": per_lab_default,
        "leave_one_out_2026_h2": loo_results,
        "model_domain_scores": model_audit_rows,
        "interactive_score_matrix": compact_models,
    }


# ---------------------------------------------------------------------------
# Step 4: Real 2026 Positive Control - Epoch Cyber ECI vs. General ECI
# ---------------------------------------------------------------------------

def compute_cyber_positive_control(
    cyber_rows: list[dict[str, Any]],
    gen_eci_map: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """
    Constructs the empirical Cyber ECI positive control from Epoch AI's official
    data/raw/cyber/eci_scores.csv:
      1. Half-year frontier trajectory (2024 H2 – 2026 H2) separating Public API/GA
         vs. Restricted/Withheld cyber frontiers.
      2. Anthropic Q4 2025 – Q3 2026 Case Study documenting the April–June 2026
         Claude Mythos Preview / Mythos 5 holdback vs. public Opus 4.7 / Opus 4.8.
    """
    enriched = []
    for r in cyber_rows:
        if r["date"] < "2024-01-01":
            continue
        g_name = r["general_model_name"] or r["Model"]
        g_info = gen_eci_map.get(g_name)
        acc = r["accessibility"]
        is_restricted = acc in ("Limited access", "Unreleased")
        enriched.append({
            "model": r["Model"],
            "date": r["date"],
            "period": date_to_period(r["date"]),
            "org": r["Organization"],
            "accessibility": acc,
            "is_restricted": is_restricted,
            "cyber_eci": round(r["eci"], 2),
            "cyber_ci_90": [round(r["eci_ci_low"], 2), round(r["eci_ci_high"], 2)],
            "general_eci": round(g_info["eci"], 2) if g_info else None,
            "cyber_minus_general": round(r["eci"] - g_info["eci"], 2) if g_info else None,
        })

    # Half-year trajectories: Public API/Open models vs. All (including Restricted/Withheld)
    period_series = []
    prev_pub_cyb: float | None = None
    prev_pub_gen: float | None = None
    for p in PERIODS:
        sub_pub = [x for x in enriched if x["period"] == p and not x["is_restricted"] and x["general_eci"] is not None]
        sub_all = [x for x in enriched if x["period"] == p]
        if not sub_pub:
            continue
        top_pub_cyb = max(sub_pub, key=lambda x: x["cyber_eci"])
        top_pub_gen = max(sub_pub, key=lambda x: x["general_eci"])
        top_all_cyb = max(sub_all, key=lambda x: x["cyber_eci"])

        d_cyb = (top_pub_cyb["cyber_eci"] - prev_pub_cyb) if prev_pub_cyb is not None else None
        d_gen = (top_pub_gen["general_eci"] - prev_pub_gen) if prev_pub_gen is not None else None
        di = (d_cyb / d_gen) if (d_cyb is not None and d_gen is not None and d_gen > 0.5) else None

        period_series.append({
            "period": p,
            "public_cyber_frontier": top_pub_cyb["cyber_eci"],
            "public_cyber_ci_90": top_pub_cyb["cyber_ci_90"],
            "public_cyber_model": top_pub_cyb["model"],
            "all_including_restricted_cyber_frontier": top_all_cyb["cyber_eci"],
            "all_cyber_model": top_all_cyb["model"],
            "restricted_overhang_pts": round(top_all_cyb["cyber_eci"] - top_pub_cyb["cyber_eci"], 2),
            "public_general_frontier": top_pub_gen["general_eci"],
            "public_general_model": top_pub_gen["model"],
            "dulling_index": round_or_none(di, 3),
        })
        prev_pub_cyb = top_pub_cyb["cyber_eci"]
        prev_pub_gen = top_pub_gen["general_eci"]

    # Anthropic 2025–2026 Positive Control Case Study (Opus 4.5 -> 5.5 + Mythos holdbacks)
    anthropic_case_models = [
        "Claude Opus 4.5",
        "Claude Opus 4.6",
        "Claude Mythos Preview (Early)",
        "Claude Mythos Preview (April)",
        "Claude Opus 4.7",
        "Claude Opus 4.8",
        "Claude Mythos 5",
        "Claude Sonnet 5",
        "Claude Opus 5",
        "Claude Mythos 5.1",
        "Claude Opus 5.5",
    ]
    by_name = {x["model"]: x for x in enriched}
    anthropic_sequence = [by_name[m] for m in anthropic_case_models if m in by_name]

    # Compute exact Q2 2026 holdback metrics (Opus 4.6 -> Opus 4.7 vs Mythos Preview)
    opus46 = by_name.get("Claude Opus 4.6")
    opus47 = by_name.get("Claude Opus 4.7")
    mythos_apr = by_name.get("Claude Mythos Preview (April)")
    holdback_metrics = {}
    if opus46 and opus47 and mythos_apr:
        d_cyb_pub = opus47["cyber_eci"] - opus46["cyber_eci"]
        d_gen_pub = opus47["general_eci"] - opus46["general_eci"]
        holdback_metrics = {
            "opus_4_6_to_4_7_cyber_delta": round(d_cyb_pub, 2),
            "opus_4_6_to_4_7_general_delta": round(d_gen_pub, 2),
            "opus_4_6_to_4_7_dulling_index": round(d_cyb_pub / d_gen_pub, 3) if d_gen_pub > 0 else None,
            "mythos_minus_opus_4_7_cyber_gap": round(mythos_apr["cyber_eci"] - opus47["cyber_eci"], 2),
            "opus_4_6_to_4_7_cg_swing": round(opus47["cyber_minus_general"] - opus46["cyber_minus_general"], 2),
        }

    return {
        "source": "Epoch AI Cyber ECI (https://epoch.ai/data/cyber/eci_scores.csv)",
        "period_trajectory": period_series,
        "anthropic_case_study": anthropic_sequence,
        "holdback_metrics": holdback_metrics,
        "all_models": sorted(enriched, key=lambda x: x["date"]),
    }


# ---------------------------------------------------------------------------
# Main CLI Entrypoint
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Build site/data.json from Epoch ECI CSVs and release_lags.csv.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--bootstrap-draws", type=int, default=DEFAULT_BOOTSTRAP_DRAWS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()

    root: Path = args.repo_root
    raw_dir = root / "data" / "raw"
    eci_dir = raw_dir / "epoch_capabilities_index"
    cyber_dir = raw_dir / "cyber"
    lags_csv = root / "data" / "release_lags.csv"
    out_json = root / "site" / "data.json"

    required_files = [
        eci_dir / "eci_scores.csv",
        eci_dir / "edi_scores.csv",
        eci_dir / "processed_data_for_eci.csv",
        eci_dir / "eci_bootstraps.json",
        cyber_dir / "eci_scores.csv",
        lags_csv,
    ]
    for p in required_files:
        if not p.exists():
            print(f"ERROR: Missing required input file: {p}", file=sys.stderr)
            return 1

    # Load Epoch General ECI
    gen_eci_map: dict[str, dict[str, Any]] = {}
    with (eci_dir / "eci_scores.csv").open("r", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            model_acc = (r.get("Model accessibility") or "").strip()
            gen_eci_map[r["Model"]] = {
                "Model": r["Model"],
                "display_name": r["Display name"],
                "eci": float(r["eci"]),
                "eci_ci_low": float(r["eci_ci_low"]) if r["eci_ci_low"] else None,
                "eci_ci_high": float(r["eci_ci_high"]) if r["eci_ci_high"] else None,
                "date": r["date"],
                "Organization": r["Organization"],
                "Accessibility group": r["Accessibility group"],
                "model_accessibility": model_acc,
                "is_restricted": model_acc in ("Limited access", "Unreleased"),
            }

    # Load Epoch EDI
    edi_map: dict[str, dict[str, Any]] = {}
    with (eci_dir / "edi_scores.csv").open("r", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            edi_map[r["benchmark_name"]] = {
                "edi": float(r["edi"]),
                "slope": float(r["estimated_slope_scaled"]),
                "release_date": r["benchmark_release_date"],
            }

    # Load Processed ECI Observations
    with (eci_dir / "processed_data_for_eci.csv").open("r", newline="", encoding="utf-8") as f:
        proc_rows = list(csv.DictReader(f))

    # Load Epoch Bootstrap Parameter Draws
    with (eci_dir / "eci_bootstraps.json").open("r", encoding="utf-8") as f:
        bootstraps_json = json.load(f)

    # Load Epoch Cyber ECI
    cyber_rows: list[dict[str, Any]] = []
    cyber_eci_map: dict[str, dict[str, Any]] = {}
    with (cyber_dir / "eci_scores.csv").open("r", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            item = {
                "Model": r["Model"],
                "eci": float(r["eci"]),
                "eci_ci_low": float(r["eci_ci_low"]),
                "eci_ci_high": float(r["eci_ci_high"]),
                "general_model_name": r["general_model_name"],
                "date": r["date"],
                "Organization": r["Organization"],
                "accessibility": r["Model accessibility"],
            }
            cyber_rows.append(item)
            cyber_eci_map[r["Model"]] = item

    # Run all 4 analytical modules
    release_lags = load_and_validate_release_lags(lags_csv, gen_eci_map, cyber_eci_map)
    frontier_r0 = compute_frontier_slope_r0(gen_eci_map)
    dulling = compute_dulling_index_pipeline(
        gen_eci_map, edi_map, proc_rows, bootstraps_json,
        n_boot=args.bootstrap_draws, seed=args.seed,
    )
    cyber_ctrl = compute_cyber_positive_control(cyber_rows, gen_eci_map)

    # Restricted / internal disclosure markers plotted above the public frontier on Figure 1
    # (exact Epoch ECI for restricted models in Epoch + scale-aligned AECI for Claude Model 7)
    fable_gen_eci = float(gen_eci_map.get("Claude Fable 5.2", {}).get("eci") or 172.11)
    m7_equiv = round(fable_gen_eci + 6.9, 1)
    latest_pub_eci = float(frontier_r0.get("latest_frontier_eci") or 174.75)

    disclosures: list[dict[str, Any]] = [
        {
            "model": "Claude Model 7 (Internal)",
            "short_label": f"Model 7 (~{m7_equiv:.0f} eq.)",
            "lab": "Anthropic",
            "date": "2026-12-10",
            "t_yr": 2026.9425,
            "eci_equiv": m7_equiv,
            "eci_range": [round(fable_gen_eci + 2.0, 1), round(fable_gen_eci + 13.0, 1)],
            "is_exact_epoch": False,
            "color": "#c2410c",
            "status": "Internal (Pre-release)",
            "source_url": "https://assets.claude.com/5138206ba4bff1f425c849a6198b806a4d962ad5.pdf",
            "note": (
                f"Scale-aligned from Anthropic's Dec 10 Risk Report AECI chart (~6.9 pts above Claude Fable 5.2, "
                f"placing it near ~{m7_equiv:.1f} ECI-equiv with wide global 95% error bars; raw AECI carries a ~7 to 9 pt "
                f"offset vs. public Epoch ECI because it augments Epoch's suite with internal evals)."
            ),
        }
    ]

    # Auto-add any restricted/limited-access 2026+ frontier models scored directly by Epoch (e.g. GPT-Ada)
    lag_by_epoch = {m["epoch_model_name"]: m for m in release_lags["models"] if m.get("epoch_model_name")}
    for rm in sorted(gen_eci_map.values(), key=lambda x: x["date"]):
        if rm.get("is_restricted") and rm["date"] >= "2026-01-01" and rm["eci"] >= (latest_pub_eci - 2.0):
            d_obj = dt.date.fromisoformat(rm["date"])
            t_yr = round(d_obj.year + (d_obj.timetuple().tm_yday - 1) / 365.25, 4)
            lag_match = lag_by_epoch.get(rm["Model"])
            src_url = (
                (lag_match["sources"].get("preview_or_api_date") if lag_match else None)
                or "https://epoch.ai/eci"
            )
            ci_lo = round(rm["eci_ci_low"], 1) if rm.get("eci_ci_low") is not None else round(rm["eci"] - 4.0, 1)
            ci_hi = round(rm["eci_ci_high"], 1) if rm.get("eci_ci_high") is not None else round(rm["eci"] + 4.0, 1)
            lead_pts = rm["eci"] - latest_pub_eci
            disclosures.append({
                "model": f"{rm['Model']} (Voyager)" if rm["Model"] == "GPT-Ada" else f"{rm['Model']} (Restricted)",
                "short_label": f"{rm['Model']} ({rm['eci']:.1f} Voyager)" if rm["Model"] == "GPT-Ada" else f"{rm['Model']} ({rm['eci']:.1f})",
                "lab": rm["Organization"],
                "date": rm["date"],
                "t_yr": t_yr,
                "eci_equiv": round(rm["eci"], 1),
                "eci_range": [ci_lo, ci_hi],
                "is_exact_epoch": True,
                "color": "#1d4ed8",
                "status": "Invite-Only Preview (No GA)",
                "source_url": src_url,
                "note": (
                    f"Exact Epoch ECI ({rm['eci']:.2f}, 90% CI [{ci_lo:.1f}, {ci_hi:.1f}], {lead_pts:+.1f} pts above public "
                    f"{frontier_r0.get('latest_frontier_model')}). Excluded from the public frontier because Epoch classifies it as "
                    f"{rm['model_accessibility']} (OpenAI Voyager invite-only partner preview; no public API or ChatGPT access)."
                ),
            })

    frontier_r0["internal_disclosures"] = disclosures

    # Dynamic Live Watchlist (counts live non-saturated Epoch scores so status flips automatically on refreshes)
    def _count_nonsat(model_name: str, bench_set: set[str]) -> int:
        seen = set()
        for r in proc_rows:
            if r.get("Model") == model_name and r.get("benchmark") in bench_set:
                try:
                    p = float(r.get("performance", ""))
                except ValueError:
                    continue
                if MIN_PERF <= p <= MAX_PERF:
                    seen.add(r["benchmark"])
        return len(seen)

    all_treat_set = set(TREATMENT_BENCHMARKS.keys())
    gpt63_treat_n = _count_nonsat("GPT-6.3 Astra", all_treat_set)
    gpt63_eci = gen_eci_map.get("GPT-6.3 Astra", {}).get("eci")
    gpt_ada_info = gen_eci_map.get("GPT-Ada")
    oa_gap = dulling["per_lab"].get("OpenAI", {}).get("latest_gap")
    m7_lag_row = next((m for m in release_lags["models"] if m["model_id"] == "claude-model-7-2026-12"), None)
    m7_ga = m7_lag_row["dates"]["ga_date"] if m7_lag_row else None
    ada_lag_row = next((m for m in release_lags["models"] if m["model_id"] == "gpt-ada-2026-12"), None)
    ada_ga = ada_lag_row["dates"]["ga_date"] if ada_lag_row else None

    watchlist = []
    if gpt_ada_info:
        ada_lead = gpt_ada_info["eci"] - (gpt63_eci or latest_pub_eci)
        watchlist.append({
            "id": "gpt-ada-voyager",
            "model": "GPT-Ada",
            "lab": "OpenAI",
            "metric_tag": f"#1 Overall ({gpt_ada_info['eci']:.1f} ECI)",
            "status": "resolved" if ada_ga else "watching",
            "status_label": f"GA {ada_ga}" if ada_ga else "Invite-Only · No GA",
            "question": (
                f"Sits {ada_lead:+.1f} pts above public GPT-6.3 Astra behind Voyager despite identical risk ratings."
            ),
            "source_url": "https://deploymentsafety.openai.com/gpt-ada",
        })
    watchlist.extend([
        {
            "id": "gpt-6-3-astra-evals",
            "model": "GPT-6.3 Astra",
            "lab": "OpenAI",
            "metric_tag": f"#1 Public ({gpt63_eci:.1f} ECI)" if gpt63_eci else "Pending ECI",
            "progress_current": gpt63_treat_n,
            "progress_target": 2,
            "status": "resolved" if gpt63_treat_n >= 2 else "watching",
            "status_label": f"{gpt63_treat_n} / 2 Coding/R&D Evals",
            "question": (
                f"Will independent Epoch coding/R&D evals heal OpenAI's {oa_gap:+.1f} residual?"
                if oa_gap is not None else "Will independent Epoch coding/R&D evals match its #1 Public ECI?"
            ),
            "source_url": "https://epoch.ai/eci",
        },
        {
            "id": "claude-model-7-ga",
            "model": "Claude Model 7",
            "lab": "Anthropic",
            "metric_tag": f"~{m7_equiv:.0f} ECI-eq (Int.)",
            "disclosed_date": "2026-12-10",
            "status": "resolved" if m7_ga else "watching",
            "status_label": f"GA {m7_ga}" if m7_ga else "Internal / Pre-release",
            "question": "Crossed 2x AI R&D slope on Dec 10; watching whether a public snapshot ships in early 2027.",
            "source_url": "https://assets.claude.com/5138206ba4bff1f425c849a6198b806a4d962ad5.pdf",
        },
    ])

    # Unified 6-Lab Scoreboard (Day-0 Dulling + 2026 Access Gating + Disclosure + External Post-Launch Drift)
    ext_drift_meta = {
        "Anthropic": {
            "drift_status": "No post-launch drift (78d)",
            "drift_detail": "LiveNerf (Opus 5.5 / Fable 5.2) + MarginLab Claude Code",
            "drift_url": "https://github.com/ninjahawk/livenerf",
        },
        "OpenAI": {
            "drift_status": "Tracked daily (Codex)",
            "drift_detail": "MarginLab SWE-Bench-Pro Codex tracker",
            "drift_url": "https://marginlab.ai/trackers/",
        },
        "Google DeepMind": {
            "drift_status": "No public drift panel yet",
            "drift_detail": "Watched via Epoch Day-0 + Fairwind preview audits",
            "drift_url": "https://epoch.ai/eci",
        },
        "DeepSeek": {
            "drift_status": "Open weights (auditable)",
            "drift_detail": "MIT downloadable weights; draft systemic-risk policy",
            "drift_url": "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214",
        },
        "Alibaba": {
            "drift_status": "Open weights (auditable)",
            "drift_detail": "Qwen4 open-weight control; public checkpoints",
            "drift_url": "https://epoch.ai/eci",
        },
        "MiniMax": {
            "drift_status": "API cyber-attenuated",
            "drift_detail": "M4 open weights withheld; cyber edition restricted",
            "drift_url": "https://www.minimax.io/blog/m4",
        },
    }

    lab_scoreboard = []
    for org in ["Anthropic", "OpenAI", "Google DeepMind", "DeepSeek", "Alibaba", "MiniMax"]:
        lab_models = [m for m in release_lags["models"] if m["lab"] == org]
        n_total_lab = len(lab_models)
        n_eval_dated = sum(1 for m in lab_models if m["dates"]["pre_deploy_eval_date"])
        n_held_2026 = sum(1 for m in lab_models if m["withheld"])
        n_prerel_2026 = sum(1 for m in lab_models if m["accessibility"] == "Internal (Pre-release)")
        n_gated_2026 = sum(
            1 for m in lab_models
            if not m["withheld"]
            and not m["is_open_weight"]
            and not m["is_internal_prerelease"]
            and (m["dates"].get("preview_or_api_date") or "").startswith("2026-")
            and (m["intervals_days"]["preview_to_ga"] or 0) >= 7
        )

        # Latest PUBLIC Epoch General ECI model for this lab (excluding invite-only Limited access previews)
        lab_eci_cands = [
            m for m in gen_eci_map.values()
            if m.get("Organization") == org and m.get("eci") is not None and not m.get("is_restricted")
        ]
        if org == "MiniMax":
            top_gen_model, top_gen_eci = "MiniMax M4 (API)", None
        elif lab_eci_cands:
            best_m = max(lab_eci_cands, key=lambda x: x["eci"])
            top_gen_model, top_gen_eci = best_m["Model"], round(best_m["eci"], 1)
        else:
            top_gen_model, top_gen_eci = None, None

        pl_entry = dulling["per_lab"].get(org)
        if pl_entry and pl_entry.get("frontier_sequence"):
            graded_model = pl_entry["frontier_sequence"][-1]["model"]
            latest_gap = pl_entry.get("latest_gap")
            di_h1_h2 = pl_entry.get("dulling_index_2026_h1_to_h2")
        else:
            graded_model, latest_gap, di_h1_h2 = None, None, None

        lab_scoreboard.append({
            "lab": org,
            "is_open_control": org in ("DeepSeek", "Alibaba"),
            "top_general_model": top_gen_model,
            "top_general_eci": top_gen_eci,
            "graded_model": graded_model,
            "day0_residual": latest_gap,
            "day0_di_2026": di_h1_h2,
            "held_2026": n_held_2026,
            "prerelease_2026": n_prerel_2026,
            "gated_2026": n_gated_2026,
            "eval_disclosed": n_eval_dated,
            "audited_models": n_total_lab,
            **ext_drift_meta[org],
        })

    # Anchor Overhang Simulator Presets to empirical pipeline outputs
    emp_r0 = round(frontier_r0["slope_eci_pts_per_year"], 1)
    med_c2g_2026_mo = release_lags["summary"]["closed_2026"]["cutoff_to_ga"]["median_months"] or 4.7
    last_di_raw = dulling["rd_trajectory"][-1]["dulling_index"]
    headline_di = round(last_di_raw, 2) if last_di_raw is not None else 0.58
    base_eci_latest = float(frontier_r0["latest_frontier_eci"] or 175.08)
    m7_end_est = base_eci_latest + emp_r0 * 2.2 * (2.5 / 12.0) + emp_r0 * 2.2 * (1.35 ** 2 - 1.0) / math.log(1.35)
    overhang_presets = {
        "baseline": {
            "label": "Pre-RSI Baseline",
            "r0": 12.0,
            "s": 1.0,
            "g": 0,
            "L": 1.5,
            "lag_growth": 0.0,
            "dulling_index": 1.00,
            "rationale": (
                "Pre-RSI baseline: 12.0 ECI pts/yr human-driven pace (s = 1.0x, 0%/yr compounding), "
                "fixed 1.5-month release buffer, and Dulling Index = 1.00 (full public parity)."
            ),
        },
        "late2026": {
            "label": f"METR 1.9x (Headline · DI={headline_di:.2f})",
            "r0": emp_r0,
            "s": 1.9,
            "g": 0,
            "L": 2.0,
            "lag_growth": 0.0,
            "dulling_index": headline_di,
            "rationale": (
                f"METR Nov 2026 anchor: reasoning-era pace ({emp_r0} pts/yr), steady 1.9x internal speedup (0%/yr compounding), "
                f"2.0-month internal lead (aligned with METR early-2026 findings and Claude Fable 5.2 eval->GA = 47d), "
                f"and our live 2026 H2 Dulling Index ({headline_di:.2f})."
            ),
        },
        "late2026_upper": {
            "label": f"METR 1.9x (Pure Lag · L={round(med_c2g_2026_mo, 1):.1f}m)",
            "r0": emp_r0,
            "s": 1.9,
            "g": 0,
            "L": round(med_c2g_2026_mo, 1),
            "lag_growth": 0.0,
            "dulling_index": 1.00,
            "rationale": (
                f"Pure calendar-lag upper bound at parity (Dulling Index = 1.00, 0%/yr compounding): uses 2026 closed-frontier median "
                f"cutoff->GA ({med_c2g_2026_mo:.2f} mo). Cutoff->GA includes training pipeline time, so it overstates pure checkpoint holdback."
            ),
        },
        "model7_rsi": {
            "label": "Model 7 RSI (Compounding)",
            "r0": emp_r0,
            "s": 2.2,
            "g": 35,
            "L": 2.5,
            "lag_growth": 1.5,
            "dulling_index": headline_di,
            "rationale": (
                f"Anthropic Dec 10 Model 7 / RSI paper liftoff scenario (default): starts at Anthropic's measured 2.2x post-Oct-2025 pace (2.17x), "
                f"compounds exponentially (+35%/yr, reaching ~4.0x and ~{m7_end_est:.0f} ECI by late 2028), stretches release lag (+1.5 mo/yr "
                f"from 2.5m to 5.5m under heavier vetting/pauses), and applies our live Dulling Index ({headline_di:.2f}). Slide DI to 1.00 to isolate pure compounding + growing lag."
            ),
        },
    }

    updates_log_path = root / "data" / "updates_log.json"
    updates_log: list[dict[str, Any]] = []
    if updates_log_path.exists():
        with updates_log_path.open("r", encoding="utf-8") as f:
            updates_log = json.load(f)

    payload = {
        "meta": {
            "author": "Leonard Engmann",
            "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "pipeline_version": "2.0.0",
            "anchors": bootstraps_json.get("anchors"),
            "input_hashes_sha256_16": {
                p.relative_to(root).as_posix(): sha256_file(p) for p in required_files
            },
        },
        "updates_log": updates_log,
        "watchlist": watchlist,
        "lab_scoreboard": lab_scoreboard,
        "frontier_r0": frontier_r0,
        "overhang_presets": overhang_presets,
        "release_lags": release_lags,
        "dulling_index": dulling,
        "cyber_positive_control": cyber_ctrl,
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    # -----------------------------------------------------------------------
    # Concise Audit Report to stdout
    # -----------------------------------------------------------------------
    print("=" * 78)
    print("LAME DUCK MODELS - REAL DATA PIPELINE AUDIT SUMMARY")
    print("=" * 78)
    print(f"Wrote: {out_json} ({out_json.stat().st_size / 1024:.1f} KB)")
    print(f"Empirical Reasoning-Era ECI Frontier Pace (r0): {frontier_r0['slope_eci_pts_per_year']} pts/yr "
          f"(n={frontier_r0['n_frontier_models']} frontier records; latest={frontier_r0['latest_frontier_model']} @ {frontier_r0['latest_frontier_eci']})")

    print("\n[1] RELEASE-LAG FORENSICS (data/release_lags.csv)")
    s = release_lags["summary"]
    for label, key in [
        ("Closed 2024-2025", "closed_2024_2025"),
        ("Closed 2026     ", "closed_2026"),
        ("Open Controls   ", "open_weight_controls"),
    ]:
        c = s[key]
        e_med = f"{c['eval_to_ga']['median_days']}d" if c['eval_to_ga']['median_days'] is not None else "N/A"
        print(f"  {label} (n={c['n_models']:2d}): "
              f"Cutoff->GA med={c['cutoff_to_ga']['median_days']}d ({c['cutoff_to_ga']['median_months']} mo, n={c['cutoff_to_ga']['n_disclosed']}/{c['n_models']}) | "
              f"Eval->GA med={e_med} (n={c['eval_to_ga']['n_disclosed']}/{c['n_models']})")
    print(f"  Withheld from GA: {s['withheld_models']} | Internal / Pre-release: {s['internal_prerelease_models']} | Explicit nulls: "
          f"cutoff={s['null_audit']['missing_training_cutoff']}, eval={s['null_audit']['missing_pre_deploy_eval_date']}")

    print(f"\n[2] REAL 2024-2026 DULLING INDEX (AI R&D/SWE vs. General Control; B={args.bootstrap_draws}, 90% CI)")
    print(f"  {'Period':8s} | {'n':>2s} | {'Treat ECI [90% CI]':22s} | {'Ctrl ECI [90% CI]':22s} | {'T-C':>6s} | {'Dulling Idx [90% CI]':23s}")
    print("  " + "-" * 96)
    for row in dulling["rd_trajectory"]:
        t_ci = f"[{row['treatment_ci_90'][0]:.1f},{row['treatment_ci_90'][1]:.1f}]" if row["treatment_ci_90"][0] is not None else "[--, --]"
        c_ci = f"[{row['control_ci_90'][0]:.1f},{row['control_ci_90'][1]:.1f}]" if row["control_ci_90"][0] is not None else "[--, --]"
        if row["dulling_index"] is not None:
            di_str = f"{row['dulling_index']:.2f} [{row['dulling_index_ci_90'][0]:.2f},{row['dulling_index_ci_90'][1]:.2f}]"
        else:
            di_str = "  --"
        print(f"  {row['period']:8s} | {row['n_eligible_models']:2d} | "
              f"{row['treatment_eci']:6.2f} {t_ci:15s} | "
              f"{row['control_eci']:6.2f} {c_ci:15s} | "
              f"{row['gap']:+6.2f} | {di_str}")

    print("\n[3] LEAVE-ONE-BENCHMARK-OUT SENSITIVITY (2026 H2 Treatment Basket)")
    for row in dulling["leave_one_out_2026_h2"]:
        if row["basket"] == "treatment":
            print(f"  Drop {row['dropped_benchmark']:22s} -> 2026 H2 DI={row['dulling_index_2026_h2']:.3f}, Gap={row['gap_2026_h2']:+.2f}")

    print("\n[4] 2026 POSITIVE CONTROL - ANTHROPIC CYBER ECI HOLDBACK (Epoch Official Cyber ECI)")
    hm = cyber_ctrl["holdback_metrics"]
    if hm:
        print(f"  Opus 4.6 -> Opus 4.7: ΔCyber={hm['opus_4_6_to_4_7_cyber_delta']:+.2f}, "
              f"ΔGeneral={hm['opus_4_6_to_4_7_general_delta']:+.2f}, "
              f"Local Dulling Index={hm['opus_4_6_to_4_7_dulling_index']:.2f}")
        print(f"  Withheld Mythos Preview (Apr) minus Public Opus 4.7: +{hm['mythos_minus_opus_4_7_cyber_gap']:.2f} Cyber ECI pts")
        print(f"  Public (Cyber - General) swing Opus 4.6 -> 4.7: {hm['opus_4_6_to_4_7_cg_swing']:+.2f} pts")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
