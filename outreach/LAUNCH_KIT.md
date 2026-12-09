# Lame Duck Models: Launch & Living Distribution Kit

**Author:** Leonard Engmann  
**Live Interactive Tracker:** https://callmeloui.github.io/lame-duck-models/  
**5-Page Public Brief (PDF):** https://callmeloui.github.io/lame-duck-models/paper.pdf  
**GitHub Repo & Data:** https://github.com/callmeloui/lame-duck-models  
**Auto-Refresh Cadence:** Weekly every Monday at 14:00 UTC via GitHub Actions (`.github/workflows/refresh-data.yml`)

> **Core Positioning Rule:** Never pitch this as "Proof that Lab X is sabotaging us." Pitch it as a **live, falsifiable public tracker** for the internal-external capability gap. The numbers right now are more interesting and credible than any rumor: Pure AI R&D (`0.90`) shows no dulling yet, Pure SWE (`0.43`) drives the late-2026 dip, and the dip shows up at OpenAI and Google DeepMind rather than Anthropic or open-weight controls. Letting the next 30 to 60 days of fresh Epoch evals settle the question is what makes people bookmark and cite it.

---

## 1. LinkedIn Post (Pair with Native 5-Page PDF Carousel)

> **Posting Tip:** Upload `site/paper.pdf` directly as a LinkedIn Document Post (so readers can swipe all 5 pages inside the feed). Put the interactive tracker and GitHub URLs in the **first comment** right after posting.

**Post Body:**

Everyone in AI right now is guessing whether frontier labs are holding back their best models, or shipping quietly weakened "lame duck" versions to the public while running stronger internal checkpoints to accelerate their own research.

In just the last three weeks:
- METR estimated a 1.9x internal AI R&D speedup at Anthropic (higher than public system cards because unreleased checkpoints were excluded).
- OpenAI reported internal research agents hitting 46% zero-intervention success on 2 to 4 hour tasks, with median researcher agent spend jumping to $2,400/day.
- Anthropic paused broad frontier launches and delayed its next pretraining run by 6+ weeks.
- Dwarkesh Patel proposed requiring 90 days of public deployment before labs can use a model for recursive self-improvement.
- The NSA issued an urgent post-quantum warning and vetted unreleased models before launch.
- Even in China's open-weight ecosystem, MiniMax delayed M4 weights while shipping a cyber-attenuated public API.

Instead of guessing from press releases, I built a live, open tracker directly on Epoch AI's public ECI and Cyber ECI data. It refreshes automatically every week.

Here is what the actual 2024 to 2026 numbers show today (swipe through the 5-page brief below):

1. Release holdbacks went industry-wide in 2026. Across 34 audited models, 29 omit an exact pre-deployment eval date, 3 flagship models were withheld or canceled outright (Claude Mythos Preview, GPT-6.1 Astra, MiniMax M4), and 3 more sat behind 13-day restricted cyber previews (GPT-5.6 Sol, Gemini 4 Argon, Gemini 4 Carbon).
2. The combined AI R&D + SWE "Dulling Index" held near parity (0.87 to 1.03) for two years, then dipped to 0.60 in 2026 H2 (90% CI [0.32, 1.01]).
3. The plot twist when you disaggregate: Pure ML research benchmarks (0.90) show no dulling yet. Software engineering benchmarks (0.43) drive the entire drop.
4. Even bigger surprise per lab: Open-weight leaders (DeepSeek V4.1 Flash +4.2, Qwen4-Max +1.1) and Anthropic (Claude Fable 5.2 +1.1) sit above parity on the combined basket. The steep late-2026 drop is at OpenAI (GPT-6.2 Astra -7.0) and Google DeepMind (Gemini 4 Neon -7.5).
5. Does the metric actually catch real holdbacks? Yes. Tested on Epoch's official Cyber ECI during Anthropic's Q2 Mythos Preview holdback, the per-lab Dulling Index fired sharply (-2.70 local DI, +9.88 pt withheld gap).

Caveat: Mid-November releases still have sparse external SWE eval coverage, which is why the 90% CI still barely touches 1.01. Over the next 30 to 60 days, as new Epoch evals land, this live tracker will show whether that gap was just early-launch sparsity or a real, lasting split.

