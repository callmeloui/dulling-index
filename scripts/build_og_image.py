#!/usr/bin/env python3
"""
build_og_image.py - Generates a crisp 1200x630 OpenGraph social preview card
(site/og-preview.png) directly from site/data.json using headless Chrome.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "site" / "data.json"
OUT_PNG = ROOT / "site" / "og-preview.png"


def esc(s: Any) -> str:
    return html.escape(str(s if s is not None else ""))


def parse_date_num(date_str: str) -> float:
    return dt.date.fromisoformat(date_str).toordinal()


def build_per_lab_svg(data: dict[str, Any]) -> str:
    per_lab = data["dulling_index"]["per_lab"]
    labs = [
        ("Anthropic", "Anthropic", "#0f766e", False),
        ("OpenAI", "OpenAI", "#1d4ed8", False),
        ("Google DeepMind", "DeepMind", "#b45309", False),
        ("DeepSeek", "DeepSeek", "#7c3aed", True),
        ("Alibaba", "Alibaba", "#475569", True),
    ]

    w, h = 560, 390
    ml, mr, mt, mb = 44, 134, 24, 38
    iw, ih = w - ml - mr, h - mt - mb

    min_d = parse_date_num("2024-07-01")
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
        dash = ' stroke-dasharray="7,4"' if is_open else ""
        paths_svg.append(f'<path d="{p}" fill="none" stroke="{col}" stroke-width="{3.0 if is_open else 3.6}"{dash} stroke-linecap="round" stroke-linejoin="round"/>')
        for i, x in enumerate(seq):
            fill = "#ffffff" if is_open else col
            stroke = col if is_open else "#ffffff"
            sw = 2.6 if is_open else 1.5
            r = 5.6 if i == len(seq) - 1 else 3.8
            paths_svg.append(f'<circle cx="{xd(x["date"]):.1f}" cy="{yg(x["gap"]):.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        last = seq[-1]
        end_labels.append({"short": short, "col": col, "gap": last["gap"], "y": yg(last["gap"])})

    end_labels.sort(key=lambda e: e["y"])
    for i in range(1, len(end_labels)):
        if end_labels[i]["y"] - end_labels[i - 1]["y"] < 21:
            end_labels[i]["y"] = end_labels[i - 1]["y"] + 21
    for i in range(len(end_labels) - 1, -1, -1):
        if end_labels[i]["y"] > mt + ih - 4:
            end_labels[i]["y"] = mt + ih - 4
        if i > 0 and end_labels[i]["y"] - end_labels[i - 1]["y"] < 21:
            end_labels[i - 1]["y"] = end_labels[i]["y"] - 21

    x_ticks = [("Jul 24", "2024-07-01"), ("Jan 25", "2025-01-01"), ("Jan 26", "2026-01-01"), ("Dec 26", "2026-12-01")]

    return "\n".join([
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">',
        f'<rect x="{ml}" y="{yg(-2.5):.1f}" width="{iw}" height="{mt + ih - yg(-2.5):.1f}" fill="#c2410c" fill-opacity="0.07"/>',
        *[
            f'<line x1="{ml}" y1="{yg(y):.1f}" x2="{w - mr}" y2="{yg(y):.1f}" stroke="{"#334155" if y == 0 else "#e5e7eb"}" stroke-dasharray="{"6,4" if y == 0 else "3,4"}" stroke-width="{1.8 if y == 0 else 1.2}"/>'
            f'<text x="{ml - 8}" y="{yg(y) + 4.5:.1f}" text-anchor="end" font-family="Liberation Mono, monospace" font-size="13" fill="{"#334155" if y == 0 else "#6b7280"}">{"+" + str(y) if y > 0 else y}</text>'
            for y in [-10, -5, 0, 5, 10]
        ],
        f'<line x1="{ml}" y1="{mt + ih}" x2="{w - mr}" y2="{mt + ih}" stroke="#cbd5e1" stroke-width="1.5"/>',
        *[
            f'<text x="{xd(ds):.1f}" y="{mt + ih + 24}" text-anchor="middle" font-family="Liberation Mono, monospace" font-size="12.5" fill="#6b7280">{lbl}</text>'
            for lbl, ds in x_ticks
        ],
        *paths_svg,
        *[
            f'<text x="{w - mr + 10}" y="{e["y"] + 4.5:.1f}" font-family="Liberation Mono, monospace" font-size="13.5" font-weight="700" fill="{e["col"]}">{e["short"]} {"+" if e["gap"] >= 0 else ""}{e["gap"]:.1f}</text>'
            for e in end_labels
        ],
        "</svg>",
    ])


def main() -> None:
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    di_last = data["dulling_index"]["rd_trajectory"][-1]["dulling_index"]
    pure_swe = data["dulling_index"]["sub_baskets"]["pure_swe"]["trajectory"][-1]["dulling_index"]
    pure_rd = data["dulling_index"]["sub_baskets"]["pure_rd"]["trajectory"][-1]["dulling_index"]
    fr = data["frontier_r0"]
    top_model = fr.get("latest_frontier_model") or "GPT-6.3 Astra"
    top_eci = float(fr.get("latest_frontier_eci") or 175.1)
    gen_iso = data.get("meta", {}).get("generated_at_utc", "")
    try:
        gen_dt = dt.datetime.fromisoformat(gen_iso.replace("Z", "+00:00"))
        date_badge = f"{gen_dt.strftime('%b')} {gen_dt.day}, {gen_dt.year}"
    except Exception:
        date_badge = "Dec 2026"
    chart_svg = build_per_lab_svg(data)

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px;
    height: 630px;
    overflow: hidden;
    background: #fcfcfb;
    color: #111827;
    font-family: 'Liberation Sans', 'DejaVu Sans', system-ui, sans-serif;
  }}
  .canvas {{
    width: 1200px;
    height: 630px;
    border-top: 10px solid #0f766e;
    padding: 44px 52px 40px 52px;
    display: grid;
    grid-template-columns: 540px 1fr;
    gap: 36px;
    align-items: center;
    background: radial-gradient(circle at 90% 10%, rgba(15, 118, 110, 0.06), transparent 45%), #fcfcfb;
  }}
  .left {{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    height: 100%;
  }}
  .kicker {{
    font-family: 'Liberation Mono', monospace;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    color: #0f766e;
    margin-bottom: 14px;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .dot {{
    width: 11px;
    height: 11px;
    border-radius: 50%;
    background: #0f766e;
    display: inline-block;
  }}
  h1 {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 62px;
    line-height: 1.02;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #111827;
    margin-bottom: 18px;
  }}
  .sub {{
    font-family: 'Bitstream Charter', 'Liberation Serif', Georgia, serif;
    font-size: 24px;
    line-height: 1.35;
    color: #4b5563;
    margin-bottom: 22px;
  }}
  .frontier-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: 'Liberation Mono', monospace;
    font-size: 13px;
    color: #111827;
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 999px;
    padding: 6px 14px;
    margin-bottom: 14px;
  }}
  .frontier-pill strong {{ color: #0f766e; }}
  .stats {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 20px;
  }}
  .stat {{
    background: #ffffff;
    border: 1.5px solid #e5e7eb;
    border-radius: 12px;
    padding: 13px 14px;
  }}
  .stat-lbl {{
    font-family: 'Liberation Mono', monospace;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #6b7280;
  }}
  .stat-val {{
    font-family: 'Liberation Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    margin-top: 4px;
  }}
  .rust {{ color: #c2410c; }}
  .teal {{ color: #0f766e; }}
  .byline {{
    font-family: 'Liberation Mono', monospace;
    font-size: 14px;
    color: #4b5563;
    border-top: 1.5px solid #e5e7eb;
    padding-top: 16px;
    display: flex;
    justify-content: space-between;
  }}
  .byline strong {{ color: #111827; }}
  .chart-card {{
    background: #ffffff;
    border: 1.5px solid #e5e7eb;
    border-radius: 16px;
    padding: 22px 22px 16px 22px;
    box-shadow: 0 8px 24px rgba(17, 24, 39, 0.06);
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .chart-top {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 8px;
  }}
  .chart-title {{
    font-family: 'Liberation Mono', monospace;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #111827;
  }}
  .chart-legend {{
    font-family: 'Liberation Mono', monospace;
    font-size: 11.5px;
    color: #6b7280;
  }}
  .chart-wrap {{
    flex: 1;
    display: flex;
    align-items: center;
  }}
  .chart-foot {{
    font-size: 12.5px;
    color: #4b5563;
    border-top: 1px solid #f1f5f9;
    padding-top: 10px;
    margin-top: 4px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="left">
      <div>
        <div class="kicker"><span class="dot"></span>Live Day-0 AI Gap Tracker · {esc(date_badge)}</div>
        <h1>The Dulling Index</h1>
        <p class="sub">Are AI labs holding back or throttling public models, and by how much?</p>
      </div>
      <div>
        <div class="frontier-pill">
          <span>#1 Epoch ECI:</span>
          <strong>{esc(top_model)} ({top_eci:.1f})</strong>
        </div>
        <div class="stats">
          <div class="stat">
            <div class="stat-lbl">2026 H2 DI</div>
            <div class="stat-val rust">{di_last:.2f}</div>
          </div>
          <div class="stat">
            <div class="stat-lbl">Pure SWE</div>
            <div class="stat-val rust">{pure_swe:.2f}</div>
          </div>
          <div class="stat">
            <div class="stat-lbl">Pure AI R&amp;D</div>
            <div class="stat-val teal">{pure_rd:.2f}</div>
          </div>
        </div>
        <div class="byline">
          <span>By <strong>Leonard Engmann</strong></span>
          <span>Epoch ECI + {data["release_lags"]["summary"]["total_models"]} Model Timelines</span>
        </div>
      </div>
    </div>

    <div class="chart-card">
      <div class="chart-top" style="white-space: nowrap; gap: 10px;">
        <span class="chart-title" style="font-size: 12px;">Per-Lab Residual (T - C)</span>
        <span class="chart-legend" style="font-size: 11px;">Solid: Closed · Dashed: Open</span>
      </div>
      <div class="chart-wrap">
        {chart_svg}
      </div>
      <div class="chart-foot">
        <strong>0 = Parity.</strong> Closed US labs vs. open-weight controls on Epoch ECI ({esc(top_model)} coding evals pending).
      </div>
    </div>
  </div>
</body>
</html>
"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_doc)
        tmp_html = Path(f.name)

    cmd = [
        "google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--window-size=1200,630",
        f"--screenshot={OUT_PNG}",
        tmp_html.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    tmp_html.unlink(missing_ok=True)
    if res.returncode != 0:
        raise RuntimeError(f"Chrome screenshot failed:\n{res.stderr}")
    print(f"Built {OUT_PNG} ({OUT_PNG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
