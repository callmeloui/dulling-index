# Lame Duck Models

**Outside-In Capability Transparency Under Recursive Self-Improvement**

Reproducible data pipeline, interactive web publication, and working paper implementing two observable outside-in signals built on [Epoch AI's](https://epoch.ai/eci) Capabilities Index (ECI) infrastructure:

1. **Release-Lag Forensics (`L(t)`)** — Source-linked training-cutoff, external pre-deployment evaluation, preview, and general-availability timestamps across 2024–2026 frontier models and open-weight controls (`data/release_lags.csv`).
2. **The Dulling Index (`ΔECI_Treatment / ΔECI_Control`)** — Bootstrapped domain-specific ECI trajectories comparing AI R&D / Frontier SWE benchmarks against a General Reasoning / Math / Knowledge control basket, validated against Epoch AI's official **Cyber ECI** during Anthropic's Q2 2026 *Claude Mythos Preview* holdback.

---

## Repository Structure

```text
lame-duck-models/
├── data/
│   ├── CODING_RULES.md       # Strict coding protocol & null-handling rules for release_lags.csv
│   ├── release_lags.csv      # 29 hand-coded, source-linked frontier & open-weight timestamps
│   └── raw/                  # Official Epoch AI ECI & Cyber ECI CSVs (CC BY 4.0)
│       ├── benchmark_data.zip
│       ├── epoch_capabilities_index/
│       └── cyber/
├── scripts/
│   └── build_site_data.py    # Pure Python 3.12 IRT/bootstrap pipeline -> site/data.json
├── site/
│   ├── index.html            # Interactive web publication (zero-backend static site)
│   └── data.json             # Generated automatically by scripts/build_site_data.py
└── paper/                    # 4–6 page LaTeX note + compiled PDF
```

---

## Reproducing `site/data.json`

`scripts/build_site_data.py` uses **Python 3.12 standard library only** (zero external dependencies).

```bash
# Refresh Epoch AI raw CSVs (optional — snapshot already included in data/raw/)
curl -sL https://epoch.ai/data/benchmark_data.zip -o data/raw/benchmark_data.zip
unzip -o data/raw/benchmark_data.zip -d data/raw/
curl -sL https://epoch.ai/data/cyber/eci_scores.csv -o data/raw/cyber/eci_scores.csv
curl -sL https://epoch.ai/data/cyber/edi_scores.csv -o data/raw/cyber/edi_scores.csv
curl -sL https://epoch.ai/data/cyber/processed_data_for_eci.csv -o data/raw/cyber/processed_data_for_eci.csv

# Run validation, domain-ECI refits, 300-draw joint bootstrap, and generate site/data.json
python3 scripts/build_site_data.py
```

### Methodological Guarantees
- **No imputed dates**: Undisclosed training cutoffs, pre-deployment eval dates, and withheld GA dates are coded as explicit `null`s in `data/release_lags.csv` and validated by `build_site_data.py`.
- **Epoch Domain-ECI parity**: Benchmark difficulties (`edi`) and slopes (`estimated_slope_scaled`) are held fixed from Epoch's general ECI fit; saturated scores outside `[0.05, 0.95]` are excluded prior to refitting; every domain score requires `>= 2` distinct non-saturated benchmarks.
- **Joint uncertainty bands**: 90% confidence intervals (`[p5, p95]`) propagate both Epoch's benchmark parameter uncertainty (`eci_bootstraps.json`) and benchmark-basket resampling with replacement, accompanied by leave-one-benchmark-out sensitivity diagnostics.

---

## Data Attribution & License

- Benchmark scores, ECI/EDI parameters, and Cyber ECI scores are sourced from **Epoch AI** ([Capabilities & benchmarking](https://epoch.ai/benchmarks/use-this-data), CC BY 4.0).
- Pre-deployment evaluation dates cite primary reports from **METR** ([metr.org](https://metr.org)) and official lab system/model cards.
