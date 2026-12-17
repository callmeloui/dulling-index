#!/usr/bin/env python3
"""
build_rss_feed.py - Generates a standards-compliant RSS 2.0 feed (site/feed.xml)
from data/updates_log.json so readers, journalists, and researchers can subscribe
to weekly Epoch AI refreshes of The Dulling Index.

Zero external dependencies (Python 3.12 stdlib only).
"""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent.parent
UPDATES_JSON = ROOT / "data" / "updates_log.json"
OUT_RSS = ROOT / "site" / "feed.xml"
SITE_URL = "https://callmeloui.github.io/dulling-index/"
FEED_URL = f"{SITE_URL}feed.xml"


def xml_esc(s: Any) -> str:
    return html.escape(str(s if s is not None else ""), quote=True)


def rfc2822_date(iso_date: str) -> str:
    d = dt.date.fromisoformat(iso_date[:10])
    ts = dt.datetime(d.year, d.month, d.day, 14, 0, 0, tzinfo=dt.timezone.utc)
    return email.utils.format_datetime(ts)


def main() -> None:
    entries = json.loads(UPDATES_JSON.read_text(encoding="utf-8")) if UPDATES_JSON.exists() else []
    now_rfc = email.utils.format_datetime(dt.datetime.now(dt.timezone.utc))

    items_xml: list[str] = []
    for idx, entry in enumerate(entries[:25]):
        date_str = entry.get("date", "2026-12-17")
        badge = entry.get("status_badge", "Weekly Update")
        headline = entry.get("headline", "The Dulling Index weekly update")
        bullets = entry.get("what_changed") or []
        plain = entry.get("what_it_means") or ""
        snap = entry.get("metrics_snapshot") or {}

        title = f"[{date_str}] {headline}"
        guid = f"{SITE_URL}#update-{date_str}-{idx}"
        link = f"{SITE_URL}#overview"

        parts = [f"<p><strong>Status:</strong> {html.escape(badge)}</p>"]
        if snap.get("combined_di") is not None:
            parts.append(
                f"<p><strong>Snapshot:</strong> Combined DI {snap['combined_di']:.2f} "
                f"(Pure AI R&amp;D {snap.get('pure_rd_di', 0):.2f}, "
                f"Pure SWE {snap.get('pure_swe_di', 0):.2f}) · "
                f"{snap.get('withheld_models', 4)} confirmed holdbacks</p>"
            )
        if bullets:
            li_html = "".join(f"<li>{html.escape(b)}</li>" for b in bullets)
            parts.append(f"<ul>{li_html}</ul>")
        if plain:
            parts.append(f"<p><strong>Plain English:</strong> {html.escape(plain)}</p>")
        parts.append(
            f'<p><a href="{SITE_URL}">Open interactive tracker</a> · '
            f'<a href="{SITE_URL}paper.pdf">Read 5-page PDF brief</a></p>'
        )
        desc_html = "\n".join(parts)

        items_xml.append(
            "    <item>\n"
            f"      <title>{xml_esc(title)}</title>\n"
            f"      <link>{xml_esc(link)}</link>\n"
            f"      <guid isPermaLink=\"false\">{xml_esc(guid)}</guid>\n"
            f"      <pubDate>{rfc2822_date(date_str)}</pubDate>\n"
            f"      <description><![CDATA[{desc_html}]]></description>\n"
            "    </item>"
        )

    rss_doc = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "  <channel>",
        "    <title>The Dulling Index - Live Public/Private AI Gap Tracker</title>",
        f"    <link>{SITE_URL}</link>",
        f'    <atom:link href="{FEED_URL}" rel="self" type="application/rss+xml" />',
        "    <description>Weekly Epoch AI ECI refreshes tracking whether frontier AI labs hold back or throttle public models, by Leonard Engmann.</description>",
        "    <language>en-us</language>",
        f"    <lastBuildDate>{now_rfc}</lastBuildDate>",
        *items_xml,
        "  </channel>",
        "</rss>",
        "",
    ])

    assert "\u2014" not in rss_doc and "&mdash;" not in rss_doc.lower(), "Em dash detected in RSS feed"
    OUT_RSS.write_text(rss_doc, encoding="utf-8")
    print(f"Built {OUT_RSS} ({len(entries[:25])} entries, {OUT_RSS.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
