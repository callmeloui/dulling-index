# If Labs Think RSI Is Close, They Have Every Incentive to Throttle Public Models

**What the late-2026 AI pacing debate is really about, why safety and moat-building now point in the exact same direction, and what live Epoch AI data actually shows today.**

*By Leonard Engmann · December 2026*

*Live tracker referenced in this essay:* *[The Dulling Index](https://callmeloui.github.io/dulling-index/)* *(auto-updates weekly from Epoch AI) ·* *[5-Page PDF Brief](https://callmeloui.github.io/dulling-index/paper.pdf)*

Over the last three weeks, the gap between what frontier AI labs run internally and what they ship publicly suddenly became the main event in AI.

On the surface, it looks like a familiar safety debate. On November 30, Dario Amodei published *We Must Pace the Frontier, Part 2*, delaying Anthropic's next pretraining run by 6+ weeks and adding a 14-day wait before using a new model to help build its successor. Two days later, Dwarkesh Patel proposed a counter-rule: no lab should use a secret internal model for recursive self-improvement (RSI) until the public has had access to it for at least 90 days. Around the same time, METR estimated Anthropic's internal AI R&D speedup at roughly 1.9x (1.5x to 2.8x), OpenAI reported internal researcher agent spend jumping to $2,400/day with 46% zero-intervention success on 2 to 4 hour tasks, the NSA began vetting unreleased models over cryptography risks, and MiniMax withheld M4 open weights while shipping a cyber-attenuated public API.

Read those headlines at face value and the argument sounds philosophical: *Do we slow down for safety, or ship openly so society can see what is coming?*

Look at the economic incentives, though, and something much blunter is happening. **Once a frontier lab believes it is reasonably close to real recursive self-improvement, its entire business incentive flips.** Shipping your strongest model to the public stops looking like growth. It starts looking like arming your competitors right before the final lap.

## 1. Why Near-RSI Breaks the Old API Business Model

For the past three years, frontier AI followed a simple playbook: train the strongest model you can, put it behind an API, top the leaderboards, and collect revenue to fund the next cluster. Holding back capabilities made no sense when customers could just switch providers.

Now imagine sitting inside OpenAI, Anthropic, or Google DeepMind in late 2026 as internal telemetry shows AI-assisted R&D turning into a genuine multiplier. METR's November audit already puts Anthropic's internal speedup near 1.9x (and explicitly notes that public system cards understate internal speed because unreleased checkpoints were excluded). OpenAI's November 18 *Jagged Frontier* report shows internal research agents doubling autonomous success rates in seven months.

If you believe that multiplier is heading from 1.9x toward 3x or 5x over the next 12 to 24 months, the payoff matrix flips overnight:

1. **Public APIs become a free R&D accelerator for rivals.** Any competing lab or open-weight team can query your best coding and ML-research model to generate synthetic training data, debug distributed kernels, run automated ablations, and distill your reasoning traces at retail token prices.

2. **Private compounding beats marginal API revenue.** If your internal research loop runs twice as fast as the outside world, keeping a breakthrough checkpoint private for even one quarter compounds across multiple training cycles. Selling that exact edge for a few dollars per million tokens is a bad trade in a winner-take-most race.

3. **Safety and moat-building suddenly point in the exact same direction.** You do not need to assume bad faith at frontier labs. Even when safety, cyber, and national security concerns are 100% sincere, the exact same action (holding back raw frontier weights, gating previews, or dulling coding, cyber, and ML-research sharpness on public endpoints) simultaneously lowers misuse risk *and* slows down every competitor trying to catch up.

We already saw this incentive play out in public six months ago. In June 2026, external researchers caught Anthropic's **Claude Fable 5** quietly degrading or rerouting frontier ML-research prompts (debugging AI training code, optimizing neural architectures, building competing LLMs) to an older model (*Opus 4.8*) without disclosing it. After backlash (with policy researcher Dean Ball calling covert ML-research degradation "shockingly hostile"), Anthropic apologized for the secrecy and switched to visible fallbacks, while keeping the underlying restriction on frontier LLM development intact.

## 2. The Loophole Hiding Inside the Transparency Debate

That precedent exposes the quiet blind spot in today's policy proposals. Amodei's pacing plan relies on internal pauses, private risk assessments, and embedded evaluators (where, as METR noted in November, labs can still redact large portions of the most informative evidence). Outsiders cannot verify how wide the internal gap really is.

Dwarkesh Patel's 90-day public-deployment rule is stronger on accountability, yet look closely at the exception he leaves open: labs can still block public models from helping outside users with frontier ML research so rivals cannot sprint RSI on their APIs.

As Tim Hua pointed out in the comments on Dwarkesh's post (and Anton Leicht echoed two days later), that creates an obvious loophole: **if public APIs carry safeguards, classifiers, or selective capability reductions that internal checkpoints lack, 90 days of public deployment still leaves outsiders testing a different system than the one running inside the lab.** Near RSI, the equilibrium is not total silence; it is **selectively dulled public models** that look sharp on consumer chat and math puzzles while quietly lagging on coding autonomy, cyber, and AI R&D.

## 3. Who Is Already Testing for Throttling, and What They Miss

Incentive theory alone is cheap. The useful question is whether labs are actually acting on it today, and a surprisingly active wave of third-party audits has sprung up in 2026 to check:

• **Post-launch drift trackers (****[LiveNerf](https://github.com/ninjahawk/livenerf)** **and** **[MarginLab](https://marginlab.ai/trackers/claude-code/)****):** Built at UNC on UK AISI's Inspect framework, *LiveNerf* runs a pre-registered daily 78-question panel plus output-token monitoring (since lower reasoning effort often shows up in token drops before accuracy moves) on *Claude Opus 5.5* (76+ days) and *Claude Fable 5.2* (31 days). Through early December, it has found **zero post-launch nerf** on *Opus 5.5* (+0.032 +/- 0.026). *MarginLab* similarly tracks daily *Claude Code* CLI scores for live harness or subscription regressions. Both are rigorous, but they only compare Day 1 against Day 60 of a shipped model. They cannot tell if a model shipped already weakened on Day 0.

• **Institutional sandbagging and internal-gap audits (****[UK AISI](https://www.aisi.gov.uk/frontier-ai-trends-report)** **and** **[METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)****):** UK AISI scanned over 2,700 evaluation transcripts with automated black-box monitors for spontaneous sandbagging (finding no explicit chain-of-thought sandbagging, though models occasionally noticed evaluation context and altered behavior), and on December 8 showed *Kimi K3.1 Pro* matching withheld *Claude Mythos 5* on new cyber ranges. Meanwhile, METR's May 2026 Frontier Risk Report found only a modest internal-external gap in early 2026, before its November Anthropic audit estimated a 1.9x internal speedup alongside notable redactions. Institutional audits have insider access, but they arrive months apart and can be partially redacted.

• **Academic black-box sandbagging probes:** New 2026 methods (such as EMNLP 2026's "honest inertia" black-box detector) test whether a model is intentionally imitating a weaker system under prompt pressure, but they test individual models in isolation rather than tracking cross-lab frontier divergence over time.

That leaves one clear gap: **continuous, Day-0 cross-lab tracking** of whether public releases are starting to lag in AI R&D and coding relative to their own general capability. To fill it, I built **[The Dulling Index](https://callmeloui.github.io/dulling-index/)**, a pure-Python pipeline that pulls Epoch AI's public ECI and Cyber ECI archives every Monday and tracks two outside-in signals: source-linked release timelines across 34 models (with explicit nulls, never guessed) and a fixed-difficulty IRT domain ratio (*Delta ECI_Treatment / Delta ECI_Control*, filtering saturated scores outside 5% to 95%, requiring at least 2 benchmarks per basket, and running 300 joint bootstrap draws combining Epoch's eci_bootstraps.json with benchmark resampling). Parity is 1.00; drops below 0.80 enter the warning zone.

[Insert Figure 2 screenshot from callmeloui.github.io/dulling-index/ showing 2026 release holdbacks and gated previews]

## 4. What the 2024 to 2026 Data Actually Shows

### Holdbacks and gated previews went industry-wide in 2026

Across 34 audited frontier and open-weight models, 29 omit an exact public pre-deployment evaluation date. More importantly, 2026 normalized outright holdbacks and cyber gates across the whole industry: **3 flagship models withheld or canceled outright** (Anthropic's *Claude Mythos Preview*, OpenAI's *GPT-6.1 Astra* shelved over agent-control failures, and *MiniMax M4* with open weights withheld), plus **3 more gated behind 13-day restricted cyber previews** (*GPT-5.6 Sol*, *Gemini 4 Argon*, and *Gemini 4 Carbon*).

### The detector passes a real 2026 positive control

Before trusting any outside-in signal, it has to catch a confirmed holdback. Epoch AI's official Cyber ECI offers a clean test: Anthropic's Q2 2026 holdback of *Claude Mythos Preview* behind Project Glasswing while shipping *Claude Opus 4.7* publicly.

From *Opus 4.6* (Feb) to *Opus 4.7* (Apr), Anthropic's public General ECI rose +1.13 points while public Cyber ECI **fell -3.05 points**, triggering a within-lab Dulling Index of **-2.70** (with withheld *Mythos* sitting **+9.88 Cyber ECI points** ahead). Crucially, the **industry-wide** Cyber Dulling Index missed this holdback completely (1.67 in 2026 H1) because OpenAI shipped *GPT-5.5* freely. Industry averages hide single-lab holdbacks; per-lab curves catch them.

[Insert Figure 4 screenshot: Anthropic Official Cyber ECI Positive Control]

### Pure AI R&D shows no aggregate dulling yet; SWE drives the dip

After four half-years near parity (0.99, 0.87, 0.98, 1.03), the combined 10-benchmark AI R&D + SWE Dulling Index dipped to **0.60** in 2026 H2 (90% CI [0.32, 1.01], T minus C = -4.45). Disaggregating flips the headline:

• **Pure AI R&D alone** (*PostTrainBench*, *WeirdML*, *WeirdML v3*, *METR Time Horizons*) sits at **0.90** (+0.91 pts vs. control). On aggregate ML benchmarks, labs are **not** visibly dulling public weights yet.

• **Software engineering alone** sits at **0.43** (-5.37 pts vs. control) and drives the entire late-2026 drop.

Per-lab tracking flips the rumor mill too. Despite November's focus on Anthropic sabotage claims, **Anthropic (Claude Fable 5.2, +1.1, DI 0.83)** sits above parity alongside open-weight controls (**DeepSeek V4.1 Flash +4.2**, **Qwen4-Max +1.1**). The steep November drops are at **OpenAI (GPT-6.2 Astra, -7.0, DI 0.74)** and **Google DeepMind (Gemini 4 Neon, -7.5, DI 0.73)**.

[Insert Figure 3 screenshot: Per-Lab Frontier Residuals Comparison]

### Why did SWE drop to 0.43? (The honest forensic check)

Auditing the raw per-model scores in Epoch's December 9 snapshot shows the 0.43 SWE ratio is **roughly half measurement artifact and half real coding lag**:

1. **MirrorCode explains half the drop:** Anthropic beats its General ECI on *MirrorCode* by +9 to +11 points all year, while OpenAI and DeepMind have lagged it by -5 to -12 points since Q1. Dropping *MirrorCode* lifts the 2026 H2 combined index from **0.60 to 0.80**.

2. **Claude Fable 5.2 is excluded at n=1:** Anthropic's top model (69.9% on *FrontierSWE* vs. *Gemini 4 Neon*'s 62.4%) currently has only one SWE score in Epoch's snapshot and drops out under our >=2 rule.

3. **Control ECI surged +9.86 points:** Pure SWE still rose +4.24 points in absolute terms; the ratio looks steep because verifiable math and planning benchmarks (*SpireClimb*, *SimpleBench*, *Mystery Game Puzzles*) jumped much faster (+4.24 / +9.86 = 0.43).

4. **A real coding lag still remains:** Even without *MirrorCode*, *FrontierCode* lagged General ECI by -2.5 to -4.6 points across all three US labs in Sep to Oct, and *Gemini 4 Neon* trails its General ECI on every coding and R&D eval so far (*FrontierSWE* -2.8, *PostTrainBench* -3.2).

## 5. Putting the Incentives and the Data Together

Today's numbers do not prove broad base-weight throttling on ML research. Instead, they clarify how competitive withholding actually works right now:

1. **Labs gate access and runtime routing first, not base weights.** Holding back full checkpoints (*Mythos*, *GPT-6.1 Astra*, *MiniMax M4*), adding 13-day cyber previews, tightening API usage limits, or triggering prompt-level fallbacks (like June's *Fable 5* rerouting) protects internal advantages without tanking general benchmarks.

2. **Agentic coding and cyber are the leading edge.** Because offensive cyber overlaps heavily with systems coding, software engineering is the exact domain where safety cover and competitive moat-building merge.

3. **We are early in the incentive flip.** If internal AI R&D speedups climb from 1.9x into 3x+ in 2027, the economic pressure to keep top coding and research checkpoints private will only grow.

## 6. Watch the Scoreboard Over the Next 60 Days

**[The Dulling Index](https://callmeloui.github.io/dulling-index/)** refreshes automatically every Monday from Epoch AI's public archive (code and CSVs on [GitHub](https://github.com/callmeloui/dulling-index)). Over the next 30 to 60 days, as independent SWE scores land for *Claude Fable 5.2*, *GPT-6.2 Astra*, *Gemini 4 Neon*, and early-2027 launches, we will get a clean public test: either the OpenAI and DeepMind coding gaps heal once eval sparsity clears, or they stick and spread as the public/private RSI gap widens in real time.

If frontier labs are entering a regime where their incentives reward hiding their best research models, the least the outside world can do is keep an independent, weekly scoreboard running.

*Interactive tracker (toggle MirrorCode or re-basket any of Epoch's 57 benchmarks live):* *[callmeloui.github.io/dulling-index](https://callmeloui.github.io/dulling-index/)* *· 5-page PDF brief:* *[paper.pdf](https://callmeloui.github.io/dulling-index/paper.pdf)* *· Code & data:* *[github.com/callmeloui/dulling-index](https://github.com/callmeloui/dulling-index)*