Interactive explorer (re-basket benchmarks live and compare labs) + full code/data in the first comment.

**First Comment:**

Interactive live tracker (updates weekly from Epoch AI): https://callmeloui.github.io/lame-duck-models/
5-page PDF brief: https://callmeloui.github.io/lame-duck-models/paper.pdf
Reproducible Python code & source-linked dataset: https://github.com/callmeloui/lame-duck-models

---

## 2. Substack & LessWrong / AI Alignment Forum Post

**Title:** Lame Duck Models: A Live Public Tracker for Internal-External Capability Gaps (on Epoch ECI)

**Subtitle:** Everyone is debating whether labs are holding back or dulling frontier R&D models. Here is what the real 2024 to 2026 data shows today, why per-lab tracking matters, and what to watch over the next 60 days.

**Body:**

Over the past three weeks, the gap between what frontier labs run internally and what they ship publicly has moved to the center of the AI debate.

METR's November audit of Anthropic estimated an internal AI R&D speedup of roughly 1.9x (range 1.5x to 2.8x), explicitly higher than public system-card numbers because unreleased internal checkpoints were excluded. On November 18, OpenAI reported in *Research acceleration: The jagged frontier* that internal agents doubled zero-intervention success on 2 to 4 hour research tasks from 23% to 46% between March and October 2026, with median researcher agent spend hitting $2,400/day. On November 30, Dario Amodei paused broad frontier releases and pushed Anthropic's next pretraining run by at least six weeks. On December 2, Dwarkesh Patel argued labs should not run recursive self-improvement on secret checkpoints until those models have been publicly deployed for 90 days. Meanwhile, the NSA began screening unreleased models over cryptography concerns, and Chinese lab MiniMax withheld M4 open weights while shipping a cyber-attenuated public API.

That raises a practical question for outsiders: **even when a lab releases a model publicly, how can anyone without insider access tell whether it matches the internal research model, or is a delayed and quietly dulled "lame duck" substitute?**

I built a reproducible, live-updating outside-in audit directly on Epoch AI's public ECI and Cyber ECI datasets to test this continuously:

- **Interactive workbench (auto-refreshes weekly from Epoch AI):** https://callmeloui.github.io/lame-duck-models/
- **5-page illustrated PDF brief:** https://callmeloui.github.io/lame-duck-models/paper.pdf
- **Zero-dependency Python pipeline & CSVs:** https://github.com/callmeloui/lame-duck-models

### Signal 1: Release-Lag Forensics (34 Audited Models)

Every timestamp in `data/release_lags.csv` links directly to a primary source, and missing dates stay explicit nulls rather than guesses. Two patterns stand out:

1. **A wide disclosure gap:** 29 of 34 frontier and open-weight releases omit an exact public pre-deployment evaluation date. Where METR did publish dates for Anthropic's Claude 5.x series, the eval-to-GA window stretched from 14 days (Opus 5.5, Sep) to 47 days (Claude Fable 5.2, Nov).
2. **Holdbacks and 13-day gated previews spread across the whole industry in 2026:** Three flagship models were withheld or canceled outright (`Claude Mythos Preview`, `GPT-6.1 Astra`, `MiniMax M4`), and three more sat behind 13-day restricted cyber previews before GA (`GPT-5.6 Sol`, `Gemini 4 Argon`, `Gemini 4 Carbon`).

### Signal 2: The Dulling Index (Fixed-EDI IRT + 300-Draw Joint Bootstrap)

To check for selective capability degradation on public weights, we follow Epoch AI's official domain-ECI method: hold benchmark difficulties (`edi`) and slopes fixed from the general ECI fit, drop saturated observations outside `[5%, 95%]`, require at least 2 non-saturated benchmarks per basket, and take the ratio of half-year frontier gains:

`Dulling Index(t) = Delta ECI_Treatment(t) / Delta ECI_Control(t)`

Where `1.00` is parity and `< 0.80` enters our alert zone. Shaded ribbons propagate 300 joint bootstrap draws combining Epoch's `eci_bootstraps.json` parameter samples with benchmark resampling.

