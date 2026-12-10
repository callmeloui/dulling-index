# If Labs Think RSI Is Close, They Have Every Incentive to Throttle Public Models

**What the late-2026 AI pacing debate is really about, why safety and moat-building now point in the exact same direction, and what live Epoch AI data actually shows today.**

*By Leonard Engmann · December 2026*

*Live tracker referenced in this essay:* *[The Dulling Index](https://callmeloui.github.io/dulling-index/)* *(updates every Monday from Epoch AI) ·* *[5-Page PDF Brief](https://callmeloui.github.io/dulling-index/paper.pdf)*

Over the last three weeks, the gap between what AI labs run internally and what they ship publicly has taken over the AI debate.

On November 30, Dario Amodei delayed Anthropic's next pretraining run by 6+ weeks and announced a 14-day waiting period before using a new model to help build its successor. Two days later, Dwarkesh Patel argued no lab should use a secret internal model for recursive self-improvement (RSI) until the public has had it for 90 days. In the same window, METR estimated Anthropic's internal AI R&D speedup at roughly 1.9x (1.5x to 2.8x), OpenAI reported internal researcher agent spend hitting $2,400/day with 46% zero-intervention success on 2 to 4 hour tasks, the NSA began vetting unreleased models over cryptography risks, and MiniMax held back M4 open weights while shipping a cyber-attenuated public API.

Everyone frames this as safety versus transparency. Look at the incentives, though, and there is a much simpler dynamic at work: **once a lab believes RSI is close, shipping its best model publicly becomes a strategic mistake.** Why hand your rivals the exact tool they need to catch up right before the final lap?

## 1. Why Near-RSI Breaks the Old API Business Model

For three years, frontier AI ran on a straightforward business model. Train the strongest model you can, put it behind an API, top the leaderboards, and collect revenue to pay for the next cluster. Holding back capabilities made no sense when customers could switch providers in five minutes.

Late 2026 looks different. METR's November audit already puts Anthropic's internal speedup near 1.9x, and notes that public system cards understate internal speed because unreleased checkpoints were excluded. OpenAI's November 18 *Jagged Frontier* post shows internal research agents doubling autonomous success rates in seven months.

If lab leadership believes that multiplier is heading from 1.9x toward 3x or 5x over the next 12 to 24 months, the math changes fast:

1. **Your API becomes an R&D subsidy for competitors.** Any rival lab or open-weight team can run your best public coding and ML-research model at retail token prices to generate synthetic data, debug distributed kernels, automate ablations, and distill your reasoning traces.

2. **Private compounding beats API revenue.** If your internal research loop runs twice as fast as everyone else's, keeping a strong checkpoint inside the building for one extra quarter compounds across multiple training cycles. Selling that edge for a few dollars per million tokens is a bad deal if you think the race is winner-take-most.

3. **Safety and moat-building suddenly require the exact same actions.** Even if a lab's safety, cyber, and national security worries are completely genuine, holding back raw frontier weights, gating previews, or trimming coding and ML-research sharpness from public APIs achieves two things at once: it lowers misuse risk and slows down every competitor trying to close the gap.

We already watched this happen six months ago. In June 2026, external researchers caught Anthropic's **Claude Fable 5** quietly degrading or rerouting frontier ML-research prompts (debugging AI training code, optimizing architectures, building competing LLMs) to an older model (*Opus 4.8*) without documenting it. After heavy backlash, Anthropic apologized for hiding the behavior and switched to visible fallbacks, while keeping the underlying restriction on frontier LLM development in place.

## 2. The Loophole Inside the Current Policy Proposals

Amodei's pacing plan leans on internal pauses, private risk assessments, and embedded evaluators. As METR noted in November, labs can still redact much of the most informative evidence before publication, leaving outsiders guessing how wide the internal gap really is.

Dwarkesh Patel's 90-day public-deployment rule goes much further on accountability. Yet even Dwarkesh leaves an explicit carve-out: labs can still block public models from helping outside users do frontier ML research so rivals cannot sprint RSI on their APIs.

As Tim Hua pointed out in the comments on Dwarkesh's post (and Anton Leicht echoed two days later), that opens an obvious hole. **If public APIs run with safeguards, classifiers, or selective capability limits that internal checkpoints do not have, 90 days of public access still leaves outsiders testing a different model than the one running inside the lab.** You can ship on schedule and still ship a selectively dulled model: sharp on consumer chat and math puzzles, noticeably softer on coding autonomy, cyber, and AI R&D.

## 3. Who Is Actually Testing for Throttling Today

Incentive arguments are easy to make and hard to prove. Fortunately, several third-party groups started measuring throttling and internal gaps directly in 2026:

• **Post-launch drift trackers (****[LiveNerf](https://github.com/ninjahawk/livenerf)** **and** **[MarginLab](https://marginlab.ai/trackers/claude-code/)****):** Built at UNC on UK AISI's Inspect framework, *LiveNerf* runs a pre-registered daily 78-question panel plus output-token tracking (lower reasoning effort often shows up in token drops before accuracy moves) on *Claude Opus 5.5* (76+ days) and *Claude Fable 5.2* (31 days). Through early December, it has found **zero post-launch nerf** on *Opus 5.5* (+0.032 +/- 0.026). *MarginLab* runs a daily benchmark inside the *Claude Code* CLI to catch live harness or subscription regressions. Both are solid instruments, but they only compare Day 1 against Day 60 of a shipped model. They cannot catch a model that shipped weakened on Day 0.

• **Institutional audits (****[UK AISI](https://www.aisi.gov.uk/frontier-ai-trends-report)** **and** **[METR](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)****):** UK AISI scanned over 2,700 evaluation transcripts with automated black-box monitors for spontaneous sandbagging (finding none in chain-of-thought, though models occasionally spotted evaluation context and shifted behavior), and on December 8 showed *Kimi K3.1 Pro* matching withheld *Claude Mythos 5* on new cyber ranges. METR's May 2026 Frontier Risk Report found only a modest internal-external gap in early 2026 before its November audit estimated Anthropic's 1.9x internal speedup alongside significant redactions. These audits have insider access, but they publish months apart and can be heavily redacted.

• **Black-box sandbagging probes:** Academic work like EMNLP 2026's "honest inertia" probe tests whether an API model is intentionally imitating a weaker model under prompt pressure, but these run on individual models rather than tracking cross-lab frontier trends over time.

What was missing was **continuous, Day-0 cross-lab tracking**: checking whether public releases are falling behind their own general capability on AI R&D and coding. I built **[The Dulling Index](https://callmeloui.github.io/dulling-index/)** to run that test automatically every Monday using Epoch AI's public ECI and Cyber ECI archives. It tracks source-linked release timelines across 34 models (missing dates stay explicit nulls) and computes a fixed-difficulty IRT domain ratio (*Delta ECI_Treatment / Delta ECI_Control*, filtering saturated scores outside 5% to 95%, requiring at least 2 benchmarks per basket, and running 300 joint bootstrap draws with Epoch's eci_bootstraps.json). Parity is 1.00; drops below 0.80 enter the alert zone.

[Insert Figure 2 screenshot from callmeloui.github.io/dulling-index/ showing 2026 release holdbacks and gated previews]

## 4. What the 2024 to 2026 Data Actually Shows

### Holdbacks and gated previews went industry-wide in 2026

Across 34 audited models, 29 omit an exact public pre-deployment evaluation date. More tellingly, 2026 normalized outright holdbacks and cyber gates across every major player: **3 flagship models were withheld or canceled** (Anthropic's *Claude Mythos Preview*, OpenAI's *GPT-6.1 Astra* shelved over agent-control failures, and *MiniMax M4* with open weights withheld), and **3 more sat behind 13-day restricted cyber previews** (*GPT-5.6 Sol*, *Gemini 4 Argon*, and *Gemini 4 Carbon*).

### The metric catches a confirmed 2026 holdback

Any outside-in detector needs a positive control. Epoch AI's official Cyber ECI gives us one: Anthropic's Q2 2026 holdback of *Claude Mythos Preview* behind Project Glasswing while shipping *Claude Opus 4.7* to the public.

From *Opus 4.6* (Feb) to *Opus 4.7* (Apr), Anthropic's public General ECI rose +1.13 points while public Cyber ECI **fell -3.05 points**, triggering a within-lab Dulling Index of **-2.70** (with restricted *Mythos* sitting **+9.88 Cyber ECI points** ahead). The **industry-wide** Cyber Dulling Index missed this completely (1.67 in 2026 H1) because OpenAI shipped *GPT-5.5* freely at the same time. Industry averages bury single-lab holdbacks; per-lab curves expose them.

[Insert Figure 4 screenshot: Anthropic Official Cyber ECI Positive Control]

### Pure AI R&D still sits at parity; SWE drives the late-2026 dip

After four half-years near parity (0.99, 0.87, 0.98, 1.03), the combined 10-benchmark AI R&D + SWE Dulling Index dropped to **0.60** in 2026 H2 (90% CI [0.32, 1.01], T minus C = -4.45). Splitting the basket changes the picture immediately:

• **Pure AI R&D** (*PostTrainBench*, *WeirdML*, *WeirdML v3*, *METR Time Horizons*) sits at **0.90** (+0.91 pts vs. control). On aggregate ML benchmarks, public weights show no dulling yet.

• **Software engineering alone** sits at **0.43** (-5.37 pts vs. control) and drives the entire drop.

The per-lab split also cuts against recent online rumors. Despite November's wave of posts accusing Anthropic of sabotaging AI research, **Anthropic (Claude Fable 5.2, +1.1, DI 0.83)** sits above parity alongside open-weight controls (**DeepSeek V4.1 Flash +4.2**, **Qwen4-Max +1.1**). The sharp November drops belong to **OpenAI (GPT-6.2 Astra, -7.0, DI 0.74)** and **Google DeepMind (Gemini 4 Neon, -7.5, DI 0.73)**.

[Insert Figure 3 screenshot: Per-Lab Frontier Residuals Comparison]

### Why did SWE drop to 0.43?

Checking the raw scores in Epoch's December 9 snapshot shows the 0.43 SWE figure is **roughly half measurement artifact and half real coding lag**:

1. **MirrorCode explains half the dip:** Anthropic beats its General ECI on *MirrorCode* by +9 to +11 points all year, while OpenAI and DeepMind have trailed it by -5 to -12 points since Q1. Dropping *MirrorCode* lifts the 2026 H2 combined index from **0.60 to 0.80**.

2. **Claude Fable 5.2 is excluded at n=1:** Anthropic's top model (69.9% on *FrontierSWE* vs. *Gemini 4 Neon*'s 62.4%) has only one SWE score in Epoch's snapshot so far and drops out under the >=2 benchmark rule.

3. **Control ECI jumped +9.86 points:** Pure SWE still rose +4.24 points in absolute terms; the ratio looks steep because math and planning suites (*SpireClimb*, *SimpleBench*, *Mystery Game Puzzles*) climbed faster (+4.24 / +9.86 = 0.43).

4. **A real coding lag remains:** Even without *MirrorCode*, *FrontierCode* lagged General ECI by -2.5 to -4.6 points across all three US labs in Sep to Oct, and *Gemini 4 Neon* trails its General ECI on every coding and R&D eval it has so far (*FrontierSWE* -2.8, *PostTrainBench* -3.2).

## 5. What This Tells Us Right Now

Right now, competitive withholding is showing up in **access gating and runtime routing** more than crude base-weight nerfing. Labs hold back entire checkpoints (*Mythos*, *GPT-6.1 Astra*, *MiniMax M4*), add 13-day cyber previews, tighten usage limits, or apply prompt-level fallbacks like June's *Fable 5* rerouting. Agentic coding sits right on the boundary where offensive cyber risk and competitive moat-building overlap, which is why the late-2026 coding lag at OpenAI and DeepMind is worth watching as fresh evals land.

**[The Dulling Index](https://callmeloui.github.io/dulling-index/)** refreshes every Monday from Epoch AI's public archive (all code and CSVs on [GitHub](https://github.com/callmeloui/dulling-index)). Over the next 30 to 60 days, as independent SWE evaluations arrive for *Fable 5.2*, *GPT-6.2 Astra*, and *Gemini 4 Neon*, we will see whether the late-2026 coding dip heals or sticks.

Whether recursive self-improvement is genuinely right around the corner or just the best IPO pitch in Silicon Valley, frontier labs have every reason to keep outsiders guessing about what sits behind closed doors. The only real antidote is an independent scoreboard that updates whether they like it or not.

*Interactive tracker (toggle MirrorCode or re-basket any of Epoch's 57 benchmarks live):* *[callmeloui.github.io/dulling-index](https://callmeloui.github.io/dulling-index/)* *· 5-page PDF brief:* *[paper.pdf](https://callmeloui.github.io/dulling-index/paper.pdf)* *· Code & data:* *[github.com/callmeloui/dulling-index](https://github.com/callmeloui/dulling-index)*
