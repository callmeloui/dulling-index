# The Dulling Index: Launch & Living Distribution Kit

**Author:** Leonard Engmann  
**Live Interactive Tracker:** https://callmeloui.github.io/dulling-index/  
**5-Page Public Brief (PDF):** https://callmeloui.github.io/dulling-index/paper.pdf  
**GitHub Repo & Data:** https://github.com/callmeloui/dulling-index  
**Auto-Refresh Cadence:** Weekly every Monday at 14:00 UTC via GitHub Actions (`.github/workflows/refresh-data.yml`)

> **Core Positioning Rule:** Pitch **The Dulling Index** as a **live, falsifiable tracker for the public/private AI gap**, not an accusation against any lab. Right now the data is more interesting and credible than any rumor: Pure AI R&D (`0.90`) shows no throttling yet, Pure SWE (`0.43`) drives the late-2026 dip, and the drop shows up at OpenAI and Google DeepMind rather than Anthropic or open-weight controls. Letting the next 30 to 60 days of fresh Epoch evals settle the question is what makes people bookmark and cite it.

---

## 1. LinkedIn Post (Short, Scannable, With TL;DR)

> **Posting Tip:** Works either as a **link post** (it now pulls the custom 1200x630 chart preview card automatically; run https://www.linkedin.com/post-inspector/ once if LinkedIn cached the old card) or as a **Document Post** uploading `site/paper.pdf` with the tracker URL in the first comment.

**Post Body (~190 words):**

Everyone in AI is debating whether frontier labs are holding back or throttling public models (especially after June's Claude Fable 5 silent-rerouting controversy and last week's new sabotage threads).

**TL;DR:** Trackers like LiveNerf and MarginLab test whether a model degrades *after* launch (Day 1 vs. Day 60). I built **The Dulling Index** on Epoch AI's data to test the missing half: whether public models ship weaker on **Day 0** relative to general capability. Right now, pure ML research shows no throttling yet (`0.90`), while software engineering dropped sharply (`0.43`).

What the 2024 to 2026 numbers show today:
- **Holdbacks went industry-wide in 2026:** 3 flagship models withheld or canceled (`Claude Mythos`, `GPT-6.1 Astra`, `MiniMax M4`) plus 3 more behind 13-day cyber previews.
- **Why SWE dropped to 0.43:** Roughly half measurement effect (`MirrorCode` lab bias + `Claude Fable 5.2` waiting on its 2nd SWE eval; dropping `MirrorCode` lifts the combined index from `0.60` to `0.80`) and half genuine coding lag (`FrontierCode` and `Gemini 4 Neon` still trail general reasoning).
- **Per-lab plot twist:** `DeepSeek (+4.2)`, `Qwen (+1.1)`, and `Anthropic (+1.1)` sit above parity; the drop is at `OpenAI (-7.0)` and `DeepMind (-7.5)`.
- **Sanity check:** Tested on Epoch's Cyber ECI, the metric cleanly caught Anthropic's Q2 Mythos holdback (`-2.70` local DI, `+9.88` pt hidden gap).

It auto-refreshes every Monday from Epoch AI so the next 30 to 60 days will settle whether the SWE dip is eval lag or a lasting gap.

Live interactive tracker, 5-page PDF brief, and open Python code in the first comment.

**First Comment:**

Live tracker (auto-updates weekly from Epoch AI): https://callmeloui.github.io/dulling-index/
5-page PDF brief: https://callmeloui.github.io/dulling-index/paper.pdf
Reproducible Python code & source-linked dataset: https://github.com/callmeloui/dulling-index

---

## 2. Substack & LessWrong / AI Alignment Forum Post

**Title:** The Dulling Index: Are AI Labs Throttling Public Models, and by How Much?

**Subtitle:** A live public/private AI gap tracker built on Epoch AI's ECI data. Here is what 2024 to 2026 releases show today, why per-lab tracking flips the rumor mill, and what to watch over the next 60 days.

**Body:**

Over the past three weeks, the gap between what frontier labs run internally and what they ship publicly has moved to the center of the AI debate.

METR's November audit of Anthropic estimated an internal AI R&D speedup of roughly 1.9x (range 1.5x to 2.8x), explicitly higher than public system-card numbers because unreleased internal checkpoints were excluded. On November 18, OpenAI reported in *Research acceleration: The jagged frontier* that internal agents doubled zero-intervention success on 2 to 4 hour research tasks from 23% to 46% between March and October 2026, with median researcher agent spend hitting $2,400/day. On November 30, Dario Amodei paused broad frontier releases and pushed Anthropic's next pretraining run by at least six weeks. On December 2, Dwarkesh Patel argued labs should not run recursive self-improvement on secret checkpoints until those models have been publicly deployed for 90 days. Meanwhile, the NSA began screening unreleased models over cryptography concerns, and Chinese lab MiniMax withheld M4 open weights while shipping a cyber-attenuated public API.

That raises a practical question for outsiders: **even when a lab releases a model publicly, how can anyone without insider access tell whether it matches the internal model, or has been delayed and quietly throttled?**

I built **The Dulling Index**, a reproducible, live-updating outside-in tracker directly on Epoch AI's public ECI and Cyber ECI datasets to test this continuously:

- **Interactive live tracker (auto-refreshes weekly from Epoch AI):** https://callmeloui.github.io/dulling-index/
- **5-page illustrated PDF brief:** https://callmeloui.github.io/dulling-index/paper.pdf
- **Zero-dependency Python pipeline & CSVs:** https://github.com/callmeloui/dulling-index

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

**Title:** `Show HN: The Dulling Index - Live tracker for the public/private AI gap`  
**URL:** `https://callmeloui.github.io/dulling-index/`

**First Comment (Post immediately after submission):**

Hi HN, I built **The Dulling Index** as a reproducible, outside-in tracker for the public/private AI capability gap that came up heavily in last week's Dwarkesh Patel / Dario Amodei threads.

The repo pulls Epoch AI's public ECI and Cyber ECI datasets (CC BY 4.0), runs a fixed-difficulty IRT domain refit in pure Python 3.12 stdlib (zero pip dependencies), computes 300-draw joint bootstraps over Epoch's `eci_bootstraps.json` + benchmark resampling, and deploys a zero-backend static site + auto-generated 5-page PDF brief via GitHub Pages. A weekly GitHub Action refreshes everything automatically when Epoch publishes new evals.

A few things you can play with in the browser:
- Figure 1: Overhang simulator anchored to the empirical reasoning-era ECI slope (16.4 pts/yr), METR's Nov 2026 1.9x speedup, and our live 2026 H2 Dulling Index (0.60).
- Figure 2: 34 source-linked 2024-2026 model timelines with explicit nulls (never guessed) and a "Withheld / Gated" filter covering Claude Mythos Preview, GPT-6.1 Astra (canceled Sep 28), MiniMax M4 (open weights delayed Dec 3-7), and the 13-day restricted cyber previews (GPT-5.6 Sol, Gemini 4 Argon, Gemini 4 Carbon). Click any row for primary source URLs.
- Figure 3: Live client-side IRT re-basketing (click any benchmark chip to move it between Treatment / Control / Excluded), one-click sub-basket presets (Pure AI R&D = 0.90 vs. Pure SWE = 0.43), a multi-select Per-Lab Comparison tab, and the 2026 Cyber ECI positive control (Anthropic's Q2 Mythos holdback).

Honest caveat: the 2026 H2 combined 90% CI is `[0.32, 1.01]`, barely touching parity because mid-Nov models still have sparse external SWE evals. The main reason I set up weekly auto-refreshing is to see whether the OpenAI (-7.0) and DeepMind (-7.5) SWE residuals close or stick over the next 60 days.

Code & raw CSVs: https://github.com/callmeloui/dulling-index

---

## 4. X / Twitter Thread (6 Posts)

**Post 1 (Hook + Link Card or Screenshot of Figure 3 Per-Lab Comparison):**  
Everyone is guessing whether AI labs are holding back or throttling public models while running stronger checkpoints internally.

I built **The Dulling Index**, a live public/private AI gap tracker on Epoch AI's ECI data (auto-refreshes weekly), to test it with numbers instead of vibes.

The results flipped my expectations. Thread (1/6):  
https://callmeloui.github.io/dulling-index/

**Post 2 (The 2026 Holdback Pattern):**  
First, release holdbacks went industry-wide in 2026. Auditing 34 source-linked timelines:
- 3 full holdbacks / cancellations (GA = null): Claude Mythos Preview, GPT-6.1 Astra, MiniMax M4 (open weights delayed + cyber-attenuated API)
- 3 restricted 13-day cyber previews: GPT-5.6 Sol, Gemini 4 Argon, Gemini 4 Carbon
- 29/34 models omit exact pre-deployment eval dates (2/6)

**Post 3 (Combined vs. Pure AI R&D vs. Pure SWE):**  
Next, I split Epoch's 57-benchmark ECI into AI R&D + SWE vs. General Math/Science/Reasoning (5%-95% saturation filter, 300-draw joint bootstrap).

For 2 years, The Dulling Index sat near 1.00 (parity). In 2026 H2 it dropped to 0.60 [0.32, 1.01].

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

Live tracker: https://callmeloui.github.io/dulling-index/
5-page PDF brief: https://callmeloui.github.io/dulling-index/paper.pdf
GitHub: https://github.com/callmeloui/dulling-index (6/6)

---

## 5. Reddit Posts (Native Tone, Tied Directly to Dec 2026 Debates)

> **Reddit Rule of Thumb:** Don't crosspost the exact same text across subs. Space them out over 2 to 3 days and lead with the debate that specific subreddit is already arguing about. Calling out your own `MirrorCode` caveat upfront earns way more trust than hiding it.

### A. `r/ClaudeAI` or `r/ClaudeCode` *(Best fit for the sabotage / LiveNerf debate)*
**Title:** LiveNerf checks if Claude gets nerfed after launch. I checked Epoch AI's data for whether labs ship models already throttled on Day 0 (and the per-lab numbers surprised me)

**Body:**  
Between June's Fable 5 silent-rerouting controversy and last week's threads accusing Claude of sabotaging AI research projects, a lot of people here assume Anthropic is quietly handicapping public models compared to what they run internally.

Trackers like LiveNerf (76 days of Opus 5.5, no post-launch nerf detected) and MarginLab are great for checking Day 1 vs. Day 60 drift, but they cannot tell you if a model shipped already weakened on Day 0.

So I built a weekly-updating tracker directly on Epoch AI's ECI data (**The Dulling Index**) to compare every lab's AI R&D and coding benchmarks against its own general math/reasoning baseline: https://callmeloui.github.io/dulling-index/

Honestly, I expected Anthropic to look the worst. The actual numbers flipped that:

- **Pure ML research shows no throttling yet (`0.90`, parity is `1.00`).** On PostTrainBench, WeirdML, and METR Time Horizons, public frontier models are still tracking their general capability.
- **Software engineering is where the drop sits (`0.43`)**, pulling the combined 2026 H2 score to `0.60` (`90% CI [0.32, 1.01]`).
- **Per lab, Anthropic is actually positive (`Claude Fable 5.2: +1.1`), right alongside DeepSeek (`+4.2`) and Qwen (`+1.1`).** The steep late-2026 drops are at **OpenAI (`GPT-6.2 Astra: -7.0`)** and **DeepMind (`Gemini 4 Neon: -7.5`)**.
- **Does the method actually catch a real Anthropic holdback?** Yes. When you run it on Epoch's official Cyber ECI for Anthropic's Q2 Mythos holdback, public `Opus 4.6 -> 4.7` trips hard (`-2.70` local DI, `+9.88` pt hidden Mythos gap).

Big caveat before anyone overreacts to the `0.43` SWE number: digging into the raw scores, roughly half of it is a year-long `MirrorCode` split (Anthropic crushes it by +9 to +11 pts, OpenAI/DeepMind trail it all year; dropping `MirrorCode` lifts the combined index from `0.60` to `0.80`) plus `Fable 5.2` only having 1 SWE eval in Epoch's snapshot so far. The other half is a real coding lag on `FrontierCode` and `Gemini 4 Neon`.

You can click individual benchmarks on or off in the browser to test it yourself, and it auto-refreshes every Monday from Epoch AI. Curious what people using Fable 5.2 / GPT-6.2 / Gemini 4 Neon daily think: does that match your real-world coding experience, or is Epoch just behind on evals?

---

### B. `r/LocalLLaMA` *(Best fit for the MiniMax M4 / open-weight holdback debate)*
**Title:** With MiniMax holding back M4 weights and closed US labs gating previews, I checked Epoch's data on whether closed APIs are actually lagging open weights on coding/R&D

**Body:**  
Rough week for open weights. MiniMax delayed M4 weights while shipping a cyber-attenuated API, DeepSeek briefly floated holding back future weights, and on the US side we have now had 3 outright flagship holdbacks/cancellations in 2026 (`Claude Mythos`, `GPT-6.1 Astra`, `MiniMax M4`) plus three 13-day gated cyber previews (`GPT-5.6 Sol`, `Gemini 4 Argon`, `Gemini 4 Carbon`).

Everyone is arguing over whether closed US labs are starting to throttle public coding and R&D capabilities to keep an internal edge. Instead of vibes, I built a live tracker on Epoch AI's ECI data (**The Dulling Index**) that compares each lab's AI R&D + SWE benchmarks against its own general math/reasoning score: https://callmeloui.github.io/dulling-index/

What stood out when comparing open-weight controls against closed US labs:

- **Open-weight leaders are punching above their general ECI on coding/R&D:** `DeepSeek V4.1 Flash` sits at `+4.2` (`DI 2.52`) and `Qwen4-Max` at `+1.1` (`DI 1.32`).
- **Closed US labs split sharply in Nov 2026:** `Anthropic` (`Fable 5.2`) stays positive at `+1.1`, while `OpenAI` (`GPT-6.2 Astra`, `-7.0`) and `DeepMind` (`Gemini 4 Neon`, `-7.5`) plunged below their own general reasoning curves.
- **Why the overall SWE score dropped to `0.43`:** About half is benchmark mix (`MirrorCode` heavily favors Anthropic while OpenAI/DeepMind have trailed it all year, and `Fable 5.2` only has 1 SWE score so far so it gets dropped under the `>=2` rule). Even without `MirrorCode`, though, `FrontierCode` lagged general ECI by `-2.5` to `-4.6` pts across all three US labs in Sep to Oct, and `Gemini 4 Neon` trails on every coding/R&D eval it has.

It refreshes automatically every Monday from Epoch AI (zero-backend site + pure Python repo: https://github.com/callmeloui/dulling-index). Do you think open-weight coding models are genuinely catching up on unthrottled weights, or is MiniMax M4 the start of Chinese labs pulling back too?

---

### C. `r/singularity` *(Best fit for the Amodei / Dwarkesh 90-day RSI / METR 1.9x debate)*
**Title:** Everyone is debating the public/private AI gap after Amodei's pause and Dwarkesh's 90-day RSI rule. I built a live tracker on Epoch AI data to see if public models are actually being throttled yet

**Body:**  
The last three weeks basically turned the public/private AI gap into the main story in AI:

- METR estimated a `1.9x` internal AI R&D speedup at Anthropic (higher than public system cards because unreleased checkpoints were excluded).
- OpenAI reported median researcher agent spend hitting `$2,400/day` internally.
- Dario Amodei delayed Anthropic's next pretraining run by 6+ weeks.
- Dwarkesh Patel proposed requiring 90 days of public deployment before labs can use a model for recursive self-improvement (and Tim Hua immediately pointed out the loophole: public APIs can still be safeguarded or throttled differently from internal models).
- Meanwhile, 2026 saw 3 flagship holdbacks/cancellations (`Claude Mythos`, `GPT-6.1 Astra`, `MiniMax M4`) and three 13-day cyber-gated previews (`GPT-5.6 Sol`, `Gemini 4 Argon`, `Gemini 4 Carbon`).

So I built **The Dulling Index** (https://callmeloui.github.io/dulling-index/), a live weekly tracker on Epoch AI's data that tests a simple outside-in question: are public models starting to fall behind their own general math/reasoning curve on AI R&D and software engineering?

Current snapshot (Dec 2026):
1. **No visible throttling on pure AI R&D yet (`0.90`, where `1.00` = parity).** On ML research benchmarks (`PostTrainBench`, `WeirdML`, `METR Time Horizons`), public models are still keeping pace.
2. **Software engineering dipped hard (`0.43`),** pulling the combined 2026 H2 index to `0.60` (`90% CI [0.32, 1.01]`).
3. **Why SWE dropped:** Roughly half is eval coverage and `MirrorCode` lab bias (dropping `MirrorCode` moves the combined index back to `0.80`), and half is a real coding lag at OpenAI (`-7.0`) and DeepMind (`-7.5`) while Anthropic (`+1.1`), DeepSeek (`+4.2`), and Qwen (`+1.1`) stay positive.
4. **Proof the detector works:** Tested on Epoch's official Cyber ECI during Anthropic's Q2 Mythos holdback, the per-lab metric fires cleanly (`-2.70` local DI, `+9.88` pt withheld gap).

Because November releases still have sparse external coding evals, the next 30 to 60 days of weekly Epoch refreshes will tell us whether this dip heals or sticks. There is also a 5-page illustrated PDF summary on the site if you prefer reading it offline. Would love to hear how people think outsiders can verify the gap if labs keep holding back checkpoints.

---

### D. `r/MachineLearning` *(Technical, zero-hype `[P]` post)*
**Title:** [P] The Dulling Index: Outside-in IRT refitting on Epoch ECI to detect selective domain withholding (plus a 2026 Cyber ECI positive control & MirrorCode ablation)

**Body:**  
With growing concern over internal-vs.-public model gaps (e.g., METR's Nov 2026 audit, Dwarkesh Patel's 90-day deployment proposal, and Tim Hua's critique that safeguarded public APIs can diverge from internal weights), I put together a reproducible, weekly-updating outside-in audit on Epoch AI's public ECI and Cyber ECI archives (CC BY 4.0):

- Live workbench: https://callmeloui.github.io/dulling-index/
- 5-page brief (PDF): https://callmeloui.github.io/dulling-index/paper.pdf
- Zero-dependency Python 3.12 pipeline & CSVs: https://github.com/callmeloui/dulling-index

**Method:**
- Follows Epoch's domain-ECI protocol: fixes benchmark difficulties (`edi`) and slopes from the general ECI fit, filters saturated observations outside `[0.05, 0.95]`, requires `>= 2` non-saturated benchmarks per basket, and computes `DI(t) = Delta ECI_Treatment / Delta ECI_Control`.
- Jointly bootstraps Epoch's `eci_bootstraps.json` draws with benchmark resampling (`B=300`, 90% CIs).
- **Positive control:** On Epoch's official Cyber ECI during Anthropic's Q2 2026 *Mythos Preview* holdback, public `Opus 4.6 -> 4.7` yields a within-lab `DI = -2.70` (`-3.05` Cyber vs. `+1.13` General; `+9.88` pt withheld gap). Notably, the industry-wide Cyber DI misses this holdback (`1.67` in 2026 H1) because OpenAI shipped `GPT-5.5` freely, showing why per-lab tracking is necessary.

**Current 2026 H2 findings & ablations:**
- Combined AI R&D + SWE DI is `0.60 [0.32, 1.01]` (`T - C = -4.45`), splitting cleanly into **Pure AI R&D (`0.90 [0.74, 1.47]`, `+0.91`)** vs. **Pure SWE (`0.43 [0.35, 1.22]`, `-5.37`)**.
- **Important ablation:** Leave-one-out shows `MirrorCode` explains roughly half the drop (Anthropic scores `+9` to `+11` pts above General ECI on `MirrorCode` all year while OpenAI/DeepMind trail by `-5` to `-12` pts; dropping `MirrorCode` raises 2026 H2 combined DI from `0.60` to `0.80`), compounded by `Claude Fable 5.2` currently having only `n=1` SWE benchmark in Epoch's snapshot. Even without `MirrorCode`, a residual `-2.5` to `-4.6` pt lag remains on `FrontierCode` and `Gemini 4 Neon`.

Would appreciate critique on the fixed-EDI refit, potential scaffolding/compute confounders, or better non-saturated SWE/R&D controls to add as the pipeline auto-refreshes weekly.

---

## 6. Short Direct Outreach Emails / DMs (4 Lines Each)

### To Epoch AI (`contact@epoch.ai` or ECI researchers)
**Subject:** Built The Dulling Index: a live per-lab capability-gap tracker on Epoch ECI + Cyber ECI

Hi Epoch team,  
I built **The Dulling Index**, an open, weekly-refreshing tracker directly on your public ECI, `eci_bootstraps.json`, and Cyber ECI datasets to measure potential public/private capability gaps and selective domain throttling across labs (following your fixed-EDI, 5%-95% saturation protocol): https://callmeloui.github.io/dulling-index/ (5-page brief: https://callmeloui.github.io/dulling-index/paper.pdf).  
One fun validation: your Cyber ECI cleanly detects Anthropic's Q2 Mythos holdback within-lab (`DI = -2.70`, `+9.88` gap) even though the industry-wide average masks it completely.  
Would love any quick feedback or redteaming if anyone on the benchmarking team takes a look!  
Best,  
Leonard Engmann

### To Zvi Mowshowitz (*Don't Worry About the Vase*)
**Subject:** The Dulling Index: live public/private AI gap tracker on Epoch ECI (for the Dwarkesh / Amodei debate)

Hi Zvi,  
Following last week's Amodei / Dwarkesh / METR 1.9x threads, I built **The Dulling Index**, an open, weekly-updating tracker on Epoch AI's ECI + Cyber ECI data plus 34 source-linked 2024-2026 model timelines (including GPT-6.1 Astra, Mythos, Fairwind previews, and MiniMax M4): https://callmeloui.github.io/dulling-index/ (5-page PDF: https://callmeloui.github.io/dulling-index/paper.pdf).  
Main surprise: Pure AI R&D (`0.90`) shows no throttling yet; Pure SWE (`0.43`) drives the 2026 H2 dip, concentrated at OpenAI (`-7.0`) and DeepMind (`-7.5`) rather than Anthropic (`+1.1`) or DeepSeek (`+4.2`).  
Passing along in case it is useful for your weekly roundup!  
Best,  
Leonard Engmann

### To Nathan Lambert (*Interconnects*) / Jack Clark (*Import AI*) / Transformer News
**Subject:** The Dulling Index: live tracker for 2026 holdbacks (incl. MiniMax M4) + per-lab SWE/R&D throttling

Hi [Name],  
With MiniMax holding back M4 open weights this week after GPT-6.1 Astra, Mythos, and Google's Fairwind previews, I built **The Dulling Index**, a live, reproducible tracker on Epoch AI's ECI data comparing closed US labs against DeepSeek and Qwen: https://callmeloui.github.io/dulling-index/ (5-page brief: https://callmeloui.github.io/dulling-index/paper.pdf).  
Right now open-weight leaders (`DeepSeek V4.1 Flash +4.2`, `Qwen4-Max +1.1`) sit positive while OpenAI (`-7.0`) and DeepMind (`-7.5`) dip sharply on SWE benchmarks, and the repo auto-refreshes weekly so we can see if that gap closes as more evals land.  
Sharing in case it fits an upcoming issue.  
Best,  
Leonard Engmann

---

## 7. 30-Day Living Tracker Playbook (Keeping Momentum Alive)

1. **Automated Mondays:** GitHub Actions (`.github/workflows/refresh-data.yml`) pulls fresh Epoch AI archives every Monday at 14:00 UTC, rebuilds `site/data.json`, `site/paper.pdf`, and `site/og-preview.png`, and redeploys automatically whenever Epoch adds new scores.
2. **Manual New-Model Timestamps:** Whenever a lab announces a new model, restricted preview, or holdback, add one verified row to `data/release_lags.csv` and push to `main` (or run `bash scripts/refresh_epoch_data.sh`).
3. **Monthly "Scoreboard Check-In" Posts (Jan 2027, Feb 2027...):** Every 30 days, post a 3-bullet update on LinkedIn, X, and LessWrong answering one crisp question: *"Did the OpenAI (`-7.0`) and DeepMind (`-7.5`) SWE gap heal once full Epoch evals landed, or did Anthropic's `Fable 5.2` join them once it got >=2 SWE benchmarks?"* That turns a one-off post into a cited ongoing benchmark.
