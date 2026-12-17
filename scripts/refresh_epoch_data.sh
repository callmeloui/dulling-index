#!/usr/bin/env bash
# refresh_epoch_data.sh - Pull latest Epoch AI ECI & Cyber ECI datasets,
# rebuild site/data.json, auto-record plain-English weekly updates,
# rebuild site/paper.pdf and site/og-preview.png, and print a live diff summary.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW_DIR="$ROOT_DIR/data/raw"
CYBER_DIR="$RAW_DIR/cyber"

mkdir -p "$RAW_DIR" "$CYBER_DIR"

summarize_data() {
  python3 - "$1" <<'PY'
import json, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
last = d["dulling_index"]["rd_trajectory"][-1]
pl = d["dulling_index"]["per_lab"]
di_val = last.get("dulling_index")
gap_val = last.get("gap")
di_str = f"{di_val:.3f}" if di_val is not None else "n/a"
gap_str = f"{gap_val:+.2f}" if gap_val is not None else "n/a"
labs_str = ", ".join(
    f"{k}:{v['latest_gap']:+.2f}"
    for k, v in pl.items()
    if v.get("latest_gap") is not None
)
print(f"Combined {last['period']} DI={di_str} (gap={gap_str}) | {labs_str}")
PY
}

# Snapshot previous metrics & JSON if data.json exists
PREV_SUMMARY=""
PREV_TMP="$(mktemp /tmp/dulling_prev_data.XXXXXX.json)"
trap 'rm -f "$PREV_TMP"' EXIT
if [[ -f "$ROOT_DIR/site/data.json" ]]; then
  cp "$ROOT_DIR/site/data.json" "$PREV_TMP"
  PREV_SUMMARY="$(summarize_data "$ROOT_DIR/site/data.json")"
fi

echo "[1/4] Downloading latest Epoch AI benchmark_data.zip..."
curl -fsSL "https://epoch.ai/data/benchmark_data.zip" -o "$RAW_DIR/benchmark_data.zip"
python3 - "$RAW_DIR/benchmark_data.zip" "$RAW_DIR" <<'PY'
import pathlib, sys, zipfile

z = zipfile.ZipFile(sys.argv[1])
out = pathlib.Path(sys.argv[2])
for m in z.namelist():
    if m.startswith("epoch_capabilities_index/") or m in ("benchmark_metadata.csv",):
        z.extract(m, out)
print("Extracted Epoch ECI archive into data/raw/")
PY

echo "[2/4] Downloading latest Epoch AI Cyber ECI CSVs..."
for fname in eci_scores.csv edi_scores.csv processed_data_for_eci.csv; do
  curl -fsSL "https://epoch.ai/data/cyber/$fname" -o "$CYBER_DIR/$fname"
done

echo "[3/4] Running IRT + B=300 bootstrap pipeline (scripts/build_site_data.py)..."
python3 "$ROOT_DIR/scripts/build_site_data.py"

if [[ -s "$PREV_TMP" ]]; then
  python3 "$ROOT_DIR/scripts/record_weekly_update.py" "$PREV_TMP" "$ROOT_DIR/site/data.json" "$ROOT_DIR/data/updates_log.json"
fi

python3 "$ROOT_DIR/scripts/build_rss_feed.py"

if command -v google-chrome >/dev/null 2>&1; then
  echo "[4/4] Rebuilding 5-page public brief PDF and 1200x630 OpenGraph preview PNG..."
  python3 "$ROOT_DIR/paper/build_brief_pdf.py"
  python3 "$ROOT_DIR/scripts/build_og_image.py"
else
  echo "[4/4] Skipping PDF and OG preview rebuild (google-chrome not found on PATH)."
fi

NEW_SUMMARY="$(summarize_data "$ROOT_DIR/site/data.json")"

echo ""
echo "=============================================================================="
echo "LIVE REFRESH SUMMARY"
echo "=============================================================================="
if [[ -n "$PREV_SUMMARY" ]]; then
  echo "BEFORE: $PREV_SUMMARY"
fi
echo "AFTER : $NEW_SUMMARY"
echo "=============================================================================="
