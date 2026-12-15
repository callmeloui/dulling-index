#!/usr/bin/env python3
"""
record_weekly_update.py - Automatically compares previous and newly built
site/data.json snapshots, generates a plain-English weekly update entry
when Epoch AI's analytical data changed, prepends it to data/updates_log.json,
and refreshes updates_log inside site/data.json.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


def analytical_hash(payload: dict[str, Any]) -> str:
    clone = json.loads(json.dumps(payload))
    clone.get("meta", {}).pop("generated_at_utc", None)
    clone.pop("updates_log", None)
    return hashlib.sha256(json.dumps(clone, sort_keys=True).encode("utf-8")).hexdigest()


def build_plain_english_entry(old: dict[str, Any], new: dict[str, Any], date_str: str) -> dict[str, Any]:
    old_di_row = old["dulling_index"]["rd_trajectory"][-1]
    new_di_row = new["dulling_index"]["rd_trajectory"][-1]
    period = new_di_row["period"]

    old_comb = old_di_row["dulling_index"]
    new_comb = new_di_row["dulling_index"]
    old_rd = old["dulling_index"]["sub_baskets"]["pure_rd"]["trajectory"][-1]["dulling_index"]
    new_rd = new["dulling_index"]["sub_baskets"]["pure_rd"]["trajectory"][-1]["dulling_index"]
    old_swe = old["dulling_index"]["sub_baskets"]["pure_swe"]["trajectory"][-1]["dulling_index"]
    new_swe = new["dulling_index"]["sub_baskets"]["pure_swe"]["trajectory"][-1]["dulling_index"]
    new_gap = new_di_row["gap"]

    old_m = {m["model"]: m for m in old["dulling_index"]["interactive_score_matrix"]}
    new_m = {m["model"]: m for m in new["dulling_index"]["interactive_score_matrix"]}
    added_models = sorted(set(new_m) - set(old_m))

    swe_ids = set(new["dulling_index"]["sub_baskets"]["pure_swe"]["treatment_ids"])
    rd_ids = set(new["dulling_index"]["sub_baskets"]["pure_rd"]["treatment_ids"])
    treat_ids = swe_ids | rd_ids

    new_treat_scores: list[str] = []
    for name, m in sorted(new_m.items()):
        if (m.get("date") or "") < "2026-09-01":
            continue
        prev_scores = old_m.get(name, {}).get("scores", {})
        curr_scores = m.get("scores", {})
        added_t = sorted((set(curr_scores) - set(prev_scores)) & treat_ids)
        if added_t:
            new_treat_scores.append(f"{name} ({', '.join(added_t)})")

    old_pl = {k: v.get("latest_gap") for k, v in old["dulling_index"]["per_lab"].items()}
    new_pl = {k: v.get("latest_gap") for k, v in new["dulling_index"]["per_lab"].items()}

    delta_comb = new_comb - old_comb
    delta_swe = new_swe - old_swe

    if abs(delta_comb) < 0.03 and not new_treat_scores:
        badge = "Scores Steady · Waiting on New Coding Evals"
        headline = (
            f"Automated Epoch refresh ({date_str}): {len(added_models)} new model(s) added; "
            f"headline Dulling Index held steady ({old_comb:.2f} to {new_comb:.2f})."
        )
    elif delta_comb >= 0.05:
        badge = "Gap Narrowing · Public Scores Rebounding"
        headline = (
            f"Automated Epoch refresh ({date_str}): public coding and R&D scores recovered, "
            f"lifting the Dulling Index from {old_comb:.2f} to {new_comb:.2f}."
        )
    elif delta_comb <= -0.05:
        badge = "Gap Widening · Public Coding Lag Deepened"
        headline = (
            f"Automated Epoch refresh ({date_str}): the public coding/R&D lag deepened, "
            f"moving the Dulling Index from {old_comb:.2f} to {new_comb:.2f}."
        )
    else:
        badge = "Weekly Refresh · Fresh Epoch Scores"
        headline = (
            f"Automated Epoch refresh ({date_str}): combined Dulling Index moved from "
            f"{old_comb:.2f} to {new_comb:.2f} (Pure AI R&D {new_rd:.2f}, Pure SWE {new_swe:.2f})."
        )

    bullets: list[str] = []
    if added_models:
        preview = ", ".join(added_models[:6])
        more = f" (+{len(added_models) - 6} more)" if len(added_models) > 6 else ""
        bullets.append(f"New models added to Epoch AI's index ({len(added_models)}): {preview}{more}.")
    else:
        bullets.append("Epoch AI updated scores and refit its capability curve across existing models.")

    if new_treat_scores:
        preview = "; ".join(new_treat_scores[:5])
        bullets.append(f"New coding or AI R&D test scores landed for recent models: {preview}.")
    else:
        bullets.append(
            "No new external coding or AI R&D test scores landed yet for late-2026 flagship models, "
            "so changes this week reflect Epoch recalibrating its overall scale."
        )

    bullets.append(
        f"Index movement ({period}): Combined {old_comb:.2f} to {new_comb:.2f}, "
        f"Pure AI R&D {old_rd:.2f} to {new_rd:.2f}, Pure SWE {old_swe:.2f} to {new_swe:.2f}."
    )

    lab_movers = []
    for lab, val in new_pl.items():
        if val is not None:
            prev_val = old_pl.get(lab)
            if prev_val is not None and abs(val - prev_val) >= 0.35:
                lab_movers.append(f"{lab} ({prev_val:+.1f} to {val:+.1f})")
    if lab_movers:
        bullets.append("Biggest per-lab shifts (coding/R&D minus general score): " + ", ".join(lab_movers) + ".")
    else:
        lab_snap = ", ".join(f"{k} {v:+.1f}" for k, v in new_pl.items() if v is not None)
        bullets.append(f"Per-lab coding/R&D balance stayed steady: {lab_snap}.")

    if new_rd >= 0.85 and new_swe < 0.70:
        if abs(delta_comb) < 0.03 and not new_treat_scores:
            meaning = (
                f"In plain English: nothing major changed this week. Public AI research models are still improving at a normal pace ({new_rd:.2f}), "
                f"while coding ({new_swe:.2f}) still looks weak largely because independent tests have not caught up to the newest releases yet. "
                "Watch future Monday updates for fresh coding evals on the latest frontier models."
            )
        elif delta_comb >= 0.03:
            meaning = (
                f"In plain English: public coding and R&D scores moved closer to normal this week (combined index rose from {old_comb:.2f} to {new_comb:.2f}). "
                f"Pure AI research stays healthy ({new_rd:.2f}), while software coding ({new_swe:.2f}) is rebounding as more evaluation data lands."
            )
        elif delta_comb <= -0.03:
            meaning = (
                f"In plain English: the public coding gap widened slightly this week (combined index moved from {old_comb:.2f} to {new_comb:.2f}). "
                f"Pure AI research remains near normal ({new_rd:.2f}), while software engineering ({new_swe:.2f}) fell further behind general math and reasoning gains."
            )
        else:
            meaning = (
                f"In plain English: fresh coding or R&D test scores arrived this week. Pure AI research remains near normal pace ({new_rd:.2f}), "
                f"while software engineering sits at {new_swe:.2f} ({'rebounding' if delta_swe > 0.03 else 'still lagging'}). "
                "Keeping an eye on per-lab curves shows whether individual labs are recovering or falling further behind general reasoning."
            )
    elif new_comb >= 0.80:
        meaning = (
            f"In plain English: with the combined index back at {new_comb:.2f} (above the 0.80 alert line), public coding and AI research models "
            "are keeping pace with general reasoning again. That points toward earlier weakness being temporary evaluation lag rather than persistent throttling."
        )
    else:
        meaning = (
            f"In plain English: both coding ({new_swe:.2f}) and AI research ({new_rd:.2f}) are now trailing general reasoning gains (combined {new_comb:.2f}). "
            "That is a stronger warning sign that public models may be shipping weaker on high-leverage technical domains."
        )

    return {
        "date": date_str,
        "type": "weekly_refresh",
        "status_badge": badge,
        "headline": headline,
        "metrics_snapshot": {
            "combined_di": round(new_comb, 3),
            "pure_rd_di": round(new_rd, 3),
            "pure_swe_di": round(new_swe, 3),
            "combined_gap": round(new_gap, 2),
            "withheld_models": new["release_lags"]["summary"]["withheld_models"],
            "internal_prerelease_models": new["release_lags"]["summary"].get("internal_prerelease_models", 0),
            "total_lag_models": new["release_lags"]["summary"]["total_models"],
            "per_lab": {k: round(v, 2) for k, v in new_pl.items() if v is not None},
        },
        "what_changed": bullets,
        "what_it_means": meaning,
    }


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit("Usage: record_weekly_update.py <prev_data.json> <new_data.json> <updates_log.json>")

    prev_path = Path(sys.argv[1])
    new_path = Path(sys.argv[2])
    log_path = Path(sys.argv[3])

    if not prev_path.exists() or not new_path.exists():
        print("record_weekly_update: missing prev or new data.json; skipping.")
        return

    old_data = json.loads(prev_path.read_text(encoding="utf-8"))
    new_data = json.loads(new_path.read_text(encoding="utf-8"))

    if analytical_hash(old_data) == analytical_hash(new_data):
        print("record_weekly_update: no analytical change; updates_log.json unchanged.")
        return

    log: list[dict[str, Any]] = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    if log and log[0].get("date") == today:
        print(f"record_weekly_update: entry for {today} already exists; refreshing metrics_snapshot only.")
        new_di_row = new_data["dulling_index"]["rd_trajectory"][-1]
        log[0]["metrics_snapshot"] = {
            "combined_di": round(new_di_row["dulling_index"], 3),
            "pure_rd_di": round(new_data["dulling_index"]["sub_baskets"]["pure_rd"]["trajectory"][-1]["dulling_index"], 3),
            "pure_swe_di": round(new_data["dulling_index"]["sub_baskets"]["pure_swe"]["trajectory"][-1]["dulling_index"], 3),
            "combined_gap": round(new_di_row["gap"], 2),
            "withheld_models": new_data["release_lags"]["summary"]["withheld_models"],
            "internal_prerelease_models": new_data["release_lags"]["summary"].get("internal_prerelease_models", 0),
            "total_lag_models": new_data["release_lags"]["summary"]["total_models"],
            "per_lab": {
                k: round(v["latest_gap"], 2)
                for k, v in new_data["dulling_index"]["per_lab"].items()
                if v.get("latest_gap") is not None
            },
        }
    else:
        entry = build_plain_english_entry(old_data, new_data, today)
        log.insert(0, entry)
        print(f"record_weekly_update: prepended new plain-English update entry for {today}.")

    log_path.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    new_data["updates_log"] = log
    new_path.write_text(json.dumps(new_data, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
