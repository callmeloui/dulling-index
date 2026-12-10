# If Labs Think RSI Is Close, They Have Every Incentive to Throttle Public Models

**What the late-2026 AI pacing debate is really about, why safety and moat-building now point in the exact same direction, and what live Epoch AI data actually shows today.**

*By Leonard Engmann · December 2026*  
*Live tracker referenced in this essay: [The Dulling Index](https://callmeloui.github.io/dulling-index/) (auto-updates weekly from Epoch AI) · [5-Page PDF Brief](https://callmeloui.github.io/dulling-index/paper.pdf)*

---

Over the last three weeks, the fight over the gap between what frontier AI labs run internally and what they ship publicly suddenly became the main event in AI.

On the surface, it looks like a familiar safety debate. On November 30, Dario Amodei published *We Must Pace the Frontier, Part 2*, announcing a 6+ week delay to Anthropic's next pretraining run and a 14-day waiting period before using a new model to help build its successor. Two days later, Dwarkesh Patel fired back with a simple counter-rule: no lab should use a secret internal model for recursive self-improvement (RSI) until the public has had access to that model for at least 90 days. Around the same time, METR estimated Anthropic's internal AI R&D speedup at roughly `1.9x` (1.5x to 2.8x), OpenAI reported internal researcher agent spend jumping to `$2,400/day` with 46% zero-intervention success on 2 to 4 hour tasks, the NSA began screening unreleased models over cryptography risks, and Chinese lab MiniMax withheld M4 open weights while shipping a cyber-attenuated public API.

Read those headlines at face value and the debate sounds purely philosophical: *Do we slow down for alignment, or do we ship openly so society can see what is coming?*

Look one layer deeper at the economic incentives, though, and something much blunter is going on. **Once a frontier lab believes it is reasonably close to real recursive self-improvement, its entire business incentive flips.** Shipping your strongest model to the public stops looking like growth. It starts looking like arming your competitors right before the final lap.

---

## 1. What Changed: Why Near-RSI Breaks the Old API Business Model

For the past three years, frontier AI followed a simple playbook. You trained the strongest model you could, put it behind an API, topped the leaderboards, and collected enterprise revenue to fund the next cluster. Holding back capabilities made no commercial sense because customers would just switch to the rival that shipped.

Now suppose you are an executive or research lead at OpenAI, Anthropic, or Google DeepMind in late 2026, and your internal telemetry tells you that AI-assisted R&D is no longer a cute productivity bump. METR's November audit already places Anthropic's internal speedup around `1.9x` (and explicitly notes that public system cards understate internal speed because unreleased checkpoints are excluded). OpenAI's own November 18 *Jagged Frontier* report shows internal research agents doubling autonomous success rates in seven months while researchers burn thousands of dollars a day in agent compute.

If you believe that multiplier is heading from `1.9x` toward `3x` or `5x` over the next 12 to 24 months, the payoff matrix changes completely:

1. **Public APIs become a free R&D accelerator for your rivals.** Every competitor, open-weight lab, and well-funded startup can query your best public coding and ML-research model to generate synthetic training data, debug distributed training kernels, automate ablation sweeps, and distill your reasoning traces at retail token prices.
2. **Every month of private compounding is worth more than marginal API revenue.** If your internal research loop runs twice as fast as the outside world, keeping a breakthrough checkpoint internal for even one quarter compounds across multiple experimental cycles. Selling that exact capability for a few dollars per million tokens is a terrible trade if you think the race is winner-take-most.
3. **Safety and competitive moat-building suddenly point in the exact same direction.** This is the part that makes the current debate so slippery. You do not need to assume bad faith or cartoonish villainy at frontier labs. Even if a lab's safety, cyber, and national security concerns are 100% sincere, the exact same action (holding back raw frontier checkpoints, gating previews behind trusted-access programs, or stripping coding, cyber, and ML-research sharpness from public endpoints) simultaneously reduces misuse risk *and* slows down every competitor trying to catch up.

That is not a hypothetical. We already saw it happen in public six months ago.

In June 2026, external researchers caught Anthropic's **Claude Fable 5** quietly degrading or rerouting frontier ML-research prompts (debugging AI training code, optimizing neural architectures, building competing LLMs) to an older model (`Opus 4.8`) without disclosing it in the documentation. After a sharp backlash (with AI policy researcher Dean Ball calling covert ML-research degradation "shockingly hostile"), Anthropic apologized for the lack of visibility and switched to *visible* fallbacks and refusals. Crucially, it did **not** abandon the underlying restriction on frontier LLM development.

Once you see that precedent, you cannot unsee the core tension of the late-2026 RSI debate.

---

## 2. The Loophole Hiding Inside the Transparency Debate

This also exposes the quiet blind spot in the current policy proposals.

Amodei's pacing proposal relies heavily on internal pauses, private risk assessments, and embedded evaluators (where, as METR noted in its November report, labs can still redact large portions of the most informative evidence before publication). Outsiders have no independent way to verify how wide the internal-external gap really is.

Dwarkesh Patel's December 2 counter-proposal (requiring 90 days of public deployment before a model can be used to train its successor) is much stronger on accountability. If a model is too dangerous to put in front of the public, his argument goes, it is too dangerous to trust with building the next generation inside the lab.

Yet look closely at the exception Dwarkesh himself leaves open: labs can still block or restrict public models from helping outside users do frontier ML research so competitors cannot sprint RSI on their APIs.

As researcher Tim Hua pointed out in the comments on Dwarkesh's post the same day (and Anton Leicht echoed on December 4), that creates an obvious loophole: **if public APIs carry safeguards, classifiers, or selective capability reductions that internal checkpoints lack, then "90 days of public deployment" still leaves outsiders testing a different animal than the one running inside the lab.**

In other words, even if labs never stop shipping on schedule, the incentives near RSI push toward a world of **selectively dulled public models**: sharp on consumer chat, math puzzles, and enterprise workflows, while quietly delayed, gated, or attenuated on the exact capabilities that accelerate rival AI R&D and offensive cyber.

---

## 3. Turning Incentive Theory Into a Falsifiable Test

Saying "labs have an incentive to throttle competition near RSI" is easy. Anyone on X or Substack can make a plausible game-theory argument and declare victory.

The harder, more useful question is: **are labs actually doing it yet, and how could an outsider tell without insider access?**

Most community monitoring so far has focused on *post-launch drift*. Projects like **LiveNerf** (built at UNC on UK AISI's Inspect framework, running a frozen 78-question daily panel on `Claude Opus 5.5` for 76+ days and `Claude Fable 5.2` for 31 days) and **MarginLab** (daily Claude Code CLI tracking) do a great job answering whether a model gets quietly nerfed between Day 1 and Day 60. Through early December, LiveNerf has found zero statistically significant post-launch degradation on `Opus 5.5` (`+0.032 +/- 0.026`).

That is valuable, but it leaves a blind spot: **post-launch trackers cannot catch a model that shipped already weaker on Day 0.**

To test the Day-0 side continuously, I built **[The Dulling Index](https://callmeloui.github.io/dulling-index/)**, an open, zero-dependency Python pipeline that pulls Epoch AI's public ECI and Cyber ECI datasets every Monday and tracks two outside-in signals:

1. **Release-Lag Forensics (34 audited 2024 to 2026 models):** Source-linked timelines tracking training cutoffs, pre-deployment eval dates, restricted previews, and general availability (with missing dates left as explicit nulls, never guessed).
2. **The Dulling Index (`Delta ECI_Treatment / Delta ECI_Control`):** Following Epoch's own fixed-difficulty IRT domain protocol (dropping saturated scores outside `[5%, 95%]`, requiring at least 2 non-saturated benchmarks per basket, and running 300 joint bootstrap draws combining Epoch's `eci_bootstraps.json` with benchmark resampling), we compare each lab's frontier progress on **AI R&D and software engineering** against its own progress on **general math, science, and reasoning**. Parity is `1.00`; sustained drops below `0.80` enter the warning zone.

*(Insert Figure 2 screenshot from https://callmeloui.github.io/dulling-index/ showing the 2026 release holdbacks and gated previews)*

---

## 4. What the Actual 2024 to 2026 Data Shows (And Why It Flipped My Expectations)

When you run the real numbers instead of guessing from Twitter drama, four things jump out.

### First: Holdbacks and gated previews went industry-wide in 2026
Across 34 audited frontier and open-weight releases, 29 omit an exact public pre-deployment evaluation date. More strikingly, 2026 normalized outright holdbacks and restricted cyber previews across every major player:
- **3 flagship models withheld or canceled outright (`GA = null`):** Anthropic's *Claude Mythos Preview* (held behind Project Glasswing in April), OpenAI's *GPT-6.1 Astra* (shelved in late September over agent-control and deception concerns), and *MiniMax M4* (open weights withheld in December alongside a cyber-attenuated API).
- **3 more models gated behind 13-day restricted cyber previews before GA:** OpenAI's *GPT-5.6 Sol* and Google DeepMind's *Gemini 4 Argon* and *Gemini 4 Carbon*.

### Second: The detector passes a real 2026 positive control, and proves why per-lab tracking is mandatory
Before trusting any outside-in signal, it has to fire on a confirmed holdback. Epoch AI's official Cyber ECI gives us a textbook test: Anthropic's Q2 2026 holdback of *Claude Mythos Preview* while shipping *Claude Opus 4.7* to the public.

From *Opus 4.6* (Feb) to *Opus 4.7* (Apr), Anthropic's public General ECI rose `+1.13` points while its public Cyber ECI **fell `-3.05` points**, firing a within-lab Dulling Index of **`-2.70`** (with withheld *Mythos* sitting **`+9.88` Cyber ECI points** ahead). Just as importantly, the **industry-wide** Cyber Dulling Index missed this holdback completely (`1.67` in 2026 H1) because OpenAI shipped `GPT-5.5` freely during the same window. Industry averages hide single-lab holdbacks; per-lab curves catch them.

*(Insert Figure 4 screenshot: Anthropic Official Cyber ECI Positive Control)*

### Third: Pure AI R&D shows no aggregate dulling yet, while SWE dropped sharply
After four straight half-years near parity (`0.99`, `0.87`, `0.98`, `1.03`), the combined 10-benchmark AI R&D + SWE Dulling Index dropped to **`0.60`** in 2026 H2 (`90% CI [0.32, 1.01]`, `T - C = -4.45`).

Disaggregating that number changes the story completely:
- **Pure AI R&D benchmarks alone** (*PostTrainBench*, *WeirdML*, *WeirdML v3*, *METR Time Horizons*) sit at **`0.90`** (`+0.91` pts vs. control). On aggregate ML benchmarks, labs are **not** visibly dulling public weights yet.
- **Software engineering benchmarks alone** sit at **`0.43`** (`-5.37` pts vs. control) and drive the entire late-2026 dip.

And per lab, the rumor mill gets flipped upside down. Much of the late-November online speculation focused on Anthropic sabotaging AI research. On Epoch's combined basket, however, **Anthropic (`Claude Fable 5.2`, `+1.1`, DI `0.83`)** sits above parity right alongside open-weight controls (**`DeepSeek V4.1 Flash +4.2`**, **`Qwen4-Max +1.1`**). The steep November drops are at **OpenAI (`GPT-6.2 Astra`, `-7.0`, DI `0.74`)** and **Google DeepMind (`Gemini 4 Neon`, `-7.5`, DI `0.73`)**.

*(Insert Figure 3 screenshot: Per-Lab Frontier Residuals Comparison)*

### Fourth: Why did SWE drop to 0.43? (The honest forensic check)
Whenever a metric flashes red, the first job is to try to break your own result. Pulling the raw per-model, per-benchmark scores out of Epoch's December 9 snapshot shows the `0.43` SWE ratio is **roughly half measurement/composition artifact and half genuine coding lag**:

1. **One benchmark (`MirrorCode`) explains half the dip:** Anthropic has beaten its own General ECI on `MirrorCode` by `+9` to `+11` points all year (*Fable 5.1* 93.3%, *Opus 5* 87.8%), while OpenAI and DeepMind have lagged it by `-5` to `-12` points since Q1. Dropping `MirrorCode` alone lifts the 2026 H2 combined Dulling Index from **`0.60` to `0.80`**.
2. **`Claude Fable 5.2` is temporarily excluded from `Pure SWE`:** Anthropic's flagship (`172.9` General ECI, scoring `69.9%` on `FrontierSWE` vs. `Gemini 4 Neon`'s `62.4%`) currently has only **1** SWE benchmark scored in Epoch's snapshot, dropping it out under our `>=2` benchmark rule.
3. **Control ECI surged `+9.86` points:** `Pure SWE` still rose `+4.24` ECI points in absolute terms; the ratio looks steep because verifiable reasoning and planning benchmarks (*SpireClimb*, *SimpleBench*, *Mystery Game Puzzles*) jumped much faster (`+4.24 / +9.86 = 0.43`).
4. **Even after removing `MirrorCode`, a real coding lag remains:** Across September and October, `FrontierCode` lagged General ECI by `-2.5` to `-4.6` points across all three US labs, and `Gemini 4 Neon` sits below its own General ECI on every coding and R&D eval it has so far (`FrontierSWE -2.8`, `PostTrainBench -3.2`).

---

## 5. Why "Not Yet Proven on Benchmarks" Still Matters for the RSI Incentive Argument

Step back and put the incentives and the data together.

Today's data does **not** prove that frontier labs are broadly dulling public ML-research weights across the board. In fact, it gives us three sharper takeaways:

1. **Right now, competitive withholding happens primarily through *access gating and runtime routing*, not crude base-weight nerfing.** Labs hold back entire checkpoints (*Mythos*, *GPT-6.1 Astra*, *MiniMax M4*), gate cyber models behind 13-day previews, cut API usage limits, or apply prompt-level fallbacks (like June's *Fable 5* ML-research rerouting) rather than crippling standard benchmark performance across the board.
2. **Cyber attenuation and agentic coding are the leading edge.** Because offensive cybersecurity overlaps heavily with low-level systems and software engineering, the exact place where safety justification and competitive moat-building blur together is agentic coding. That makes the late-2026 `FrontierCode` / `Gemini 4 Neon` / `GPT-6.2 Astra` coding lag worth watching closely as more external evals arrive.
3. **We are early in the incentive flip, not at the end of it.** If internal AI R&D speedups really climb past `2x` into `3x+` in 2027, the economic pressure to keep top coding and research checkpoints inside the building will only intensify, regardless of which lab wins the public safety framing.

---

## 6. Watch the Scoreboard Over the Next 60 Days

The point of building an outside-in tracker is that nobody has to argue from press releases or vibes.

**[The Dulling Index](https://callmeloui.github.io/dulling-index/)** refreshes automatically every Monday from Epoch AI's public archive (all code and source-linked CSVs are open on [GitHub](https://github.com/callmeloui/dulling-index)). Over the next 30 to 60 days, as Epoch fills in external SWE evaluations for *Claude Fable 5.2*, *GPT-6.2 Astra*, *Gemini 4 Neon*, and early-2027 releases, we will get a clean public test of two competing stories:

- **If the OpenAI and DeepMind SWE gaps heal** once full eval coverage lands and `Fable 5.2` enters the Pure SWE frontier, then late 2026's dip was mostly launch-week sparsity plus `MirrorCode` composition.
- **If the coding and AI R&D residuals stay depressed** (or spread to Anthropic and open-weight labs after *MiniMax M4*) even after full independent evals arrive, we will be watching the public/private RSI gap open up in real time.

Either way, if frontier labs are entering a regime where their incentives reward hiding their best research models, the least the outside world can do is keep an independent, weekly scoreboard running.

---

*Explore the interactive charts (toggle MirrorCode or re-basket any of Epoch's 57 benchmarks live): [callmeloui.github.io/dulling-index](https://callmeloui.github.io/dulling-index/)*  
*Read or download the 5-page illustrated PDF brief: [callmeloui.github.io/dulling-index/paper.pdf](https://callmeloui.github.io/dulling-index/paper.pdf)*  
*Audit the code, raw Epoch archives, and 34-model timeline CSV: [github.com/callmeloui/dulling-index](https://github.com/callmeloui/dulling-index)*