### Four Findings That Surprised Me

**1. The combined dip (0.60) is driven by Pure SWE (0.43), not Pure AI R&D (0.90).**  
After four half-years near parity (`0.99`, `0.87`, `0.98`, `1.03`), the combined 10-benchmark AI R&D + SWE Dulling Index dips to `0.60` in 2026 H2 (`90% CI [0.32, 1.01]`, `T - C = -4.45`). Disaggregating is critical: on the 4 pure ML research benchmarks alone (`PostTrainBench`, `WeirdML`, `WeirdML v3`, `METR Time Horizons`), public frontier models are still at parity (`DI = 0.90`, `T - C = +0.91`). Software engineering benchmarks alone (`0.43`, `T - C = -5.37`) drive the entire drop. Dropping all 5 games/planning benchmarks from the control basket deepens the gap to `-6.27` (`DI = 0.56`), so it is not a games-control artifact.

*(Insert screenshot of Figure 2 / Sub-Basket Disaggregation here)*

**2. Per-lab tracking flips the rumor mill.**  
Right now, online speculation focuses heavily on Anthropic holding back or sabotaging AI research. On the combined basket, however, **Anthropic (`Claude Fable 5.2`, `T - C = +1.06`, `DI = 0.83`) and open-weight controls (`DeepSeek V4.1 Flash +4.18`, `Qwen4-Max +1.09`) stay above parity**. The sharp late-2026 negative residuals show up at **OpenAI (`GPT-6.2 Astra`, `-6.95`, `DI = 0.74`)** and **Google DeepMind (`Gemini 4 Neon`, `-7.46`, `DI = 0.73`)**.

*(Insert screenshot of Figure 3: Per-Lab Comparison here)*

**3. The detector passes a real 2026 positive control, and proves why per-lab tracking is mandatory.**  
On Epoch AI's official Cyber ECI during Anthropic's Q2 2026 *Mythos Preview* holdback, public `Opus 4.6 -> Opus 4.7` dropped `-3.05` Cyber ECI while General ECI rose `+1.13` (local Dulling Index `-2.70`, `-4.18 pt` Cyber minus General swing, `+9.88 pt` withheld gap behind Project Glasswing). Crucially, the **industry-wide** Cyber Dulling Index missed this holdback completely (`1.67` in 2026 H1) because OpenAI shipped `GPT-5.5` freely. Industry averages hide single-lab holdbacks; per-lab curves catch them.

*(Insert screenshot of Figure 4: Anthropic Cyber ECI Positive Control here)*

**4. Why this is a live 60-day test, not a final verdict.**  
The 2026 H2 90% CI (`[0.32, 1.01]`) still barely touches parity because mid-November releases (`GPT-6.2 Astra`, `Gemini 4 Neon`, `Claude Fable 5.2`) currently have only 2 to 3 non-saturated external treatment scores in Epoch's snapshot (and `Fable 5.2` has only 1 SWE score so far, excluding it from the Pure SWE slice). Because the GitHub repository now auto-refreshes weekly from Epoch AI's archive, we can watch in public over the next 30 to 60 days whether the OpenAI and DeepMind SWE gaps heal as independent evals land or persist into early 2027.

Feedback, redteaming, and PRs adding verified release timestamps to `data/release_lags.csv` are very welcome.

---

## 3. Hacker News (`Show HN`)

**Title:** `Show HN: Lame Duck Models - Live tracker for AI model holdbacks on Epoch ECI`  
**URL:** `https://callmeloui.github.io/lame-duck-models/`

**First Comment (Post immediately after submission):**

Hi HN, I built this as a reproducible, outside-in tracker for the internal-external AI capability gap that came up heavily in last week's Dwarkesh Patel / Dario Amodei threads.

The repo pulls Epoch AI's public ECI and Cyber ECI datasets (CC BY 4.0), runs a fixed-difficulty IRT domain refit in pure Python 3.12 stdlib (zero pip dependencies), computes 300-draw joint bootstraps over Epoch's `eci_bootstraps.json` + benchmark resampling, and deploys a zero-backend static site + auto-generated 5-page PDF brief via GitHub Pages. A weekly GitHub Action refreshes everything automatically when Epoch publishes new evals.

