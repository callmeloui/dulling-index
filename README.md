# Lame Duck Models

**Live Tracker for the Public/Private AI Gap: Measuring Whether Frontier Labs Hold Back or Throttle Public Models, and by How Much**

By **Leonard Engmann**  
Live Interactive Tracker: https://callmeloui.github.io/lame-duck-models/  
5-Page Public Research Brief (PDF): https://callmeloui.github.io/lame-duck-models/paper.pdf

Reproducible data pipeline, live-updating interactive web publication, and 5-page public research brief implementing two observable outside-in signals built directly on [Epoch AI's](https://epoch.ai/eci) Capabilities Index (ECI) and Cyber ECI datasets:

1. **Release-Lag Forensics (`L(t)`)**: Source-linked training-cutoff, pre-deployment evaluation, restricted preview, and general-availability timestamps across 34 frontier models and open-weight controls (`data/release_lags.csv`), including 2026 holdbacks and gated cyber previews (`Claude Mythos Preview`, `GPT-6.1 Astra`, `MiniMax M4`, `GPT-5.6 Sol`, `Gemini 4 Argon`, `Gemini 4 Carbon`).
2. **The Dulling Index (`Delta ECI_Treatment / Delta ECI_Control`)**: Bootstrapped domain-specific ECI trajectories (`B=300`, 90% CI) comparing AI R&D and software engineering benchmarks against a general math/reasoning/science control basket, with one-click sub-basket disaggregation (`Pure AI R&D` vs. `Pure SWE`), a **Per-Lab Comparison** explorer, and a confirmed 2026 positive control on Epoch AI's official **Cyber ECI** during Anthropic's Q2 *Claude Mythos Preview* holdback.

---

## Live Weekly Auto-Refresh

This repository is set up as a **living public tracker**. Every Monday at 14:00 UTC (and on manual trigger via GitHub Actions), `.github/workflows/refresh-data.yml` pulls fresh Epoch AI ECI and Cyber ECI archives, re-runs the full IRT + 300-draw joint bootstrap pipeline, regenerates `site/paper.pdf`, and redeploys GitHub Pages whenever new benchmark scores or models change the outputs.

To refresh locally in one command:

```bash
bash scripts/refresh_epoch_data.sh
```

---

## Repository Structure

```text
lame-duck-models/
├── .github/workflows/
│   ├── pages.yml                # Static GitHub Pages deploy on push to main
│   └── refresh-data.yml         # Weekly automated Epoch AI pull + rebuild + redeploy
├── data/
│   ├── CODING_RULES.md          # Strict coding protocol & null-handling rules
│   ├── release_lags.csv         # 34 source-linked frontier & open-weight model timelines
│   └── raw/                     # Official Epoch AI ECI & Cyber ECI archives (CC BY 4.0)
├── scripts/
│   ├── build_site_data.py       # Pure Python 3.12 IRT/bootstrap pipeline -> site/data.json
│   └── refresh_epoch_data.sh    # One-command Epoch download + rebuild + live diff
├── site/
│   ├── index.html               # Zero-backend interactive web publication
│   ├── data.json                # Auto-generated analytical payload
│   └── paper.pdf                # Auto-generated 5-page public research brief
├── paper/
│   ├── build_brief_pdf.py       # Generates site/paper.pdf directly from site/data.json
│   └── lame_duck_models_brief.pdf
└── outreach/
    └── LAUNCH_KIT.md            # Ready-to-post copy for LinkedIn, Substack, LessWrong, HN, X, Reddit
```

---

## Reproducing Locally

`scripts/build_site_data.py` uses **Python 3.12 standard library only** (zero external dependencies):

```bash
python3 scripts/build_site_data.py
python3 paper/build_brief_pdf.py   # requires google-chrome & poppler-utils
python3 -m http.server -d site 8000
```

## License & Data Attribution

- Benchmark data: [Epoch AI](https://epoch.ai/benchmarks/use-this-data), licensed under CC BY 4.0.
- Code, release-lag forensics table, and public brief: MIT / CC BY 4.0.
