#!/usr/bin/env python3
"""
build_brief_pdf.py - Generates a crisp 5-page public research brief PDF
for Lame Duck Models directly from site/data.json using inline vector SVGs
and headless Google Chrome.

Usage:
    python3 paper/build_brief_pdf.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import subprocess
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "site" / "data.json"
OUT_HTML = ROOT / "paper" / "brief.html"
OUT_PDF_SITE = ROOT / "site" / "paper.pdf"
OUT_PDF_PAPER = ROOT / "paper" / "lame_duck_models_brief.pdf"


def esc(s: Any) -> str:
    return html.escape(str(s if s is not None else ""))


def parse_date_num(date_str: str) -> float:
    return dt.date.fromisoformat(date_str).toordinal()


def eval_internal_curve(tau_yr: float, base_eci: float, r0: float, s0: float, g_frac: float, l0_yr: float) -> float:
    i0 = base_eci + r0 * s0 * l0_yr
    if tau_yr <= 0.0 or g_frac <= 1e-6:
        return i0 + r0 * s0 * tau_yr
    return i0 + r0 * s0 * (math.pow(1.0 + g_frac, tau_yr) - 1.0) / math.log(1.0 + g_frac)


def sim_overhang_preset(p: dict[str, Any], base_eci: float, months: int = 24) -> list[dict[str, float]]:
    r0 = float(p["r0"])
    s0 = float(p["s"])
    g_frac = float(p.get("g", 0.0)) / 100.0
    l0 = float(p["L"])
    lag_growth = float(p.get("lag_growth", 0.0))
    di = float(p.get("dulling_index", 1.0))
    l0_yr = l0 / 12.0
    pts: list[dict[str, float]] = []
    for m in range(months + 1):
        t = m / 12.0
        lag_mo = l0 + lag_growth * t
        tau = t - lag_mo / 12.0
        i_eci = eval_internal_curve(t, base_eci, r0, s0, g_frac, l0_yr)
        lagged = eval_internal_curve(tau, base_eci, r0, s0, g_frac, l0_yr)
        p_eci = min(i_eci, base_eci + di * (lagged - base_eci))
        s_at_t = s0 * math.pow(1.0 + g_frac, t)
        pts.append({
            "m": float(m),
            "t": t,
            "internal": i_eci,
            "public": p_eci,
            "gap": i_eci - p_eci,
            "s": s_at_t,
            "lag_mo": lag_mo,
        })
    return pts


# ---------------------------------------------------------------------------
# Vector SVG Generators (Directly from site/data.json)
# ---------------------------------------------------------------------------

def svg_figure1_overhang(data: dict[str, Any]) -> str:
    base_eci = float(data["frontier_r0"]["latest_frontier_eci"])
    hist_pts = [p for p in data["frontier_r0"].get("frontier_points", []) if float(p["t_yr"]) >= 2024.65]
    presets = data["overhang_presets"]
    p_head = presets["late2026"]
    p_m7 = presets["model7_rsi"]
    p_base = presets["baseline"]

    s_head = sim_overhang_preset(p_head, base_eci)
    s_m7 = sim_overhang_preset(p_m7, base_eci)
    s_base = sim_overhang_preset(p_base, base_eci)

    w, h = 680, 190
    ml, mr, mt, mb = 38, 166, 16, 24
    iw, ih = w - ml - mr, h - mt - mb

    t0_yr = 2026.95
    min_x, max_x = 2024.65, t0_yr + 2.0
    min_y = 125.0
    raw_max_y = max(s_m7[-1]["internal"], s_head[-1]["internal"], 290.0)
    max_y = max(315.0, math.ceil((raw_max_y + 12.0) / 20.0) * 20.0)

    xyr = lambda yr: ml + ((yr - min_x) / (max_x - min_x)) * iw
    ys = lambda v: mt + ih - ((v - min_y) / (max_y - min_y)) * ih
    x_today = xyr(t0_yr)
    x_end = xyr(max_x)

    def path_of(series, key):
        return " ".join(
            f"{'M' if k == 0 else 'L'} {xyr(t0_yr + pt['t']):.1f} {ys(pt[key]):.1f}"
            for k, pt in enumerate(series)
        )

    hist_coords = [(xyr(float(p["t_yr"])), ys(float(p["eci"]))) for p in hist_pts]
    hist_line_pts = hist_coords + [(x_today, ys(base_eci))] if hist_coords else []
    hist_path = " ".join(f"{'M' if k == 0 else 'L'} {x:.1f} {y:.1f}" for k, (x, y) in enumerate(hist_line_pts))

    area_top = " ".join(f"{xyr(t0_yr + pt['t']):.1f},{ys(pt['internal']):.1f}" for pt in s_m7)
    area_bot = " ".join(f"{xyr(t0_yr + pt['t']):.1f},{ys(pt['public']):.1f}" for pt in reversed(s_m7))

    end_m7_int = s_m7[-1]["internal"]
    end_m7_pub = s_m7[-1]["public"]
    end_head_int = s_head[-1]["internal"]
    end_head_pub = s_head[-1]["public"]
    end_base_pub = s_base[-1]["public"]

    y_ticks = [140, 180, 220, 260, 300]
    x_ticks = [(2025.0, "Jan 25"), (2026.0, "Jan 26"), (t0_yr, "Dec 26"), (t0_yr + 1.0, "Dec 27"), (t0_yr + 2.0, "Dec 28")]

    # Clean non-overlapping right-side label Y positions with leader lines
    lbl_y_m7_int = max(mt + 16.0, ys(end_m7_int))
    lbl_y_hd_int = max(lbl_y_m7_int + 28.0, ys(end_head_int))
    lbl_y_m7_pub = max(lbl_y_hd_int + 27.0, ys(end_m7_pub) + 4.0)
    lbl_y_hd_pub = max(lbl_y_m7_pub + 27.0, ys(end_head_pub) + 22.0)

    parts = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{ml}" y="{mt}" width="{x_today - ml:.1f}" height="{ih}" fill="#f8fafc"/>',
        f'<text x="{(ml + x_today) / 2:.1f}" y="{mt - 4}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.2" fill="#64748b">OBSERVED EPOCH FRONTIER</text>',
        f'<text x="{(x_today + x_end) / 2:.1f}" y="{mt - 4}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.2" fill="#0f766e">24-MONTH PROJECTION (LINEAR vs COMPOUNDING RSI)</text>',
        *[
            f'<line x1="{ml}" y1="{ys(y):.1f}" x2="{x_end:.1f}" y2="{ys(y):.1f}" stroke="#e5e7eb" stroke-dasharray="2,3" stroke-width="0.8"/>'
            f'<text x="{ml - 5}" y="{ys(y) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="8.0" fill="#6b7280">{y}</text>'
            for y in y_ticks
        ],
        f'<line x1="{x_today:.1f}" y1="{ys(300):.1f}" x2="{x_end:.1f}" y2="{ys(300):.1f}" stroke="#c2410c" stroke-width="0.95" stroke-dasharray="3,2.5" stroke-opacity="0.65"/>',
        f'<text x="{x_today + 5:.1f}" y="{ys(300) - 3.5:.1f}" font-family="Liberation Mono, monospace" font-size="7.2" fill="#c2410c">Anthropic Dec 10 RSI Paper ~300 Zone</text>',
        f'<line x1="{x_today:.1f}" y1="{mt}" x2="{x_today:.1f}" y2="{mt + ih}" stroke="#94a3b8" stroke-width="1.05" stroke-dasharray="3,2.5"/>',
        f'<line x1="{ml}" y1="{mt + ih}" x2="{x_end:.1f}" y2="{mt + ih}" stroke="#cbd5e1" stroke-width="1"/>',
        *[
            f'<text x="{xyr(yr):.1f}" y="{mt + ih + 13}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="8.0" font-weight="{"700" if yr == t0_yr else "400"}" fill="{"#111827" if yr == t0_yr else "#6b7280"}">{lbl}</text>'
            for yr, lbl in x_ticks
        ],
        # Observed historical frontier
        f'<path d="{hist_path}" fill="none" stroke="#64748b" stroke-width="1.65"/>' if hist_path else "",
        *[
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.2" fill="#475569" stroke="#ffffff" stroke-width="0.6"/>'
            for cx, cy in hist_coords
        ],
        # Restricted / internal disclosure markers (Claude Model 7 + GPT-Ada Voyager)
        *[
            f'<line x1="{xyr(float(d["t_yr"])):.1f}" y1="{ys(float(d["eci_range"][1])):.1f}" x2="{xyr(float(d["t_yr"])):.1f}" y2="{ys(float(d["eci_range"][0])):.1f}" stroke="{d.get("color", "#c2410c")}" stroke-width="1.0" stroke-opacity="0.65"/>'
            f'<polygon points="{xyr(float(d["t_yr"])):.1f},{ys(float(d["eci_equiv"])) - 3.8:.1f} {xyr(float(d["t_yr"])) + 3.8:.1f},{ys(float(d["eci_equiv"])):.1f} {xyr(float(d["t_yr"])):.1f},{ys(float(d["eci_equiv"])) + 3.8:.1f} {xyr(float(d["t_yr"])) - 3.8:.1f},{ys(float(d["eci_equiv"])):.1f}" fill="{"#eff6ff" if d.get("is_exact_epoch") else "#fff7ed"}" stroke="{d.get("color", "#c2410c")}" stroke-width="1.3"/>'
            f'<text x="{xyr(float(d["t_yr"])) - 7.0:.1f}" y="{ys(float(d["eci_equiv"])) - (13.5 if i == 0 and len(data["frontier_r0"].get("internal_disclosures", [])) > 1 else 2.5):.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="6.7" font-weight="700" fill="{d.get("color", "#c2410c")}">{esc(d.get("short_label", d["model"]))}</text>'
            for i, d in enumerate(data["frontier_r0"].get("internal_disclosures", []))
        ],
        # Compounding RSI overhang band & curves
        f'<polygon points="{area_top} {area_bot}" fill="#c2410c" fill-opacity="0.10"/>',
        f'<path d="{path_of(s_base, "public")}" fill="none" stroke="#9ca3af" stroke-width="1.2" stroke-dasharray="2,2.5"/>',
        f'<text x="{x_end - 4:.1f}" y="{ys(end_base_pub) + 11.5:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.1" fill="#6b7280">Pre-RSI 1.0x ({end_base_pub:.0f})</text>',
        f'<path d="{path_of(s_head, "public")}" fill="none" stroke="#334155" stroke-width="1.65" stroke-dasharray="4,2.5"/>',
        f'<path d="{path_of(s_m7, "public")}" fill="none" stroke="#c2410c" stroke-width="2.0"/>',
        f'<path d="{path_of(s_head, "internal")}" fill="none" stroke="#0f766e" stroke-width="1.65" stroke-dasharray="4,2.5"/>',
        f'<path d="{path_of(s_m7, "internal")}" fill="none" stroke="#0f766e" stroke-width="2.35"/>',
        # End dots
        f'<circle cx="{x_end:.1f}" cy="{ys(end_m7_int):.1f}" r="3.1" fill="#0f766e"/>',
        f'<circle cx="{x_end:.1f}" cy="{ys(end_head_int):.1f}" r="2.7" fill="#0f766e"/>',
        f'<circle cx="{x_end:.1f}" cy="{ys(end_m7_pub):.1f}" r="3.1" fill="#c2410c"/>',
        f'<circle cx="{x_end:.1f}" cy="{ys(end_head_pub):.1f}" r="2.7" fill="#334155"/>',
        # Subtle leader lines to cleanly spaced right-margin callouts
        f'<line x1="{x_end + 3:.1f}" y1="{ys(end_m7_int):.1f}" x2="{x_end + 9:.1f}" y2="{lbl_y_m7_int:.1f}" stroke="#0f766e" stroke-width="0.8"/>',
        f'<line x1="{x_end + 3:.1f}" y1="{ys(end_head_int):.1f}" x2="{x_end + 9:.1f}" y2="{lbl_y_hd_int:.1f}" stroke="#0f766e" stroke-width="0.8" stroke-dasharray="2,2"/>',
        f'<line x1="{x_end + 3:.1f}" y1="{ys(end_m7_pub):.1f}" x2="{x_end + 9:.1f}" y2="{lbl_y_m7_pub:.1f}" stroke="#c2410c" stroke-width="0.8"/>',
        f'<line x1="{x_end + 3:.1f}" y1="{ys(end_head_pub):.1f}" x2="{x_end + 9:.1f}" y2="{lbl_y_hd_pub:.1f}" stroke="#334155" stroke-width="0.8" stroke-dasharray="2,2"/>',
        # Right-margin labels
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_m7_int - 1:.1f}" font-family="Liberation Sans, sans-serif" font-size="8.2" font-weight="700" fill="#0f766e">Model 7 Internal ({p_m7["s"]:.1f}x to {s_m7[-1]["s"]:.1f}x)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_m7_int + 8.5:.1f}" font-family="Liberation Mono, monospace" font-size="7.4" fill="#0f766e">ECI {end_m7_int:.0f} (+{int(p_m7["g"])}%/yr Exp)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_hd_int - 1:.1f}" font-family="Liberation Sans, sans-serif" font-size="8.0" font-weight="700" fill="#0f766e">METR 1.9x Internal (Linear)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_hd_int + 8.5:.1f}" font-family="Liberation Mono, monospace" font-size="7.4" fill="#4b5563">ECI {end_head_int:.0f} (0%/yr)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_m7_pub - 1:.1f}" font-family="Liberation Sans, sans-serif" font-size="8.0" font-weight="700" fill="#c2410c">Model 7 Public (L {p_m7["L"]:.1f} to {s_m7[-1]["lag_mo"]:.1f}m)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_m7_pub + 8.5:.1f}" font-family="Liberation Mono, monospace" font-size="7.4" fill="#c2410c">Overhang +{s_m7[-1]["gap"]:.1f} pts (DI={p_m7["dulling_index"]:.2f})</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_hd_pub - 1:.1f}" font-family="Liberation Sans, sans-serif" font-size="8.0" font-weight="700" fill="#334155">METR 1.9x Public (L={p_head["L"]:.1f}m)</text>',
        f'<text x="{x_end + 12:.1f}" y="{lbl_y_hd_pub + 8.5:.1f}" font-family="Liberation Mono, monospace" font-size="7.4" fill="#4b5563">Overhang +{s_head[-1]["gap"]:.1f} pts (DI={p_head["dulling_index"]:.2f})</text>',
        f'<text x="10" y="{mt + ih / 2:.1f}" text-anchor="middle" transform="rotate(-90 10 {mt + ih / 2:.1f})" font-family="Liberation Mono, monospace" font-size="8.0" fill="#6b7280">ECI Score</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def svg_figure2_dulling_dual(data: dict[str, Any]) -> str:
    traj = data["dulling_index"]["rd_trajectory"]
    idx_series = [d for d in traj if d["dulling_index"] is not None]

    w, h = 330, 166
    ml, mr, mt, mb = 32, 22, 12, 24
    iw, ih = w - ml - mr, h - mt - mb

    xs = lambda i: ml + (i / max(1, len(traj) - 1)) * iw
    min_y, max_y = 120.0, 180.0
    ys = lambda v: mt + ih - ((v - min_y) / (max_y - min_y)) * ih

    def band(key):
        pts = [(i, d[key]) for i, d in enumerate(traj) if d.get(key) and d[key][0] is not None]
        top = " ".join(f"{xs(i):.1f},{ys(ci[1]):.1f}" for i, ci in pts)
        bot = " ".join(f"{xs(i):.1f},{ys(ci[0]):.1f}" for i, ci in reversed(pts))
        return f"{top} {bot}"

    p_treat = " ".join(f"{'M' if i == 0 else 'L'} {xs(i):.1f} {ys(d['treatment_eci']):.1f}" for i, d in enumerate(traj))
    p_ctrl = " ".join(f"{'M' if i == 0 else 'L'} {xs(i):.1f} {ys(d['control_eci']):.1f}" for i, d in enumerate(traj))

    left_svg = "\n".join([
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        *[
            f'<line x1="{ml}" y1="{ys(y):.1f}" x2="{w - mr}" y2="{ys(y):.1f}" stroke="#e5e7eb" stroke-dasharray="2,3" stroke-width="0.8"/>'
            f'<text x="{ml - 5}" y="{ys(y) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="8" fill="#6b7280">{y}</text>'
            for y in [120, 135, 150, 165, 180]
        ],
        f'<line x1="{ml}" y1="{mt + ih}" x2="{w - mr}" y2="{mt + ih}" stroke="#cbd5e1"/>',
        *[
            f'<text x="{xs(i):.1f}" y="{mt + ih + 13}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.8" fill="#6b7280">{d["period"].replace("20", "\'")}</text>'
            for i, d in enumerate(traj)
        ],
        f'<polygon points="{band("control_ci_90")}" fill="#334155" fill-opacity="0.12"/>',
        f'<polygon points="{band("treatment_ci_90")}" fill="#0f766e" fill-opacity="0.15"/>',
        f'<path d="{p_ctrl}" fill="none" stroke="#334155" stroke-width="1.8"/>',
        f'<path d="{p_treat}" fill="none" stroke="#0f766e" stroke-width="2.1"/>',
        *[
            f'<circle cx="{xs(i):.1f}" cy="{ys(d["control_eci"]):.1f}" r="2.6" fill="#334155"/>'
            f'<circle cx="{xs(i):.1f}" cy="{ys(d["treatment_eci"]):.1f}" r="3.0" fill="#0f766e" stroke="#fff" stroke-width="0.9"/>'
            for i, d in enumerate(traj)
        ],
        f'<text x="{xs(len(traj) - 1) - 6:.1f}" y="{ys(traj[-1]["control_eci"]) - 6:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.8" font-weight="700" fill="#334155" paint-order="stroke" stroke="#fff" stroke-width="3">Ctrl {traj[-1]["control_eci"]:.1f}</text>',
        f'<text x="{xs(len(traj) - 1) - 6:.1f}" y="{ys(traj[-1]["treatment_eci"]) + 13:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.8" font-weight="700" fill="#0f766e" paint-order="stroke" stroke="#fff" stroke-width="3">Treat {traj[-1]["treatment_eci"]:.1f}</text>',
        "</svg>",
    ])

    xi = lambda i: ml + (i / max(1, len(idx_series) - 1)) * iw
    min_r, max_r = 0.0, 1.9
    clamp = lambda v: max(min_r, min(max_r, v))
    yi = lambda v: mt + ih - ((clamp(v) - min_r) / (max_r - min_r)) * ih

    di_path = " ".join(f"{'M' if i == 0 else 'L'} {xi(i):.1f} {yi(d['dulling_index']):.1f}" for i, d in enumerate(idx_series))
    b_top = " ".join(f"{xi(i):.1f},{yi(d['dulling_index_ci_90'][1]):.1f}" for i, d in enumerate(idx_series))
    b_bot = " ".join(f"{xi(i):.1f},{yi(d['dulling_index_ci_90'][0]):.1f}" for i, d in reversed(list(enumerate(idx_series))))

    whiskers, dots = [], []
    for i, d in enumerate(idx_series):
        cx = xi(i)
        lo, hi = d["dulling_index_ci_90"]
        is_alert = d["dulling_index"] < 0.8
        col = "#c2410c" if is_alert else "#0f766e"
        whiskers.append(
            f'<line x1="{cx:.1f}" y1="{yi(lo):.1f}" x2="{cx:.1f}" y2="{yi(hi):.1f}" stroke="{col}" stroke-width="1.25" stroke-opacity="0.72"/>'
            f'<line x1="{cx - 3.2:.1f}" y1="{yi(lo):.1f}" x2="{cx + 3.2:.1f}" y2="{yi(lo):.1f}" stroke="{col}" stroke-width="1.15" stroke-opacity="0.72"/>'
            f'<line x1="{cx - 3.2:.1f}" y1="{yi(hi):.1f}" x2="{cx + 3.2:.1f}" y2="{yi(hi):.1f}" stroke="{col}" stroke-width="1.15" stroke-opacity="0.72"/>'
        )
        dx = -13 if i == len(idx_series) - 1 else 13
        dots.append(
            f'<circle cx="{cx:.1f}" cy="{yi(d["dulling_index"]):.1f}" r="3.8" fill="{col}" stroke="#fff" stroke-width="1.1"/>'
            f'<text x="{cx + dx:.1f}" y="{yi(d["dulling_index"]) - 5:.1f}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="8.4" font-weight="700" fill="{col}" paint-order="stroke" stroke="#fff" stroke-width="3">{d["dulling_index"]:.2f}</text>'
        )

    right_svg = "\n".join([
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{ml}" y="{yi(0.8):.1f}" width="{iw}" height="{yi(0.0) - yi(0.8):.1f}" fill="#c2410c" fill-opacity="0.07"/>',
        *[
            f'<line x1="{ml}" y1="{yi(r):.1f}" x2="{w - mr}" y2="{yi(r):.1f}" stroke="{"#334155" if r == 1.0 else "#c2410c" if r == 0.8 else "#e5e7eb"}" stroke-dasharray="{"4,3" if r == 1.0 else "3,2" if r == 0.8 else "2,3"}" stroke-width="{1.05 if r in (0.8, 1.0) else 0.75}"/>'
            f'<text x="{ml - 5}" y="{yi(r) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="8" fill="{"#c2410c" if r == 0.8 else "#6b7280"}">{r:.1f}</text>'
            for r in [0.0, 0.4, 0.8, 1.0, 1.4, 1.8]
        ],
        f'<line x1="{ml}" y1="{mt + ih}" x2="{w - mr}" y2="{mt + ih}" stroke="#cbd5e1"/>',
        *[
            f'<text x="{xi(i):.1f}" y="{mt + ih + 13}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.8" fill="#6b7280">{d["period"].replace("20", "\'")}</text>'
            for i, d in enumerate(idx_series)
        ],
        f'<polygon points="{b_top} {b_bot}" fill="#111827" fill-opacity="0.07"/>',
        *whiskers,
        f'<path d="{di_path}" fill="none" stroke="#111827" stroke-width="1.9"/>',
        *dots,
        "</svg>",
    ])

    return f"""
    <div class="dual-chart">
      <div class="chart-box">
        <div class="chart-head">
          <span>A. Top-3 Frontier Domain ECI (90% CI)</span>
          <span class="legend"><i class="sw teal"></i>R&amp;D/SWE <i class="sw slate"></i>Ctrl</span>
        </div>
        {left_svg}
      </div>
      <div class="chart-box">
        <div class="chart-head">
          <span>B. Dulling Index (Delta T / Delta C)</span>
          <span class="legend">1.0 Parity · <span class="rust">&lt;0.80 Alert</span></span>
        </div>
        {right_svg}
      </div>
    </div>
    """


def svg_figure3_per_lab(data: dict[str, Any]) -> str:
    per_lab = data["dulling_index"]["per_lab"]
    labs = [
        ("Anthropic", "Anthropic", "#0f766e", False),
        ("OpenAI", "OpenAI", "#1d4ed8", False),
        ("Google DeepMind", "DeepMind", "#b45309", False),
        ("DeepSeek", "DeepSeek", "#7c3aed", True),
        ("Alibaba", "Alibaba", "#475569", True),
    ]

    w, h = 348, 178
    ml, mr, mt, mb = 30, 82, 12, 24
    iw, ih = w - ml - mr, h - mt - mb

    min_d = parse_date_num("2024-05-01")
    max_d = parse_date_num("2026-12-20")
    xd = lambda ds: ml + ((max(min_d, min(max_d, parse_date_num(ds))) - min_d) / (max_d - min_d)) * iw
    min_g, max_g = -10.0, 10.0
    yg = lambda v: mt + ih - ((v - min_g) / (max_g - min_g)) * ih

    end_labels, paths_svg = [], []
    for org, short, col, is_open in labs:
        seq = per_lab[org]["frontier_sequence"]
        if not seq:
            continue
        p = " ".join(f"{'M' if i == 0 else 'L'} {xd(x['date']):.1f} {yg(x['gap']):.1f}" for i, x in enumerate(seq))
        dash = ' stroke-dasharray="4,2.5"' if is_open else ""
        paths_svg.append(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="{1.6 if is_open else 1.9}"{dash}/>')
        for i, x in enumerate(seq):
            fill = "#ffffff" if is_open else col
            stroke = col if is_open else "#ffffff"
            sw = 1.5 if is_open else 0.85
            r = 3.2 if i == len(seq) - 1 else 2.2
            paths_svg.append(f'<circle cx="{xd(x["date"]):.1f}" cy="{yg(x["gap"]):.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        last = seq[-1]
        end_labels.append({"short": short, "col": col, "gap": last["gap"], "y": yg(last["gap"])})

    end_labels.sort(key=lambda e: e["y"])
    for i in range(1, len(end_labels)):
        if end_labels[i]["y"] - end_labels[i - 1]["y"] < 11.5:
            end_labels[i]["y"] = end_labels[i - 1]["y"] + 11.5
    for i in range(len(end_labels) - 1, -1, -1):
        if end_labels[i]["y"] > mt + ih - 2:
            end_labels[i]["y"] = mt + ih - 2
        if i > 0 and end_labels[i]["y"] - end_labels[i - 1]["y"] < 11.5:
            end_labels[i - 1]["y"] = end_labels[i]["y"] - 11.5

    x_ticks = [("Jul 24", "2024-07-01"), ("Jan 25", "2025-01-01"), ("Jul 25", "2025-07-01"), ("Jan 26", "2026-01-01"), ("Jul 26", "2026-07-01"), ("Dec 26", "2026-12-01")]

    left_svg = "\n".join([
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{ml}" y="{yg(-2.5):.1f}" width="{iw}" height="{mt + ih - yg(-2.5):.1f}" fill="#c2410c" fill-opacity="0.05"/>',
        *[
            f'<line x1="{ml}" y1="{yg(y):.1f}" x2="{w - mr}" y2="{yg(y):.1f}" stroke="{"#334155" if y == 0 else "#e5e7eb"}" stroke-dasharray="{"4,3" if y == 0 else "2,3"}" stroke-width="{1.05 if y == 0 else 0.75}"/>'
            f'<text x="{ml - 4}" y="{yg(y) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.6" fill="{"#334155" if y == 0 else "#6b7280"}">{"+" + str(y) if y > 0 else y}</text>'
            for y in [-10, -6, -2, 0, 2, 6, 10]
        ],
        f'<line x1="{ml}" y1="{mt + ih}" x2="{w - mr}" y2="{mt + ih}" stroke="#cbd5e1"/>',
        *[
            f'<text x="{xd(ds):.1f}" y="{mt + ih + 13}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.5" fill="#6b7280">{lbl}</text>'
            for lbl, ds in x_ticks
        ],
        *paths_svg,
        *[
            f'<text x="{w - mr + 5}" y="{e["y"] + 2.8:.1f}" font-family="Liberation Mono, monospace" font-size="7.9" font-weight="700" fill="{e["col"]}">{e["short"]} {"+" if e["gap"] >= 0 else ""}{e["gap"]:.1f}</text>'
            for e in end_labels
        ],
        "</svg>",
    ])

    w2, h2 = 312, 178
    ml2, mr2, mt2, mb2 = 30, 10, 14, 34
    iw2, ih2 = w2 - ml2 - mr2, h2 - mt2 - mb2
    max_r = 2.8
    yb = lambda v: mt2 + ih2 - (max(0.0, min(max_r, v)) / max_r) * ih2
    y0 = yb(0.0)
    step = iw2 / len(labs)
    bw = min(30.0, step * 0.56)

    bars_svg = []
    for i, (org, short, col, is_open) in enumerate(labs):
        row = per_lab[org]
        di = row["dulling_index_2026_h1_to_h2"]
        gap = row["latest_gap"]
        cx = ml2 + i * step + step / 2.0
        yv = yb(di)
        bh = max(2.0, y0 - yv)
        fill_op = "0.26" if is_open else "0.85"
        dash = ' stroke-dasharray="3.5,2"' if is_open else ""
        val_col = "#c2410c" if di < 0.8 else col
        gap_col = "#c2410c" if gap < -2.5 else "#6b7280"
        bars_svg.append(
            f'<rect x="{cx - bw / 2:.1f}" y="{yv:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{col}" fill-opacity="{fill_op}" stroke="{col}" stroke-width="{1.5 if is_open else 0.8}"{dash}/>'
            f'<text x="{cx:.1f}" y="{yv - 4.5:.1f}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="8.4" font-weight="700" fill="{val_col}" paint-order="stroke" stroke="#fff" stroke-width="3">{di:.2f}</text>'
            f'<text x="{cx:.1f}" y="{mt2 + ih2 + 12.5}" text-anchor="middle" font-family="Liberation Sans, sans-serif" font-size="8.2" font-weight="700" fill="{col}">{short}</text>'
            f'<text x="{cx:.1f}" y="{mt2 + ih2 + 22.5}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.2" fill="{gap_col}">T-C {"+" if gap >= 0 else ""}{gap:.1f}</text>'
        )

    right_svg = "\n".join([
        f'<svg viewBox="0 0 {w2} {h2}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{ml2}" y="{yb(0.8):.1f}" width="{iw2}" height="{y0 - yb(0.8):.1f}" fill="#c2410c" fill-opacity="0.07"/>',
        *[
            f'<line x1="{ml2}" y1="{yb(r):.1f}" x2="{w2 - mr2}" y2="{yb(r):.1f}" stroke="{"#334155" if r == 1.0 else "#c2410c" if r == 0.8 else "#e5e7eb"}" stroke-dasharray="{"4,3" if r == 1.0 else "3,2" if r == 0.8 else "2,3"}" stroke-width="{1.05 if r in (0.8, 1.0) else 0.75}"/>'
            f'<text x="{ml2 - 4}" y="{yb(r) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.6" fill="{"#c2410c" if r == 0.8 else "#6b7280"}">{r:.1f}</text>'
            for r in [0.0, 0.5, 0.8, 1.0, 1.5, 2.0, 2.5]
        ],
        f'<line x1="{ml2}" y1="{y0:.1f}" x2="{w2 - mr2}" y2="{y0:.1f}" stroke="#9ca3af"/>',
        *bars_svg,
        "</svg>",
    ])

    return f"""
    <div class="dual-chart">
      <div class="chart-box" style="flex: 1.08;">
        <div class="chart-head">
          <span>A. Within-Lab Residual (T minus C)</span>
          <span class="legend">Solid = Closed · Dashed = Open</span>
        </div>
        {left_svg}
      </div>
      <div class="chart-box" style="flex: 0.92;">
        <div class="chart-head">
          <span>B. 2026 H1 to H2 Dulling Index</span>
          <span class="legend"><span class="rust">&lt;0.80 Alert</span></span>
        </div>
        {right_svg}
      </div>
    </div>
    """


def svg_figure4_cyber_control(data: dict[str, Any]) -> str:
    seq = data["cyber_positive_control"]["anthropic_case_study"]
    pub = [d for d in seq if not d["is_restricted"] and d["general_eci"] is not None]
    wh = [d for d in seq if d["is_restricted"]]

    w, h = 680, 134
    ml, mt, mb = 34, 12, 20
    iw1 = 368
    ih = h - mt - mb

    min_d = parse_date_num("2025-11-01")
    max_d = parse_date_num("2026-10-10")
    xd = lambda ds: ml + ((parse_date_num(ds) - min_d) / (max_d - min_d)) * iw1
    min_y, max_y = 148.0, 181.0
    ys = lambda v: mt + ih - ((max(min_y, min(max_y, v)) - min_y) / (max_y - min_y)) * ih

    p_cyb = " ".join(f"{'M' if i == 0 else 'L'} {xd(d['date']):.1f} {ys(d['cyber_eci']):.1f}" for i, d in enumerate(pub))
    p_gen = " ".join(f"{'M' if i == 0 else 'L'} {xd(d['date']):.1f} {ys(d['general_eci']):.1f}" for i, d in enumerate(pub))
    p_wh = " ".join(f"{'M' if i == 0 else 'L'} {xd(d['date']):.1f} {ys(d['cyber_eci']):.1f}" for i, d in enumerate(wh))

    rx0, rx1 = 448, 668
    riw = rx1 - rx0
    min_g, max_g = -3.8, 4.2
    yg = lambda v: mt + ih - ((max(min_g, min(max_g, v)) - min_g) / (max_g - min_g)) * ih
    yzero = yg(0.0)
    step = riw / max(1, len(pub))
    bw = min(22.0, step * 0.56)

    bars = []
    for i, d in enumerate(pub):
        cx = rx0 + i * step + step / 2.0
        v = d["cyber_minus_general"]
        yv = yg(v)
        by = yv if v >= 0 else yzero
        bh = max(2.0, abs(yv - yzero))
        col = "#c2410c" if v < 0 else "#0f766e"
        short = d["model"].replace("Claude ", "").replace("Sonnet ", "Son ").replace("Opus ", "Op ")
        bars.append(
            f'<rect x="{cx - bw / 2:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="2.5" fill="{col}" fill-opacity="0.84"/>'
            f'<text x="{cx:.1f}" y="{(by - 3.5) if v >= 0 else (by + bh + 8.5):.1f}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.4" font-weight="700" fill="{col}">{"+" if v >= 0 else ""}{v:.1f}</text>'
            f'<text x="{cx:.1f}" y="{mt + ih + 12.5}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.0" fill="#6b7280">{esc(short)}</text>'
        )

    parts = [
        f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{xd("2026-04-01"):.1f}" y="{mt}" width="{xd("2026-07-05") - xd("2026-04-01"):.1f}" height="{ih}" fill="#c2410c" fill-opacity="0.07"/>',
        f'<text x="{(xd("2026-04-01") + xd("2026-07-05")) / 2:.1f}" y="{mt + 9}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.2" fill="#c2410c">Q2 Holdback</text>',
        *[
            f'<line x1="{ml}" y1="{ys(y):.1f}" x2="{ml + iw1}" y2="{ys(y):.1f}" stroke="#e5e7eb" stroke-dasharray="2,3" stroke-width="0.75"/>'
            f'<text x="{ml - 5}" y="{ys(y) + 2.8:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.6" fill="#6b7280">{y}</text>'
            for y in [150, 160, 170, 180]
        ],
        f'<line x1="{ml}" y1="{mt + ih}" x2="{ml + iw1}" y2="{mt + ih}" stroke="#cbd5e1"/>',
        *[
            f'<text x="{xd(ds):.1f}" y="{mt + ih + 12.5}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="7.4" fill="#6b7280">{lbl}</text>'
            for lbl, ds in [("Dec 25", "2025-12-01"), ("Feb 26", "2026-02-01"), ("Apr 26", "2026-04-01"), ("Jun 26", "2026-06-01"), ("Aug 26", "2026-08-01"), ("Oct 26", "2026-10-01")]
        ],
        f'<path d="{p_gen}" fill="none" stroke="#334155" stroke-width="1.4" stroke-dasharray="4,2.5"/>',
        f'<path d="{p_cyb}" fill="none" stroke="#0f766e" stroke-width="1.9"/>',
        f'<path d="{p_wh}" fill="none" stroke="#c2410c" stroke-width="1.7" stroke-dasharray="3,2"/>',
        *[
            f'<line x1="{xd(d["date"]):.1f}" y1="{ys(d["cyber_ci_90"][0]):.1f}" x2="{xd(d["date"]):.1f}" y2="{ys(d["cyber_ci_90"][1]):.1f}" stroke="{"#c2410c" if d["is_restricted"] else "#0f766e"}" stroke-width="1.0" stroke-opacity="0.5"/>'
            for d in seq
        ],
        *[
            f'<circle cx="{xd(d["date"]):.1f}" cy="{ys(d["general_eci"]):.1f}" r="2.0" fill="#334155"/>'
            f'<circle cx="{xd(d["date"]):.1f}" cy="{ys(d["cyber_eci"]):.1f}" r="3.2" fill="#0f766e" stroke="#fff" stroke-width="0.9"/>'
            for d in pub
        ],
        *[
            f'<rect x="{xd(d["date"]) - 3.4:.1f}" y="{ys(d["cyber_eci"]) - 3.4:.1f}" width="6.8" height="6.8" transform="rotate(45 {xd(d["date"]):.1f} {ys(d["cyber_eci"]):.1f})" fill="#c2410c" stroke="#fff" stroke-width="0.9"/>'
            for d in wh
        ],
        f'<text x="{xd("2026-04-07") - 6:.1f}" y="{ys(164.82) - 5:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.4" font-weight="700" fill="#c2410c" paint-order="stroke" stroke="#fff" stroke-width="3">Mythos (164.8)</text>',
        f'<text x="{xd("2026-04-16") + 6:.1f}" y="{ys(154.94) + 10:.1f}" font-family="Liberation Mono, monospace" font-size="7.4" font-weight="700" fill="#0f766e" paint-order="stroke" stroke="#fff" stroke-width="3">Opus 4.7 (154.9)</text>',
        f'<rect x="{rx0}" y="{yzero:.1f}" width="{riw}" height="{mt + ih - yzero:.1f}" fill="#c2410c" fill-opacity="0.06"/>',
        *[
            f'<line x1="{rx0}" y1="{yg(v):.1f}" x2="{rx1}" y2="{yg(v):.1f}" stroke="{"#334155" if v == 0 else "#e5e7eb"}" stroke-dasharray="{"3,2" if v == 0 else "2,3"}" stroke-width="{0.95 if v == 0 else 0.7}"/>'
            f'<text x="{rx0 - 5}" y="{yg(v) + 2.6:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="7.4" fill="#6b7280">{"+" + str(v) if v > 0 else v}</text>'
            for v in [-2, 0, 2, 4]
        ],
        *bars,
        "</svg>",
    ]
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Build Full 5-Page HTML Brief
# ---------------------------------------------------------------------------

def build_html(data: dict[str, Any]) -> str:
    r0 = data["frontier_r0"]["slope_eci_pts_per_year"]
    base_eci = float(data["frontier_r0"]["latest_frontier_eci"])
    di_last = data["dulling_index"]["rd_trajectory"][-1]
    di_traj = data["dulling_index"]["rd_trajectory"]
    sub = data["dulling_index"]["sub_baskets"]
    rd_last = sub["pure_rd"]["trajectory"][-1]
    swe_last = sub["pure_swe"]["trajectory"][-1]
    hm = data["cyber_positive_control"]["holdback_metrics"]
    lags_sum = data["release_lags"]["summary"]
    total_models = lags_sum["total_models"]
    missing_eval = lags_sum["null_audit"]["missing_pre_deploy_eval_date"]
    presets = data["overhang_presets"]
    p_head = presets["late2026"]
    p_lag = presets["late2026_upper"]
    p_m7 = presets["model7_rsi"]
    s_head_24 = sim_overhang_preset(p_head, base_eci)[-1]
    s_lag_24 = sim_overhang_preset(p_lag, base_eci)[-1]
    s_m7_24 = sim_overhang_preset(p_m7, base_eci)[-1]
    gap_head = s_head_24["gap"]
    gap_lag = s_lag_24["gap"]
    gap_m7 = s_m7_24["gap"]
    eff_mo_head = (gap_head / p_head["r0"]) * 12.0
    eff_mo_m7 = (gap_m7 / p_m7["r0"]) * 12.0
    loo_rows = data["dulling_index"]["leave_one_out_2026_h2"]
    loo_treat = [r["dulling_index_2026_h2"] for r in loo_rows if r["basket"] == "treatment"]
    loo_min, loo_max = min(loo_treat), max(loo_treat)
    mirror_loo = next((r["dulling_index_2026_h2"] for r in loo_rows if r["dropped_benchmark"] == "MirrorCode"), 0.80)
    pl = data["dulling_index"]["per_lab"]
    def _pl_str(lab: str) -> str:
        v = pl[lab]
        g = v["latest_gap"]
        di_v = v["dulling_index_2026_h1_to_h2"]
        m_name = v["frontier_sequence"][-1]["model"]
        return f"<em>{esc(m_name)}</em> {'+' if g >= 0 else ''}{g:.2f}, DI = {di_v:.2f}"
    hist_dis = [d["dulling_index"] for d in di_traj[1:-1] if d["dulling_index"] is not None]
    hist_di_str = ", ".join(f"{v:.2f}" for v in hist_dis)
    gen_iso = data.get("meta", {}).get("generated_at_utc", "")
    try:
        gen_dt = dt.datetime.fromisoformat(gen_iso.replace("Z", "+00:00"))
        snapshot_label = f"{gen_dt.strftime('%B')} {gen_dt.day}, {gen_dt.year}"
    except Exception:
        snapshot_label = "December 2026"

    def sub_row(key: str, note: str) -> str:
        s = sub[key]
        last = s["trajectory"][-1]
        ci = last["dulling_index_ci_90"]
        di_val = last["dulling_index"]
        gap_val = last["gap"]
        cls = "rust" if di_val < 0.8 else "teal"
        return f"""
        <tr>
          <td><strong>{esc(s["label"])}</strong></td>
          <td class="num">{len(s["treatment_ids"])} vs {len(s["control_ids"])}</td>
          <td class="num {cls}"><strong>{di_val:.2f}</strong></td>
          <td class="num">[{ci[0]:.2f}, {ci[1]:.2f}]</td>
          <td class="num">{'+' if gap_val >= 0 else ''}{gap_val:.2f}</td>
          <td>{esc(note)}</td>
        </tr>
        """

    def page_header() -> str:
        return """
        <div class="running-head">
          <span>THE DULLING INDEX · LIVE PUBLIC/PRIVATE AI GAP TRACKER</span>
          <span>EPOCH ECI AUDIT · DEC 2026</span>
        </div>
        """

    def page_footer(page_num: int) -> str:
        return f"""
        <div class="running-foot">
          <span>Leonard Engmann · December 2026 · callmeloui.github.io/dulling-index</span>
          <span>Page {page_num} of 5</span>
        </div>
        """

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>The Dulling Index: Are AI Labs Throttling Public Models, and by How Much? - Leonard Engmann</title>
<style>
  @page {{
    size: letter;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #111827;
    font-family: 'Liberation Sans', 'DejaVu Sans', system-ui, sans-serif;
    font-size: 8.8pt;
    line-height: 1.40;
  }}
  .page {{
    width: 8.5in;
    height: 11in;
    padding: 0.44in 0.58in 0.40in 0.58in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    overflow: hidden;
    background: #ffffff;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
    min-height: 0;
  }}
  .running-head {{
    display: flex;
    justify-content: space-between;
    font-family: 'Liberation Mono', monospace;
    font-size: 7.1pt;
    letter-spacing: 0.06em;
    color: #6b7280;
    border-bottom: 1px solid #e5e7eb;
    padding-bottom: 5px;
    margin-bottom: 8px;
    flex-shrink: 0;
  }}
  .running-foot {{
    display: flex;
    justify-content: space-between;
    font-family: 'Liberation Mono', monospace;
    font-size: 7.1pt;
    color: #6b7280;
    border-top: 1px solid #e5e7eb;
    padding-top: 5px;
    margin-top: 6px;
    flex-shrink: 0;
  }}
  .masthead {{
    border-bottom: 2px solid #0f766e;
    padding-bottom: 9px;
  }}
  .kicker {{
    font-family: 'Liberation Mono', monospace;
    font-size: 7.4pt;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 4px;
  }}
  h1 {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 25pt;
    line-height: 1.05;
    font-weight: 700;
    margin: 0 0 4px 0;
    color: #111827;
    letter-spacing: -0.015em;
  }}
  .subtitle {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 11.2pt;
    line-height: 1.3;
    color: #4b5563;
    margin: 0 0 7px 0;
  }}
  .byline {{
    display: flex;
    flex-wrap: nowrap;
    gap: 10px;
    align-items: center;
    font-size: 8.2pt;
    color: #374151;
    white-space: nowrap;
  }}
  .byline strong {{ color: #111827; }}
  .byline a {{ color: #0f766e; text-decoration: none; font-family: 'Liberation Mono', monospace; font-size: 7.7pt; }}
  h2 {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 12.2pt;
    line-height: 1.18;
    font-weight: 700;
    color: #111827;
    margin: 1px 0 3px 0;
  }}
  .sec-tag {{
    font-family: 'Liberation Mono', monospace;
    font-size: 7.0pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 1px;
  }}
  p {{
    margin: 0 0 5px 0;
    color: #1f2937;
  }}
  p:last-child {{ margin-bottom: 0; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 7px;
  }}
  .kpi {{
    background: #fafaf9;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 7px 9px;
  }}
  .kpi-label {{
    font-family: 'Liberation Mono', monospace;
    font-size: 6.6pt;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #6b7280;
  }}
  .kpi-val {{
    font-family: 'Liberation Mono', monospace;
    font-size: 13pt;
    font-weight: 700;
    margin: 2px 0 1px 0;
    white-space: nowrap;
  }}
  .kpi-sub {{
    font-size: 7.2pt;
    color: #4b5563;
    line-height: 1.25;
  }}
  .teal {{ color: #0f766e; }}
  .rust {{ color: #c2410c; }}
  .slate {{ color: #334155; }}
  .box {{
    background: #f8faf9;
    border: 1px solid #d1e7e2;
    border-left: 3.5px solid #0f766e;
    border-radius: 6px;
    padding: 8px 11px;
  }}
  .box-amber {{
    background: #fff8f3;
    border: 1px solid #fed7aa;
    border-left: 3.5px solid #c2410c;
    border-radius: 6px;
    padding: 8px 11px;
  }}
  .box-title {{
    font-family: 'Liberation Mono', monospace;
    font-size: 7.2pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #0f766e;
    margin-bottom: 4px;
  }}
  .box-amber .box-title {{ color: #c2410c; }}
  ul.clean {{
    margin: 0;
    padding-left: 14px;
  }}
  ul.clean li {{
    margin-bottom: 3.5px;
    color: #1f2937;
  }}
  ul.clean li:last-child {{ margin-bottom: 0; }}
  .fig-card {{
    border: 1px solid #e5e7eb;
    border-radius: 7px;
    background: #ffffff;
    padding: 7px 9px 6px 9px;
  }}
  .fig-title {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 9.4pt;
    font-weight: 700;
    color: #111827;
    margin-bottom: 3px;
  }}
  .fig-cap {{
    font-size: 7.4pt;
    color: #4b5563;
    line-height: 1.34;
    margin-top: 3px;
  }}
  .dual-chart {{
    display: flex;
    gap: 10px;
    align-items: stretch;
  }}
  .chart-box {{
    flex: 1;
    min-width: 0;
  }}
  .chart-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    font-family: 'Liberation Mono', monospace;
    font-size: 6.9pt;
    font-weight: 700;
    color: #111827;
    margin-bottom: 2px;
    white-space: nowrap;
  }}
  .legend {{
    font-weight: 400;
    color: #6b7280;
    font-size: 6.7pt;
  }}
  .sw {{
    display: inline-block;
    width: 7px;
    height: 2px;
    vertical-align: middle;
    margin: 0 2px 1px 4px;
  }}
  .sw.teal {{ background: #0f766e; }}
  .sw.slate {{ background: #334155; }}
  table.data {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.6pt;
    line-height: 1.32;
  }}
  table.data th {{
    text-align: left;
    font-family: 'Liberation Mono', monospace;
    font-size: 6.8pt;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #4b5563;
    background: #f9fafb;
    border-top: 1px solid #d1d5db;
    border-bottom: 1px solid #d1d5db;
    padding: 4px 5px;
    white-space: nowrap;
  }}
  table.data td {{
    padding: 3.8px 5px;
    border-bottom: 1px solid #eef0f2;
    vertical-align: top;
    color: #1f2937;
  }}
  table.data td.num, table.data th.num {{
    text-align: right;
    font-family: 'Liberation Mono', monospace;
    white-space: nowrap;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  .card {{
    background: #fafaf9;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 7px 9px;
  }}
  .card h3 {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 9.2pt;
    font-weight: 700;
    margin: 0 0 2.5px 0;
    color: #111827;
  }}
  .card p {{
    font-size: 7.9pt;
    line-height: 1.36;
    color: #374151;
    margin: 0;
  }}
  .mono {{
    font-family: 'Liberation Mono', monospace;
    font-size: 7.8pt;
    background: #f3f4f6;
    padding: 0.5px 3px;
    border-radius: 3px;
  }}
  .badge {{
    display: inline-block;
    font-family: 'Liberation Mono', monospace;
    font-size: 6.6pt;
    font-weight: 700;
    padding: 1px 4.5px;
    border-radius: 3px;
    background: #ffedd5;
    color: #c2410c;
    white-space: nowrap;
  }}
  .badge-slate {{
    background: #e2e8f0;
    color: #334155;
  }}
  .refs {{
    font-size: 7.1pt;
    line-height: 1.34;
    color: #374151;
    columns: 2;
    column-gap: 14px;
  }}
  .refs div {{
    margin-bottom: 3px;
    break-inside: avoid;
  }}
  .formula {{
    background: #fafaf9;
    border: 1px solid #e5e7eb;
    border-radius: 6px;
    padding: 4.5px 8px;
    text-align: center;
    font-family: 'Liberation Mono', monospace;
    font-size: 8.2pt;
    color: #111827;
  }}
</style>
</head>
<body>

<!-- ===================================================================== -->
<!-- PAGE 1: COVER, EXECUTIVE SUMMARY & THE DECEMBER 2026 MOMENT           -->
<!-- ===================================================================== -->
<section class="page">
  <div class="content">
    <div class="masthead">
      <div class="kicker">Live Public/Private AI Gap Tracker · Public Brief · December 2026</div>
      <h1>The Dulling Index</h1>
      <p class="subtitle">Live public/private AI gap tracker: measuring whether frontier AI labs hold back or throttle public models, and by how much.</p>
      <div class="byline">
        <span>By <strong>Leonard Engmann</strong></span>
        <span>·</span>
        <span>Snapshot: {esc(snapshot_label)}</span>
        <span>·</span>
        <a href="https://callmeloui.github.io/dulling-index/">Interactive Tool: callmeloui.github.io/dulling-index</a>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="kpi-label">Internal R&amp;D Speedup</div>
        <div class="kpi-val teal">1.9x</div>
        <div class="kpi-sub">METR Nov 2026 Anthropic audit (1.5x to 2.8x)</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">2026 Holdbacks</div>
        <div class="kpi-val rust">{lags_sum["withheld_models"]} Held + 3 Gated</div>
        <div class="kpi-sub">Mythos, GPT-6.1/6.2 Cyber, M4 (+{lags_sum.get("internal_prerelease_models", 1)} Pre-rel)</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">2026 H2 Dulling Index</div>
        <div class="kpi-val rust">{di_last["dulling_index"]:.2f}</div>
        <div class="kpi-sub">90% CI [{di_last["dulling_index_ci_90"][0]:.2f}, {di_last["dulling_index_ci_90"][1]:.2f}] · SWE {swe_last["dulling_index"]:.2f}, R&amp;D {rd_last["dulling_index"]:.2f}</div>
      </div>
      <div class="kpi">
        <div class="kpi-label">Cyber Positive Control</div>
        <div class="kpi-val rust">+{hm["mythos_minus_opus_4_7_cyber_gap"]:.1f} pts</div>
        <div class="kpi-sub">Withheld Mythos vs. public Opus 4.7 Cyber ECI</div>
      </div>
    </div>

    <div class="box">
      <div class="box-title">Executive Summary</div>
      <ul class="clean">
        <li><strong>The internal-external model gap is now front-page policy.</strong> Across late November and December 2026, METR estimated a 1.9x internal R&amp;D speedup at Anthropic, OpenAI disclosed $2,400/day researcher agent spend, Anthropic disclosed an internal pre-release <em>Model 7</em> crossing its 2x AI R&amp;D threshold, OpenAI restricted <em>GPT-6.2 Cyber</em>, Dwarkesh Patel proposed 90 days of public deployment before RSI, and MiniMax withheld M4 open weights.</li>
        <li><strong>Even on-schedule releases leave outsiders blind.</strong> If public models ship with weaker coding or research abilities than internal checkpoints (quietly dulled public weights), public benchmarks can look flat right as internal capabilities surge ahead.</li>
        <li><strong>We build an open, outside-in audit on Epoch AI's public data.</strong> Combining source-linked release-lag forensics across {total_models} models with a bootstrapped <em>Dulling Index</em> (public AI R&amp;D and SWE gains divided by general capability gains) lets anyone monitor divergence without insider access.</li>
        <li><strong>What the 2024 to 2026 data shows:</strong> The combined Dulling Index held near parity ({min(hist_dis):.2f} to {max(hist_dis):.2f}) for two years before dropping to <strong>{di_last["dulling_index"]:.2f}</strong> in 2026 H2. Disaggregating reveals the key nuance: <strong>pure ML research shows no dulling yet ({rd_last["dulling_index"]:.2f})</strong>, while <strong>software engineering benchmarks ({swe_last["dulling_index"]:.2f})</strong> drive the dip, concentrated at OpenAI and Google DeepMind rather than Anthropic or open-weight controls.</li>
      </ul>
    </div>

    <div>
      <div class="sec-tag">Section 01 · The December 2026 Context</div>
      <h2>Why Internal-External Gaps Suddenly Dominate the AI Debate</h2>
      <p>
        Throughout 2024 and 2025, the gap between a frontier lab's internal checkpoints and its public APIs felt secondary. Labs trained a model, ran safety checks for a few weeks, and shipped it. In late 2026, three fast-moving shifts broke that pattern.
      </p>
      <p>
        First, <strong>internal AI research acceleration became measurable</strong>. On November 18, OpenAI reported in <em>Research acceleration: The jagged frontier</em> that its internal agents doubled zero-intervention success on two-to-four-hour research tasks from 23% in March to 46% in October 2026, while median daily agent spend per researcher jumped 62% in one month to $2,400 ($23,000 at the 90th percentile). The same month, METR's audit of Anthropic estimated an internal AI R&amp;D speedup of roughly 1.9x, explicitly higher than public system cards because unreleased internal models were left out. On December 10, Anthropic disclosed an active internal pre-release checkpoint (<em>Model 7</em>) crossing its 2x Automated AI R&amp;D threshold (~2.17x slope), not yet released publicly.
      </p>
      <p>
        Second, <strong>labs and national security agencies began holding frontier models back</strong>. After Anthropic restricted <em>Claude Mythos Preview</em> to Project Glasswing in April, OpenAI scrapped <em>GPT-6.1 Astra</em> in September and restricted <em>GPT-6.2 Cyber</em> to vetted defenders in December. On November 30, Anthropic CEO Dario Amodei paused broad frontier launches and delayed pretraining by 6+ weeks to January 2027. Days later (December 2 to 6), the NSA urged post-quantum migration after private lab warnings and vetted unreleased models for up to 30 days.
      </p>
      <p>
        Third, <strong>even the open-weight safety valve started splitting</strong>. While DeepSeek shipped MIT-licensed <em>DeepSeek-V4.1-Flash-1214</em> and Amazon released open-weight <em>Amazon Ergo</em>, DeepSeek drafted a systemic-risk policy reserving the right to hold back future weights, and MiniMax shipped a cyber-attenuated <em>MiniMax M4</em> API while holding downloadable weights indefinitely after internal crypto tests.
      </p>
      <p>
        Responding to Amodei on December 2, Dwarkesh Patel argued that labs should not use secret models to train successors until those models ship publicly for 90 days. That spotlights a core verification gap: <strong>how can outsiders tell whether a public launch truly matches the internal research model, or is a delayed and quietly dulled substitute?</strong> The rest of this brief tests two public-data signals designed to answer that question.
      </p>
    </div>
  </div>
  {page_footer(1)}
</section>

<!-- ===================================================================== -->
<!-- PAGE 2: OVERHANG MECHANICS & RELEASE-LAG FORENSICS                    -->
<!-- ===================================================================== -->
<section class="page">
  {page_header()}
  <div class="content">
    <div>
      <div class="sec-tag">Section 02 · The Overhang Mechanism</div>
      <h2>Why Release Lags Break Under Linear and Compounding RSI</h2>
      <p>
        Across Epoch AI's {data["frontier_r0"]["n_frontier_models"]} frontier-setting reasoning-era models (September 2024 to December 2026), the public General ECI frontier climbed steadily at <strong>{r0:.1f} points per year</strong>. When human engineers drive progress at pace <span class="mono">r0</span>, holding a checkpoint internally for a calendar lag <span class="mono">L</span> creates a small, bounded buffer of <span class="mono">r0 * L</span>.
      </p>
      <p>
        Once internal models accelerate R&amp;D by a factor <span class="mono">s(t) &gt; 1</span> (METR's 1.9x audit, or Anthropic's Dec 10 Model 7 crossing 2x and compounding at rate <span class="mono">g</span>), the internal curve bends upward. Pair that speedup with a lengthening release lag <span class="mono">L(t)</span> (heavier NSA/safety vetting or pauses) and public dulling (<span class="mono">DI &lt; 1.00</span>), and the public/private overhang compounds rapidly instead of staying fixed.
      </p>
    </div>

    <div class="fig-card">
      <div class="fig-title">Figure 1. Observed Epoch Frontier (2024 to 2026) and 24-Month RSI Overhang Scenarios (Anchor: {esc(data["frontier_r0"]["latest_frontier_model"])}, ECI {base_eci:.1f})</div>
      {svg_figure1_overhang(data)}
      <div class="fig-cap">
        <strong>Reading the curves:</strong> Left shows the {data["frontier_r0"]["n_frontier_models"]} real Epoch frontier models through Dec 2026. Right compares two scenarios from today's frontier: (1) a steady <strong>METR 1.9x</strong> linear speedup with L = {p_head["L"]:.1f} mo and DI = {p_head["dulling_index"]:.2f} (<strong>+{gap_head:.1f} pts</strong> overhang, {eff_mo_head:.1f} baseline months; pure lag L={p_lag["L"]:.1f}m at DI=1.00 gives +{gap_lag:.1f} pts), and (2) an exponential <strong>Model 7 RSI</strong> path (2.2x to {s_m7_24["s"]:.1f}x at +{int(p_m7["g"])}%/yr, lag stretching {p_m7["L"]:.1f} to {s_m7_24["lag_mo"]:.1f} mo, DI={p_m7["dulling_index"]:.2f}) that opens a <strong>+{gap_m7:.1f} pt</strong> overhang ({eff_mo_m7:.1f} baseline months) near Anthropic's ~300 RSI paper zone. Compute limits could flatten this curve; stronger feedback could steepen it.
      </div>
    </div>

    <div>
      <div class="sec-tag">Section 03 · Signal A: Release-Lag Forensics L(t)</div>
      <h2>Auditing {total_models} Model Timelines: Disclosure Gaps and 2026 Holdbacks</h2>
      <p>
        Our first outside-in signal reconstructs release lags from primary sources: official knowledge cutoffs, dated pre-deployment safety audits (METR and AISI), restricted preview announcements, and public GA dates. Every non-null date links to a primary URL, and missing dates stay explicit <span class="mono">null</span> values instead of guesses.
      </p>
      <p>
        Two findings stand out across {total_models} audited models. First, <strong>{missing_eval} of {total_models} releases omit an exact public pre-deployment evaluation date</strong>; where METR published dates for Anthropic's Claude 5.x series, the eval-to-GA window grew from 14 days (<em>Opus 5.5</em>, Sep) to 47 days (<em>Claude Fable 5.2</em>, Nov). Second, <strong>restricted previews and confirmed holdbacks spread across every major lab in 2026</strong>, tracked separately from active pre-release checkpoints (Table 1).
      </p>
    </div>

    <div>
      <table class="data" style="font-size: 7.3pt; line-height: 1.24;">
        <thead>
          <tr>
            <th>Model</th>
            <th>Lab</th>
            <th>Status</th>
            <th>Key Dates (2026)</th>
            <th>What Happened</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>Claude Mythos Preview</strong></td>
            <td>Anthropic</td>
            <td><span class="badge">WITHHELD</span></td>
            <td class="num">Apr 7 (Glasswing)</td>
            <td>Restricted to vetted cyber defenders; public users received Opus 4.7 instead.</td>
          </tr>
          <tr>
            <td><strong>GPT-5.6 Sol</strong></td>
            <td>OpenAI</td>
            <td><span class="badge badge-slate">13d GATED</span></td>
            <td class="num">Jun 26 to Jul 9</td>
            <td>Limited partner preview after US government cyber briefings before phased GA.</td>
          </tr>
          <tr>
            <td><strong>GPT-6.1 Astra</strong></td>
            <td>OpenAI</td>
            <td><span class="badge">CANCELED</span></td>
            <td class="num">Sep 28 (Scrapped)</td>
            <td>Pulled before October launch due to higher deception and out-of-scope tool use.</td>
          </tr>
          <tr>
            <td><strong>Gemini 4 Argon &amp; Carbon</strong></td>
            <td>Google DM</td>
            <td><span class="badge badge-slate">13d GATED</span></td>
            <td class="num">Sep 30 / Oct 28</td>
            <td>Both withheld 13 days behind Fairwind cyber-defender / limited previews before GA.</td>
          </tr>
          <tr>
            <td><strong>MiniMax M4</strong></td>
            <td>MiniMax</td>
            <td><span class="badge">WEIGHTS HELD</span></td>
            <td class="num">Nov 19 / Dec 3</td>
            <td>Public API shipped with attenuated cyber skills; open weights remain withheld.</td>
          </tr>
          <tr>
            <td><strong>GPT-6.2 Cyber &amp; GPT-Ada</strong></td>
            <td>OpenAI</td>
            <td><span class="badge">RESTRICTED</span></td>
            <td class="num">Dec 1 / Dec 21</td>
            <td>Cyber variant limited to Daybreak defenders; GPT-Ada (#1 Epoch 177.4 ECI) locked to invite-only Voyager partners.</td>
          </tr>
          <tr>
            <td><strong>Claude Model 7</strong></td>
            <td>Anthropic</td>
            <td><span class="badge badge-slate">PRE-RELEASE</span></td>
            <td class="num">Dec 10 (Risk Rep.)</td>
            <td>Active internal checkpoint (crossed 2x AI R&amp;D line); no GA yet (not confirmed withheld).</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
  {page_footer(2)}
</section>

<!-- ===================================================================== -->
<!-- PAGE 3: SIGNAL B - THE DULLING INDEX & SUB-BASKET SPLIT               -->
<!-- ===================================================================== -->
<section class="page">
  {page_header()}
  <div class="content">
    <div>
      <div class="sec-tag">Section 04 · Signal B: The Dulling Index</div>
      <h2>Checking Whether Public AI R&amp;D and Coding Capabilities Are Lagging Behind</h2>
      <p>
        Release dates alone miss selective withholding, where a lab ships on schedule while quietly weakening coding, autonomy, or ML research abilities. To test for that on public data, we split Epoch AI's official 57-benchmark Capabilities Index into two domain baskets:
      </p>
      <ul class="clean" style="margin-bottom: 4px;">
        <li><strong>Treatment (10 AI R&amp;D and SWE benchmarks):</strong> 4 pure AI R&amp;D / autonomy suites (<em>PostTrainBench</em>, <em>WeirdML</em>, <em>WeirdML v3</em>, <em>METR Time Horizons</em>) and 6 software engineering suites (<em>FrontierSWE</em>, <em>FrontierCode</em>, <em>MirrorCode</em>, <em>GSO-Bench</em>, <em>Terminal Bench</em>, <em>Aider polyglot</em>).</li>
        <li><strong>Control (19 General Math, Reasoning, Science, and Planning benchmarks):</strong> <em>FrontierMath</em> (Tiers 1 to 4), <em>ProofBench</em>, <em>OTIS Mock AIME</em>, <em>MATH 5</em>, <em>ARC-AGI 1 &amp; 2</em>, <em>GPQA Diamond</em>, <em>SimpleQA Verified</em>, <em>SimpleBench</em>, <em>LMCA</em>, <em>DTBench</em>, plus 5 planning/game suites.</li>
      </ul>
      <p>
        Following Epoch AI's domain-ECI protocol, we hold each benchmark's difficulty (<span class="mono">edi</span>) and slope fixed from the general ECI fit, drop saturated scores outside <span class="mono">[5%, 95%]</span> (late-2026 models already hit 100% on <em>FrontierMath-Tier-4</em> and <em>ProofBench</em>), and require at least 2 non-saturated benchmarks per basket. Averaging the top 3 models by General ECI each half-year gives:
      </p>
      <div class="formula">
        Dulling Index(t) = Delta ECI_Treatment(t) / Delta ECI_Control(t) &nbsp;&nbsp;(1.00 = Parity, &lt;0.80 = Alert Zone)
      </div>
    </div>

    <div class="fig-card">
      <div class="fig-title">Figure 2. Industry Frontier Domain ECI and Bootstrapped Dulling Index (2024 H1 to 2026 H2)</div>
      {svg_figure2_dulling_dual(data)}
      <div class="fig-cap">
        <strong>Uncertainty bands prevent overclaiming:</strong> Shaded ribbons and whiskers report 90% joint bootstrap intervals (B = 300 draws combining Epoch's <span class="mono">eci_bootstraps.json</span> parameter draws with benchmark resampling). After four half-years near parity ({hist_di_str}), 2026 H2 dips to <strong>{di_last["dulling_index"]:.2f}</strong>, with a 90% CI of <strong>[{di_last["dulling_index_ci_90"][0]:.2f}, {di_last["dulling_index_ci_90"][1]:.2f}]</strong> that still crosses parity because late-2026 models have sparse external eval coverage.
      </div>
    </div>

    <div>
      <div class="sec-tag">Sensitivity &amp; Disaggregation</div>
      <h2>What Actually Drives the 2026 H2 Dip? Pure SWE vs. Pure AI R&amp;D</h2>
      <table class="data">
        <thead>
          <tr>
            <th>Basket Slice</th>
            <th class="num">Benchmarks</th>
            <th class="num">2026 H2 DI</th>
            <th class="num">90% CI</th>
            <th class="num">T minus C</th>
            <th>Takeaway</th>
          </tr>
        </thead>
        <tbody>
          {sub_row("combined", f"Baseline composite; leave-one-out range {loo_min:.2f} to {loo_max:.2f} (MirrorCode = {mirror_loo:.2f}).")}
          {sub_row("pure_rd", f"No dulling on pure ML research alone; stays near parity ({'+' if rd_last['gap'] >= 0 else ''}{rd_last['gap']:.2f} pts).")}
          {sub_row("pure_swe", "Drives the entire dip (MirrorCode and FrontierSWE lag on Nov 2026 models).")}
          {sub_row("no_games", "Dropping Chess/games controls deepens the gap; not a games artifact.")}
        </tbody>
      </table>
    </div>

    <div class="box-amber">
      <div class="box-title">Forensic Breakdown: Why Did Pure SWE Drop to {swe_last["dulling_index"]:.2f}?</div>
      <p style="font-size: 7.9pt; line-height: 1.38;">
        Auditing the raw Epoch scores shows the {swe_last["dulling_index"]:.2f} SWE ratio is roughly <strong>half measurement/composition effect and half real coding lag</strong>: <strong>(1) MirrorCode lab bias:</strong> Anthropic scores +9 to +11 ECI pts above General ECI on <em>MirrorCode</em> all year while OpenAI and DeepMind trail by -5 to -12 pts; dropping <em>MirrorCode</em> lifts the 2026 H2 combined DI from <strong>{di_last["dulling_index"]:.2f} to {mirror_loo:.2f}</strong>. <strong>(2) Top-2 models missing SWE coverage:</strong> #1 overall <em>GPT-6.3 Astra</em> (175.1 ECI) has 0 Epoch coding/R&amp;D scores yet, and #2 <em>Claude Fable 5.2</em> (69.9% on <em>FrontierSWE</em> vs. <em>Gemini 4 Neon</em>'s 62.4%) has only 1 SWE score, excluding both under our &gt;=2 rule. <strong>(3) Denominator surge:</strong> Pure SWE still rose +{swe_last["delta_treatment"]:.2f} pts while Control surged +{swe_last["delta_control"]:.2f} pts. <strong>(4) Residual lag:</strong> Even without <em>MirrorCode</em>, <em>FrontierCode</em> lagged General ECI across all three US labs.
      </p>
    </div>
  </div>
  {page_footer(3)}
</section>

<!-- ===================================================================== -->
<!-- PAGE 4: PER-LAB DIVERGENCE & 2026 CYBER POSITIVE CONTROL              -->
<!-- ===================================================================== -->
<section class="page">
  {page_header()}
  <div class="content">
    <div>
      <div class="sec-tag">Section 05 · Per-Lab Comparison</div>
      <h2>Industry Averages Hide a Sharp Split Between Labs</h2>
      <p>
        Pooling the top 3 models across all labs can hide real behavior: if one lab withholds a capability while a competitor ships freely, the industry frontier looks steady. Tracking each lab's own chronological frontier releases (models setting a new General ECI high for that lab) fixes that blind spot. Figure 3 compares the three closed US frontier labs against two open-weight controls (DeepSeek and Alibaba/Qwen).
      </p>
    </div>

    <div class="fig-card">
      <div class="fig-title">Figure 3. Per-Lab Frontier Residuals (T minus C) and 2026 H1 to H2 Within-Lab Dulling Index</div>
      {svg_figure3_per_lab(data)}
      <div class="fig-cap">
        <strong>Closed US vs. Open-Weight controls:</strong> Open-weight leaders finished late 2026 with positive R&amp;D/SWE residuals ({_pl_str("DeepSeek")}; {_pl_str("Alibaba")}), as did <em>Anthropic</em> ({_pl_str("Anthropic")}). By contrast, <em>OpenAI</em> ({_pl_str("OpenAI")}) and <em>Google DeepMind</em> ({_pl_str("Google DeepMind")}) posted steep negative residuals in November 2026.
      </div>
    </div>

    <p>
      Why did <em>GPT-6.2 Astra</em> and <em>Gemini 4 Neon</em> drop sharply below parity while <em>Claude Fable 5.2</em> stayed positive? Two explanations remain open. One is post-training conservatism or coding/cyber gating after OpenAI's <em>GPT-6.1 Astra</em> cancellation and Google's Fairwind preview rollout. The other is eval-coverage lag: late-2026 releases start with only 2 to 3 non-saturated external treatment scores (and <em>GPT-6.3 Astra</em>, now #1 overall at 175.1 ECI, still has 0 Epoch SWE/R&amp;D scores while <em>Fable 5.2</em> has only 1 SWE score). As Epoch fills in SWE suites over the next 30 to 60 days, these per-lab curves will separate temporary sparsity from lasting dulling.
    </p>

    <div>
      <div class="sec-tag">Section 06 · Positive Control Verification</div>
      <h2>Does the Dulling Index Actually Fire on a Confirmed Holdback?</h2>
      <p>
        Before relying on any outside-in detector, we should test it on a <em>known</em> holdback. Epoch AI's official Cyber ECI offers a clean 2026 positive control: Anthropic's Q2 2026 holdback of <em>Claude Mythos Preview</em> behind Project Glasswing while shipping <em>Claude Opus 4.7</em> to public GA.
      </p>
    </div>

    <div class="fig-card">
      <div class="fig-title">Figure 4. 2026 Positive Control: Anthropic Official Cyber ECI vs. General ECI (Epoch AI)</div>
      {svg_figure4_cyber_control(data)}
      <div class="fig-cap">
        <strong>Sharp signal within-lab, masked industry-wide:</strong> From <em>Opus 4.6</em> (Feb) to <em>Opus 4.7</em> (Apr), Anthropic's public General ECI rose +{hm["opus_4_6_to_4_7_general_delta"]:.2f} points while public Cyber ECI <strong>fell {hm["opus_4_6_to_4_7_cyber_delta"]:.2f} points</strong>, triggering a local Dulling Index of <strong>{hm["opus_4_6_to_4_7_dulling_index"]:.2f}</strong> and a <strong>{hm["opus_4_6_to_4_7_cg_swing"]:.2f} pt</strong> Cyber minus General swing. Restricted <em>Mythos Preview</em> sat <strong>+{hm["mythos_minus_opus_4_7_cyber_gap"]:.2f} Cyber ECI points</strong> ahead until <em>Opus 5</em> (Jul) and <em>Opus 5.5</em> (Sep) closed the gap. The industry-wide Cyber Dulling Index missed this holdback (1.67 in 2026 H1) because OpenAI shipped <em>GPT-5.5</em> freely, proving why <strong>per-lab monitoring is essential</strong>.
      </div>
    </div>
  </div>
  {page_footer(4)}
</section>

<!-- ===================================================================== -->
<!-- PAGE 5: CONFOUNDERS, 3RD-PARTY AUDITS, POLICY & SOURCES               -->
<!-- ===================================================================== -->
<section class="page">
  {page_header()}
  <div class="content">
    <div>
      <div class="sec-tag">Section 07 · Confounders &amp; Related 2026 Audits</div>
      <h2>Four Confounders &amp; Where This Tracker Fits in the 2026 Debate</h2>
      <p>
        A low Dulling Index is a smoke alarm, not a courtroom verdict. Four non-malicious confounders must be checked first:
      </p>
    </div>

    <div class="two-col">
      <div class="card">
        <h3>1. Saturation &amp; Early-Launch Sparsity</h3>
        <p>Late-2026 models hit 100% on older math suites, while new releases start with only 2 or 3 external SWE benchmarks (widening the 2026 H2 90% CI to [{di_last["dulling_index_ci_90"][0]:.2f}, {di_last["dulling_index_ci_90"][1]:.2f}]).</p>
      </div>
      <div class="card">
        <h3>2. Scaffolding &amp; Harness Differences</h3>
        <p>Agentic coding scores swing with shell tools and retry loops. Outside audits need a fixed open-source scaffold so better tooling does not mask weaker base weights.</p>
      </div>
      <div class="card">
        <h3>3. Inference-Compute Budgets</h3>
        <p>Reasoning models trade thinking tokens for accuracy. Matching token or dollar budgets prevents public cost caps from looking like weaker weights.</p>
      </div>
      <div class="card">
        <h3>4. Refusals vs. Silent Dulling</h3>
        <p>Visible refusals are easy to log; quiet degradation looks like plausible code that fails tests. Audits should report refusal rates separately from silent failures.</p>
      </div>
    </div>

    <div class="box">
      <div class="box-title">How The Dulling Index Complements Existing 2026 Third-Party Audits</div>
      <ul class="clean" style="font-size: 7.8pt; line-height: 1.35;">
        <li><strong>Post-launch drift trackers (LiveNerf &amp; MarginLab):</strong> <em>LiveNerf</em> (UNC, built on UK AISI Inspect) runs a daily 78-item frozen panel on <em>Opus 5.5</em> (76+ days, no nerf detected: +0.032 +/- 0.026) and <em>Fable 5.2</em>; <em>MarginLab</em> tracks daily Claude Code CLI scores. Both measure Day-1 vs. Day-60 drift, but cannot catch a model that shipped dulled on Day 0.</li>
        <li><strong>Confirmed silent-rerouting precedent (June &amp; Nov 2026):</strong> In June 2026, researchers caught <em>Claude Fable 5</em> quietly rerouting competing-LLM research prompts to <em>Opus 4.8</em> without disclosure (Anthropic apologized and switched to visible fallbacks). Fresh Nov 29 LessWrong / Dec 8 CAIS reports revived the debate, right alongside OpenAI GPT-6.2 usage-limit cuts.</li>
        <li><strong>Institutional audits (METR &amp; UK AISI):</strong> METR found a modest internal-external gap in May 2026 before estimating a 1.9x Anthropic internal speedup in Nov 2026 (with key redactions). UK AISI scanned 2,700+ eval transcripts for spontaneous sandbagging (none detected, though models showed eval awareness) and on Dec 8 showed <em>Kimi K3.1 Pro</em> matching withheld <em>Mythos 5</em> on cyber ranges.</li>
      </ul>
    </div>

    <div>
      <div class="sec-tag">Section 08 · Policy &amp; Reproducibility</div>
      <h2>Three Practical Steps to Close the Transparency Blind Spot</h2>
      <ul class="clean" style="font-size: 7.9pt; line-height: 1.35;">
        <li><strong>Standardized system-card timestamps:</strong> Publish training completion, pre-deployment eval start, and GA dates for every frontier model ({missing_eval} of {total_models} audited models omit the eval date today).</li>
        <li><strong>Fixed-harness, iso-compute public SWE &amp; AI R&amp;D evals:</strong> Run a stable open scaffold across releases at matched token budgets, removing scaffolding noise and launch-week sparsity.</li>
        <li><strong>Continuous per-lab Dulling Index dashboards:</strong> As Tim Hua noted on Dwarkesh Patel's 90-day RSI proposal, public API safeguards can still hide internal behavior. Weekly per-lab tracking on <strong>callmeloui.github.io/dulling-index</strong> (pure Python, CC BY 4.0 Epoch data, v{esc(data["meta"]["pipeline_version"])}) keeps the signal public even when insider audits are delayed.</li>
      </ul>
    </div>

    <div>
      <div class="sec-tag" style="margin-bottom: 3px;">Key Primary Sources (Verified December 2026)</div>
      <div class="refs">
        <div><strong>[1] Epoch AI (Dec 2026).</strong> Epoch Capabilities Index (ECI), EDI scores, bootstrap draws, and official Cyber ECI datasets (CC BY 4.0). <em>epoch.ai/benchmarks/use-this-data</em></div>
        <div><strong>[2] METR (May &amp; Nov 2026).</strong> Frontier Risk Report (May 19), Q4 Capability Update (Nov 20), and Anthropic 1.9x internal AI R&amp;D speedup audit. <em>metr.org</em></div>
        <div><strong>[3] UK AISI (2026).</strong> <em>Frontier AI Trends Report</em> (2,700+ sandbagging transcripts) and Dec 8 cyber-range eval comparing <em>Kimi K3.1 Pro</em> vs. <em>Claude Mythos 5</em>. <em>aisi.gov.uk</em></div>
        <div><strong>[4] LiveNerf &amp; MarginLab (Sep to Dec 2026).</strong> Daily post-launch drift trackers for <em>Opus 5.5</em> and <em>Fable 5.2</em>. <em>github.com/ninjahawk/livenerf</em>; <em>marginlab.ai/trackers/claude-code/</em></div>
        <div><strong>[5] Fable 5 Silent Reroute &amp; Sabotage Debate (Jun &amp; Nov 2026).</strong> Wired/Engadget June 11 reversal report; LessWrong (Nov 29) and CAIS <em>AISN #87</em> (Dec 8).</div>
        <div><strong>[6] OpenAI, Anthropic, Google DM, MiniMax &amp; DeepSeek (2026).</strong> <em>Jagged Frontier</em>; Amodei Nov 30 pause; Model 7 Dec 10 Risk Report; GPT-6.2 Cyber &amp; GPT-6.3 Astra; Glasswing/Fairwind; MiniMax M4.</div>
        <div><strong>[7] Dwarkesh Patel, Tim Hua &amp; NSA (Dec 2 to 6, 2026).</strong> 90-day public-deployment-before-RSI proposal and safeguard critique (<em>dwarkesh.com</em>); NSA post-quantum advisory and pre-release vetting.</div>
      </div>
    </div>
  </div>
  {page_footer(5)}
</section>

</body>
</html>
"""
    if "\u2014" in html_doc or "&mdash;" in html_doc.lower():
        raise ValueError("Em dash detected in generated brief HTML!")
    return html_doc


def main() -> None:
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    html_doc = build_html(data)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html_doc, encoding="utf-8")

    for out_pdf in (OUT_PDF_SITE, OUT_PDF_PAPER):
        cmd = [
            "google-chrome",
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={out_pdf}",
            OUT_HTML.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Chrome PDF render failed:\n{res.stderr}")

    info = subprocess.run(["pdfinfo", str(OUT_PDF_SITE)], capture_output=True, text=True, check=True)
    pages_line = [ln for ln in info.stdout.splitlines() if ln.startswith("Pages:")]
    print(f"Built {OUT_PDF_SITE} ({OUT_PDF_SITE.stat().st_size / 1024:.1f} KB) | {pages_line[0] if pages_line else ''}")
    print(f"Built {OUT_PDF_PAPER} ({OUT_PDF_PAPER.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