A few things you can play with in the browser:
- Figure 1: Overhang simulator anchored to the empirical reasoning-era ECI slope (16.4 pts/yr), METR's Nov 2026 1.9x speedup, and our live 2026 H2 Dulling Index (0.60).
- Figure 2: 34 source-linked 2024-2026 model timelines with explicit nulls (never guessed) and a "Withheld / Gated" filter covering Claude Mythos Preview, GPT-6.1 Astra (canceled Sep 28), MiniMax M4 (open weights delayed Dec 3-7), and the 13-day restricted cyber previews (GPT-5.6 Sol, Gemini 4 Argon, Gemini 4 Carbon). Click any row for primary source URLs.
- Figure 3: Live client-side IRT re-basketing (click any benchmark chip to move it between Treatment / Control / Excluded), one-click sub-basket presets (Pure AI R&D = 0.90 vs. Pure SWE = 0.43), a multi-select Per-Lab Comparison tab, and the 2026 Cyber ECI positive control (Anthropic's Q2 Mythos holdback).

Honest caveat: the 2026 H2 combined 90% CI is `[0.32, 1.01]`, barely touching parity because mid-Nov models still have sparse external SWE evals. The main reason I set up weekly auto-refreshing is to see whether the OpenAI (-7.0) and DeepMind (-7.5) SWE residuals close or stick over the next 60 days.

Code & raw CSVs: https://github.com/callmeloui/lame-duck-models

---

## 4. X / Twitter Thread (6 Posts)

**Post 1 (Hook + Screenshot of Figure 3 Per-Lab Comparison):**  
Everyone is guessing whether AI labs are holding back frontier models or shipping quietly dulled "lame duck" APIs while speeding up internal research.

I built a live public tracker on Epoch AI's ECI data (auto-refreshes weekly) to test it with numbers instead of vibes.

The results flipped my expectations. Thread (1/6):  
https://callmeloui.github.io/lame-duck-models/

**Post 2 (The 2026 Holdback Pattern):**  
First, release holdbacks went industry-wide in 2026. Auditing 34 source-linked timelines:
- 3 full holdbacks / cancellations (GA = null): Claude Mythos Preview, GPT-6.1 Astra, MiniMax M4 (open weights delayed + cyber-attenuated API)
- 3 restricted 13-day cyber previews: GPT-5.6 Sol, Gemini 4 Argon, Gemini 4 Carbon
- 29/34 models omit exact pre-deployment eval dates (2/6)

**Post 3 (Combined vs. Pure AI R&D vs. Pure SWE):**  
Next, I split Epoch's 57-benchmark ECI into AI R&D + SWE vs. General Math/Science/Reasoning (5%-95% saturation filter, 300-draw joint bootstrap).

For 2 years, the "Dulling Index" sat near 1.00 (parity). In 2026 H2 it dropped to 0.60 [0.32, 1.01].

Crucial split:
- Pure AI R&D only: 0.90 (+0.91 pts) -> NO dulling signal yet
- Pure SWE only: 0.43 (-5.37 pts) -> drives the whole dip (3/6)

**Post 4 (The Per-Lab Surprise):**  
People keep speculating that Anthropic is sabotaging public AI research.

Right now the per-lab numbers say the opposite on the combined basket:
- DeepSeek V4.1 Flash: +4.2 (DI 2.52)
- Alibaba Qwen4-Max: +1.1 (DI 1.32)
- Anthropic Fable 5.2: +1.1 (DI 0.83)
- OpenAI GPT-6.2 Astra: -7.0 (DI 0.74)
- DeepMind Gemini 4 Neon: -7.5 (DI 0.73) (4/6)

**Post 5 (Positive Control + Screenshot of Figure 4 Cyber ECI):**  
Does this metric actually catch real holdbacks?

Tested on Epoch's official Cyber ECI during Anthropic's Q2 Mythos Preview holdback:
Public Opus 4.6 -> 4.7 fell -3.05 Cyber ECI even as General ECI rose +1.13 (local DI = -2.70, withheld Mythos +9.88 pts ahead).

Industry averages missed it (1.67) because OpenAI shipped GPT-5.5 freely. Per-lab tracking caught it cleanly. (5/6)

**Post 6 (Living 60-Day Test + Links):**  
Important caveat: mid-Nov models still have sparse external SWE evals, which is why the 90% CI still touches 1.01.

Because the repo auto-refreshes weekly from Epoch AI, the next 60 days will show whether OpenAI and DeepMind's SWE lag closes or sticks.

Interactive workbench: https://callmeloui.github.io/lame-duck-models/
5-page PDF brief: https://callmeloui.github.io/lame-duck-models/paper.pdf
GitHub: https://github.com/callmeloui/lame-duck-models (6/6)

---

## 5. Reddit Posts

### A. `r/LocalLLaMA`
**Title:** Open-weight models (DeepSeek, Qwen) still outpace their general ECI on coding/R&D, while OpenAI and DeepMind just plunged -7 pts in late 2026 (live Epoch ECI tracker)

**Body:**  
With MiniMax delaying M4 open weights this week (and DeepSeek briefly posting a policy saying it might withhold future frontier weights), I wanted to see how open-weight models actually compare to closed US labs on R&D and coding benchmarks relative to general reasoning.

Built an open, weekly-updating tracker on Epoch AI's ECI data: https://callmeloui.github.io/lame-duck-models/ (5-page PDF: https://callmeloui.github.io/lame-duck-models/paper.pdf, repo: https://github.com/callmeloui/lame-duck-models).

Looking at within-lab `Treatment (AI R&D + SWE) minus Control (Math/Reasoning/Science)` residuals on non-saturated `[5%, 95%]` scores:
- `DeepSeek V4.1 Flash`: `+4.18` (2026 H1->H2 Dulling Index: `2.52`)
- `Qwen4-Max`: `+1.09` (`DI: 1.32`)
- `Claude Fable 5.2`: `+1.06` (`DI: 0.83`)
- `GPT-6.2 Astra`: `-6.95` (`DI: 0.74`)
- `Gemini 4 Neon`: `-7.46` (`DI: 0.73`)

Caveat: November releases still have sparse SWE eval coverage (`Fable 5.2` only has 1 SWE score in Epoch's Dec 9 snapshot), so this could partially be eval lag. The tracker refreshes every Monday from Epoch AI so we can see if open weights keep their coding edge or if MiniMax M4 marks a turning point.

### B. `r/MachineLearning`
**Title:** [P] Lame Duck Models: Fixed-EDI IRT refitting + 300-draw joint bootstrap to detect selective capability withholding on Epoch AI's ECI (zero-dependency Python + live web tool)

**Body:**  
Sharing a reproducible empirical audit built on Epoch AI's public ECI and Cyber ECI datasets (CC BY 4.0): https://callmeloui.github.io/lame-duck-models/ (repo: https://github.com/callmeloui/lame-duck-models, 5-page brief PDF: https://callmeloui.github.io/lame-duck-models/paper.pdf).

Methodology:
- Holds Epoch's official general-ECI benchmark difficulties (`edi`) and slopes fixed.
- Strictly filters out saturated observations outside `[0.05, 0.95]` before fitting and requires `>= 2` distinct non-saturated benchmarks per basket.
- Propagates both Epoch's parameter draws (`eci_bootstraps.json`) and benchmark-basket resampling (`B=300`, 90% CIs).
- Validated on a confirmed 2026 positive control (Anthropic's Q2 Mythos Preview Cyber ECI holdback: `-2.70` within-lab DI, `+9.88` withheld overhang, completely masked in industry-wide averages).

Key empirical takeaway: 2026 H2 combined DI is `0.60 [0.32, 1.01]`, cleanly separating into Pure AI R&D (`0.90 [0.74, 1.47]`, no dulling) vs. Pure SWE (`0.43 [0.35, 1.22]`), concentrated in OpenAI and Google DeepMind's Nov 2026 releases. Feedback on the IRT refit, basket definitions, or confounders is welcome.

---

## 6. Short Direct Outreach Emails / DMs (4 Lines Each)

### To Epoch AI (`contact@epoch.ai` or ECI researchers)
**Subject:** Built a live per-lab "Dulling Index" tracker on Epoch ECI + Cyber ECI

Hi Epoch team,  
I built an open, weekly-refreshing tracker directly on your public ECI, `eci_bootstraps.json`, and Cyber ECI datasets to measure potential internal-external capability gaps and selective domain dulling across labs (following your fixed-EDI, 5%-95% saturation protocol): https://callmeloui.github.io/lame-duck-models/ (5-page brief: https://callmeloui.github.io/lame-duck-models/paper.pdf).  
One fun validation: your Cyber ECI cleanly detects Anthropic's Q2 Mythos holdback within-lab (`DI = -2.70`, `+9.88` gap) even though the industry-wide average masks it completely.  
Would love any quick feedback or redteaming if anyone on the benchmarking team takes a look!  
Best,  
Leonard Engmann

### To Zvi Mowshowitz (*Don't Worry About the Vase*)
**Subject:** Live public "Dulling Index" tracker on Epoch ECI (for the Dwarkesh / Amodei internal-external gap debate)

Hi Zvi,  
Following last week's Amodei / Dwarkesh / METR 1.9x threads, I put together an open, weekly-updating tracker on Epoch AI's ECI + Cyber ECI data plus 34 source-linked 2024-2026 model timelines (including GPT-6.1 Astra, Mythos, Fairwind previews, and MiniMax M4): https://callmeloui.github.io/lame-duck-models/ (5-page PDF: https://callmeloui.github.io/lame-duck-models/paper.pdf).  
Main surprise: Pure AI R&D (`0.90`) shows no dulling yet; Pure SWE (`0.43`) drives the 2026 H2 dip, concentrated at OpenAI (`-7.0`) and DeepMind (`-7.5`) rather than Anthropic (`+1.1`) or DeepSeek (`+4.2`).  
Passing along in case it is useful for your weekly roundup!  
Best,  
Leonard Engmann

### To Nathan Lambert (*Interconnects*) / Jack Clark (*Import AI*) / Transformer News
**Subject:** Live tracker: 2026 model holdbacks (incl. MiniMax M4) + Per-Lab SWE/R&D Dulling Index

Hi [Name],  
With MiniMax holding back M4 open weights this week after GPT-6.1 Astra, Mythos, and Google's Fairwind previews, I built a live, reproducible tracker on Epoch AI's ECI data comparing closed US labs against DeepSeek and Qwen: https://callmeloui.github.io/lame-duck-models/ (5-page brief: https://callmeloui.github.io/lame-duck-models/paper.pdf).  
Right now open-weight leaders (`DeepSeek V4.1 Flash +4.2`, `Qwen4-Max +1.1`) sit positive while OpenAI (`-7.0`) and DeepMind (`-7.5`) dip sharply on SWE benchmarks, and the repo auto-refreshes weekly so we can see if that gap closes as more evals land.  
Sharing in case it fits an upcoming issue.  
Best,  
Leonard Engmann

---

## 7. 30-Day Living Tracker Playbook (Keeping Momentum Alive)

1. **Automated Mondays:** GitHub Actions (`.github/workflows/refresh-data.yml`) pulls fresh Epoch AI archives every Monday at 14:00 UTC, rebuilds `site/data.json` and `site/paper.pdf`, and redeploys automatically whenever Epoch adds new scores.
2. **Manual New-Model Timestamps:** Whenever a lab announces a new model, restricted preview, or holdback, add one verified row to `data/release_lags.csv` and push to `main` (or run `bash scripts/refresh_epoch_data.sh`).
3. **Monthly "Scoreboard Check-In" Posts (Jan 2027, Feb 2027...):** Every 30 days, post a 3-bullet update on LinkedIn, X, and LessWrong answering one crisp question: *"Did the OpenAI (`-7.0`) and DeepMind (`-7.5`) SWE gap heal once full Epoch evals landed, or did Anthropic's `Fable 5.2` join them once it got >=2 SWE benchmarks?"* That turns a one-off post into a cited ongoing benchmark.
