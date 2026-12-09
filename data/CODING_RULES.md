# Release-Lag Forensics: Coding Rules (`data/release_lags.csv`)

This document defines the strict coding protocol for `data/release_lags.csv`. Every timestamp must trace to a primary public artifact (system card, model card, official API documentation, official release blog, METR/AISI evaluation report, or official Hugging Face/arXiv release). **Missing dates are always coded as explicit nulls (empty CSV cells) — never guessed, interpolated, or copied from unverified third-party aggregators.**

---

## 1. Model Selection Criteria (v1 Cohort)

- **Time window**: 2024-01-01 through 2026-12-09.
- **Closed frontier labs**: OpenAI, Anthropic, Google DeepMind, xAI (flagship / frontier-advancing releases and documented holdbacks).
- **Open-weight controls**: DeepSeek and Alibaba (Qwen) open-weight flagship releases, used as a baseline where weights are published directly without protracted restricted-preview windows.
- **Join key**: `epoch_model_name` must match the exact `Model` string in Epoch AI's `data/raw/epoch_capabilities_index/eci_scores.csv` (or `data/raw/cyber/eci_scores.csv` for limited-access models without a general ECI, such as `Claude Mythos Preview (April)`).

---

## 2. Schema & Column Definitions

| Column | Type | Coding Rule |
|---|---|---|
| `model_id` | string | Stable lowercase slug (`claude-opus-4-7`, `gpt-6-2-astra`). |
| `epoch_model_name` | string | Exact `Model` value in Epoch ECI / Cyber ECI CSVs. |
| `display_name` | string | Clean publication display name. |
| `lab` | enum | One of: `OpenAI`, `Anthropic`, `Google DeepMind`, `xAI`, `DeepSeek`, `Alibaba`. |
| `accessibility` | enum | `Closed weights`, `Limited access`, or `Open weights`. |
| `training_cutoff` | `YYYY-MM-DD` or null | Official knowledge / training-data cutoff stated by the lab in its API docs, system card, or model card. When only `YYYY-MM` is disclosed, code the 1st of that month (`YYYY-MM-01`) **and** set `training_cutoff_precision = month`. Leave empty if not officially disclosed (e.g., DeepSeek models after V3/R1). |
| `training_cutoff_precision` | enum | `day`, `month`, or empty (if `training_cutoff` is null). |
| `training_cutoff_source_url` | URL | Primary URL documenting `training_cutoff`. Required whenever `training_cutoff` is non-null. |
| `pre_deploy_eval_date` | `YYYY-MM-DD` or null | Date on which an independent external pre-deployment safety evaluation (METR, UK AISI, US CAISI) began or recorded its pre-deployment checkpoint observations, **only** when an explicit date or exact offset (e.g., "three weeks prior to release" or "observations from September 23") is stated in the primary report. Leave empty when reports only mention an undated pre-deployment window or post-release testing. |
| `pre_deploy_eval_precision` | enum | `day` (explicit date), `offset_exact` (exact week/day offset stated relative to GA in primary report), `window_start` (start of explicit date range), or empty. |
| `pre_deploy_eval_source_url` | URL | Primary METR / AISI / System Card URL documenting `pre_deploy_eval_date`. |
| `preview_or_api_date` | `YYYY-MM-DD` or null | Date of first public or restricted preview / experimental release prior to GA (e.g., `o1-preview`, `Gemini 2.5 Pro Experimental`, `Claude Mythos Preview` under Project Glasswing, `DeepSeek-V4-Pro Preview`). Leave empty if the model launched directly into GA with no separate preview stage. |
| `preview_or_api_source_url` | URL | Primary announcement or documentation URL for the preview release. |
| `ga_date` | `YYYY-MM-DD` or null | Date of public general availability (public API / consumer launch, or public open-weight upload on Hugging Face). Leave empty (`null`) if the model was explicitly withheld from GA (e.g., `Claude Mythos Preview`). |
| `ga_source_url` | URL | Primary announcement, model card, or Hugging Face release URL for `ga_date`. |
| `withheld_flag` | bool | `true` if the lab explicitly restricted or withheld general availability due to capability/safety concerns; `false` otherwise. |
| `notes` | string | Concise, factual audit trail explaining edge cases, precision caveats, or exact report wording. |

---

## 3. Derived Intervals Computed by `scripts/build_site_data.py`

All intervals are computed strictly from non-null date pairs (returning `null` when either endpoint is missing):

- **`cutoff_to_ga_days`** = `ga_date - training_cutoff` (broadest proxy for training-to-release freshness lag; note that for `month`-precision cutoffs, uncertainty is ±15 days, and post-training/RL reuse of an older base checkpoint inflates this interval — flagged in diagnostics).
- **`eval_to_ga_days`** = `ga_date - pre_deploy_eval_date` (direct pre-deployment holdback / evaluation-to-release lag `L(t)`).
- **`preview_to_ga_days`** = `ga_date - preview_or_api_date` (staged-rollout duration from preview to GA).
- **`cutoff_to_preview_days`** = `preview_or_api_date - training_cutoff` (for withheld or preview-staged models).

---

## 4. Validation Invariants Enforced in Python

`scripts/build_site_data.py` fails fast if any row violates:
1. Every non-null date column must have a corresponding non-empty `https://` source URL.
2. Chronological monotonicity where both dates are present: `training_cutoff <= pre_deploy_eval_date <= ga_date` and `training_cutoff <= preview_or_api_date <= ga_date`.
3. `withheld_flag == true` rows are never averaged into public GA lag medians unless explicitly reported in the withheld cohort.
