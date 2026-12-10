#!/usr/bin/env bash
# refresh_epoch_data.sh - Pull latest Epoch AI ECI & Cyber ECI datasets,
# rebuild site/data.json and site/paper.pdf, and print a live diff summary.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
RAW_DIR="$ROOT_DIR/data/raw"
CYBER_DIR="$RAW_DIR/cyber"

mkdir -p "$RAW_DIR" "$CYBER_DIR"

# Snapshot previous metrics if data.json exists
PREV_SUMMARY=""
if [[ -f "$ROOT_DIR/site/data.json" ]]; then
  PREV_SUMMARY="$(python3 -c '
import json
d = json.load(open("'"$ROOT_DIR"'/site/data.json"))
last = d["dulling_index"]["rd_trajectory"][-1]
pl = d["dulling_index"]["per_lab"]
print(f"Combined 2026 H2 DI={last[\"dulling_index\"]:.3f} (gap={last[\"gap\"]:+.2f}) | " +
      ", ".join(f"{k}:{v[\"latest_gap\"]:+.2f}" for k,v in pl.items() if v.get("latest_gap") is not None))
')"
fi

echo "[1/4] Downloading latest Epoch AI benchmark_data.zip..."
curl -fsSL "https://epoch.ai/data/benchmark_data.zip" -o "$RAW_DIR/benchmark_data.zip"
python3 -c '
import zipfile, pathlib
z = zipfile.ZipFile("'"$RAW_DIR"'/benchmark_data.zip")
out = pathlib.Path("'"$RAW_DIR"'")
for m in z.namelist():
    if m.startswith("epoch_capabilities_index/") or m in ("benchmark_metadata.csv",):
        z.extract(m, out)
print("Extracted Epoch ECI archive into data/raw/")
'

echo "[2/4] Downloading latest Epoch AI Cyber ECI CSVs..."
for fname in eci_scores.csv edi_scores.csv processed_data_for_eci.csv; do
  curl -fsSL "https://epoch.ai/data/cyber/$fname" -o "$CYBER_DIR/$fname"
done

echo "[3/4] Running IRT + B=300 bootstrap pipeline (scripts/build_site_data.py)..."
python3 "$ROOT_DIR/scripts/build_site_data.py"

if command -v google-chrome >/dev/null 2>&1; then
  echo "[4/4] Rebuilding 5-page public brief PDF and 1200x630 OpenGraph preview PNG..."
  python3 "$ROOT_DIR/paper/build_brief_pdf.py"
  python3 "$ROOT_DIR/scripts/build_og_image.py"
else
  echo "[4/4] Skipping PDF and OG preview rebuild (google-chrome not found on PATH)."
fi

NEW_SUMMARY="$(python3 -c '
import json
d = json.load(open("'"$ROOT_DIR"'/site/data.json"))
last = d["dulling_index"]["rd_trajectory"][-1]
pl = d["dulling_index"]["per_lab"]
print(f"Combined 2026 H2 DI={last[\"dulling_index\"]:.3f} (gap={last[\"gap\"]:+.2f}) | " +
      ", ".join(f"{k}:{v[\"latest_gap\"]:+.2f}" for k,v in pl.items() if v.get("latest_gap") is not None))
')"

echo ""
echo "=============================================================================="
echo "LIVE REFRESH SUMMARY"
echo "=============================================================================="
if [[ -n "$PREV_SUMMARY" ]]; then
  echo "BEFORE: $PREV_SUMMARY"
fi
echo "AFTER : $NEW_SUMMARY"
echo "=============================================================================="
