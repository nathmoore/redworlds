# 03 — The baseline walk: 2011 → 2025 → 2050 → 2100

**Status: CLOSED 2026-12-23** (opened 2026-11-11).

The design this plan builds is in [`../design/baseline_walk.md`](../design/baseline_walk.md):
the method, the steps, the inputs and their sources. This file is what a session reads
first: the intent, where to resume, the task list and the log of sessions. Decisions,
research and the record of earlier sessions are in three companion files, listed under
[The files of this plan](#the-files-of-this-plan).

**Outcome: met** (Nathan, 2026-12-23). The walk lands 4.6% under the record in 2023, and at 34.4 Gt in 2050 and 31.2 Gt in 2100 beside *Medium*'s
34 and 33. Every assumption is a row with a source. All nine tapes are solved on the walked worlds. The evidence for each criterion is in
[Checkpoint 3](#checkpoint-3-is-the-intent-met).

> **Unticked boxes below are history, not work.** This plan is closed: do not treat it as a to-do list or try to finish it. What it left
> open is in [`../backlog.md`](../backlog.md) § *The baseline walk: what it leaves out*, and electricity carries on in [plan 04](04-power-pathways.md).

**For Nathan: four things, none of them blocking** (kept current by plan 04's sessions; 2026-12-24).

1. **How clean is a world with no new policy?** Fossil plants make 24% of the world's electricity in 2050 at the pace now in use; the IEA has 31% if policy stays as it is
   and 23% if announced plans happen. A second pathway, *Frozen policy*, gives 32%, and the agent would pick it. Both are at the top of [plan 04](04-power-pathways.md). *Until then:* 24%.
2. **Is a TWh from a new plant worth a TWh of fossil power?** An hourly model says about half, and then a reactor, which is the brick, is worth 0.10 Gt and not 0.23, and every tin
   shrinks with it. The table is at the top of [plan 04](04-power-pathways.md); the agent would use it. *Until then:* one for one.
3. **Smart Grid:** five years to build, or working from the first year? **And are the suggested roundings of the tins right?** *Until then:* from the first year, and as suggested.
4. **May the commits be pushed?** *Until then:* they are only on Nathan's machine.

*Answered 2026-12-24:* the game opens in **2040**. The 2050 table is still one command away; how to undo it is in [`assumptions.md`](../design/assumptions.md).

**Deferred topics.** What else was in play, one line each, written to be pasted into a new conversation:

- Methane and nitrous oxide after 2011: every tape is measured in CO₂e, and these gases have no rule yet, which favours tapes that cut goods.
- What a TWh from a new plant really replaces, by season and hour (plan 04, task 14).
- Splitting the rest-of-Asia block's emissions by the CEDS record: it moves Europe and Central Asia's total by about 0.3 Gt.
- Cars and trucks apart in the road step: it brings down the electric-car and remote-work tapes.
- How the game states a temperature, when the walk alone gives about 2.5 °C and the published figure is 2.8 to 2.9.
- Whether the game opens in 2040 or 2050. Both tables are built, and the same covers serve both.
- Whether Smart Grid takes five years to build. Scored as ramping up from the first year until Nathan says.

## The sessions left

To carry on, tell a session **"continue plan 03"**. It takes the first row below that is not done.
One row is one sitting.

| | Session | Tasks | Status | What it needs from Nathan |
|---|---|---|---|---|
| | Growth, spending, electricity, steel and cement, road | [done cards](03-history.md#task-cards-that-are-done-moved-2026-12-23) | **Done** | |
| **S1** | Buildings, the simple version | [12](#s1-buildings) | **Done** 2026-12-23 | Nothing |
| **S2** | Aviation and shipping, the simple version | [17](#s2-aviation-and-shipping) | **Done** 2026-12-23 | Nothing |
| **S3** | The rest of industry, and refineries that follow the fuel burnt | [18 and 19](#s3-the-rest-of-industry) | **Done** 2026-12-23 | Nothing |
| **S4** | Scoreboard 2: does it hang together | [8](#s4-scoreboard-2) | **Done** 2026-12-23 | Checkpoint 2, answered 2026-12-23 |
| **S5** | The 2050 world goes to the game | [14](#s5-the-2050-world-goes-to-the-game) | **Done** 2026-12-23 | Nothing |
| **S5b** | Tapes swap energy, not money | [36, 37](#s5b-tapes-swap-energy-not-money) | **Done** 2026-12-23 | Nothing |
| **S6** | The sensitivity report | [31, 15](#s6-the-sensitivity-report) | **Done** 2026-12-23, ahead of S5's end | Nothing |
| **S7** | Close | [closing steps](#s7-close) | **Done** 2026-12-23 | Checkpoint 3, answered 2026-12-23 |

**The finish line** is a walk that is workable and can be defended: the four success criteria below,
with every domain at its level in [the table of levels](#levels-one-pass-across-every-domain) and
every loose connection either closed or stated with which way it leans. Anything that does not serve that goes to
[the bench](#the-bench), which becomes the backlog when the plan closes.

## Resume here

*Written 2026-12-23, eleventh session, after S5, S5b and S6.*

**Where the walk is.** 34.4 Gt in 2050 and 31.2 Gt in 2100, against Medium's 34 and 33, and 2,627 Gt in all from 2024 to 2100 against its 2,646.
Every use of fuel has a rule with a driver. Under a tenth of the fall from growth alone rests on the crude step. Walk `6c21beca4ce1`. Tables are in
[`how_we_predict_the_future.md`](../design/how_we_predict_the_future.md#the-walk-to-2100-three-runs).

**Where the tapes are.** All nine are solved on the walked worlds, for a game that opens in 2050 or 2040 (`just export-tapes 2040`). A TWh built
replaces a TWh. The game's own code was run on both tables and its totals agree on every tape; it would need to read the opening year from the
table for 2040, and `effect_profile` to draw the yearly line.

**Next.** Nothing here. Deeper work on electricity is [plan 04](04-power-pathways.md).

## The intent

**Designer intent (Nathan, confirmed 2026-11-11).** Walk the 2011 EXIOBASE table
forward ourselves, step by named step, so that the 2050 world the game is played in rests on
explicit, sourced assumptions about how the economy's structure changes: electricity,
electrification, sector composition, household spending, sector carbon efficiency. Check the
walk against what happened to 2025. From there the SSP2 "middle of the road" storyline guides
the assumptions we set, and published SSP2 projections are what we compare the result
against. Continue to 2100.

*Updated 2026-11-13 (Nathan):* the scenario is now named as CMIP7 *Medium*: SSP2 for people
and the economy, climate policy held at its 2025 level. The Medium pathway is the published
comparison. See *Decided*.

*Updated 2026-11-14 (Nathan, wording to confirm):* Medium is one trajectory from 2026 to
2100: the standard world we expect, with incremental progress. 2050 is where it is checked
and where the game is played, not where the method changes. A short list of technology
assumptions that nobody can be sure of (electric vehicles, fusion, data centres, carbon
storage and the like) is pulled out and stated as our own, each as one path to 2100, so the
game can hold them up and argue with them. See
[One trajectory to 2100](#one-trajectory-to-2100-and-the-assumptions-we-name).

**Success criteria.**

1. A 2025 world built from the 2011 table reproduces observed emissions by major sector and in
   total, with the remaining gap reported per sector.
2. Every assumption is one row in a committed ledger: a value, a source, a licence, and the
   name of the matching IPCC scenario variable, so it can be set beside any published run.
3. A 2050 world replaces both constants in `engine/intensity.py` (issue #17) and is shown
   beside the published CMIP7 *Medium* pathway with the differences explained.
4. A sensitivity report sets the large uncertain levers side by side — AI data-centre
   electricity, how soon fusion works, how fast solar and wind get cheaper — and shows where
   each does and does not move regional and world CO₂.

**Added rigour (agent).** Hindcast before forecast, five-year snapshots, the source register
and its licence test, and the one-home-per-change rule. They serve the intent by making the
walk checkable; drop any that stop doing so.

*Added 2026-11-15 (sixth session):* three rounds, each ending in the same scoreboard and a
checkpoint with the designer; a card for each task; and the plan's record moved into
companion files. They serve the intent by letting a session start from one short read and
by giving the designer three places to steer. Drop any that stop doing so.

---

## The files of this plan

| File | What it holds | Who reads it, and when |
|---|---|---|
| This file | Intent, where to resume, how a session runs, the scoreboard, the task list with a card per task, the session log | Every session, first, down to *The scoreboard*; then its own cards |
| [`03-decisions.md`](03-decisions.md) | What is waiting for the designer and by when, the open questions with their defaults, the open research rated, and everything decided | The designer, when he has time for a call. A session reads the entries its task card names |
| [`03-research.md`](03-research.md) | The research chunks and each result (R1 to R34), the variable inventory, what is blocked, what Medium changes in the inputs, how data is held | A lookup. A session reads the results its task card names, and no more |
| [`03-history.md`](03-history.md) | Every earlier handoff and session entry, the sprint plan, the task list as first written, the hindcast results of the first three sessions | Nobody by default. Read it to see how the thinking got here, or why the order changed |

The move was made on 2026-11-15. Sections were moved as written; nothing was condensed.
The convention is in [`README.md`](README.md#a-plan-is-workings).

## How a session runs

1. **Read** `AGENTS.md`, then this file down to *The scoreboard*. Then the cards for the session's tasks,
   and only what those cards name: results in [`03-research.md`](03-research.md) (search
   for `**R4 ·` to find result R4), entries in [`03-decisions.md`](03-decisions.md),
   sections of the design doc, modules. The history file is not required reading.
2. **Take the first session not done** in [the table](#the-sessions-left) and work to its
   finish line ("done when"). Then commit, bring the table and *Resume here* up to date, and stop. A
   fresh session on the next row reads less and thinks better than a long one running on. Two
   small rows in a sitting is fine where there is plainly room.
3. **Work on the defaults.** An open question has a default in
   [`03-decisions.md`](03-decisions.md); use it. Stop for the designer only where a card
   says so.
4. **A surprise becomes a task.** Write it into the list where its size earns a place (or
   onto [the bench](#the-bench)), say why in the session entry, and carry on with the task
   in hand.
5. **A task that will not finish is cut down, not carried.** Leave the simplest form that
   runs, mark its rows `placeholder`, and write what is missing onto [the bench](#the-bench).
   The scoreboard then says which simple parts deserve more depth.
6. **A hole in the research** is filled the way the earlier chunks were: one narrow
   question, a note saved as it goes, at most two running at once, on the cheapest model
   that can do it. Number it from R38 and add its result to
   [`03-research.md`](03-research.md). The session that writes a ledger row checks the
   figure it uses.
7. **Before stopping:** run `just qa`; tick the tasks done here; add a dated entry to
   [the session log](#session-log) (set out to do, how it went, found, changed in the
   plan, not verified); put anything that needs the designer under *Waiting for you* in
   [`03-decisions.md`](03-decisions.md); bring
   [`how_we_predict_the_future.md`](../design/how_we_predict_the_future.md) up to date
   with any step, input or default that changed (`AGENTS.md`, modelling discipline 6);
   rewrite *Resume here* above.

**Keep the main session on the logic** (Nathan, 2026-12-23). It holds the plan, how the parts connect, the
harness and the review. A long read, a data table or a narrow research question can go to a
subagent, one at a time and two at most, writing its note to `data/research/notes/` as it
goes. Commit after each piece that works. Then a usage limit in the middle costs one piece, not the session.

**Ask for a decision only at a checkpoint,** or where a wrong guess would be expensive to undo. Until then use
the default and add the question to [`03-decisions.md`](03-decisions.md).

**Build each step in replaceable parts** (Nathan, 2026-12-23). A part that predicts something
starts as the simplest honest version, a flat number or a trend, behind a function that can be
swapped for a fuller one later. The pattern and a worked example are in
[Start simple, leave a socket](../design/baseline_walk.md#start-simple-leave-a-socket).

Two rules from `AGENTS.md` bite hardest in this plan. **Nothing is tuned** to Medium, to
the IEA's scenario or to the game: a walk that lands away from a published path is a
finding to report. **Only openly licensed data is committed**; the tiers are under
[How data is held](03-research.md#how-data-is-held-four-tiers-proposed).

## Levels: one pass across every domain

*Added 2026-12-23, from Nathan's suggestion the same day.* The walk is a tree of domains, and each can be
modelled at several depths. Taking the same step in depth across all of them shows whether the assumptions
and connections fit, which going to the bottom of one domain at a time does not.

| Level | What it means |
|---|---|
| 0 | Frozen at 2011 |
| 1 | One rate a year |
| 2 | A simple rule with a driver: people, income, efficiency |
| 3 | A mechanism: things that are built, wear out and are replaced |

**Aim: each domain at the level its weight earns, and the ones that matter at 2 before any more go to 3.** A low
level is a fine place to finish where the domain moves little; the last column says why.

| Step | Now | Finish at | Session | Why there |
|---|---|---|---|---|
| 1 Economy size | 2 | 2 | done | Follows a published path |
| 2 Spending mix | 2 | 2 | done | 0.1 Gt |
| 3 Food and diet | 1 | 1 | – | About 0.3 Gt either way in 2050 (R21). Fuel burnt on farms follows people |
| 4 General productivity | 2 | 2 | done | Inside each use of fuel's yearly fall. Materials and services per unit of output stay at 2011 |
| 5 Electricity | 3 | 3 | done | The largest step |
| 6 Road transport | 3 | 3 | done | 6 Gt in 2050, 21 in 2100 |
| 7 Buildings | 2 | 2 | done | 6 Gt in 2050, 18 in 2100 |
| 8 Steel and cement | 3 | 3 | done | |
| 8 Other industry, heat plants, fuel supply | 2 | 2 | done | 12 Gt in 2050, 29 in 2100, with farms and railways |
| 9 Aviation and shipping | 2 | 2 | done | 1.5 Gt in 2050, 3.6 in 2100 |
| 10 Methane and nitrous oxide | 0 | 0 | – | No effect on CO₂ |
| 11 Data centres | 2 | 2 | done | A named assumption |
| 12 Capital | 0 | 0 | – | Small, except in wind and solar, which have their own recipes |
| 13 Trade | 0 | 0 | – | Under 1% of world CO₂ (R22) |

**What each part hands to the others.** Errors hide here, so a session that builds a step updates its rows.

| From | To | What is handed over | Now |
|---|---|---|---|
| Economy | Every need | Income and people | Connected |
| Road | Electricity need | What electric vehicles draw | Connected |
| Data centres | Electricity need | Their share of world electricity | Connected |
| Electricity need | Power plants | What must be generated; fossil fills the gap | Connected |
| Power plants | Coal, gas and oil supply | The fuel they buy | Connected, through the table's recipes |
| Buildings | Electricity need | Heating moved off fuel | Connected. Cooling is in the need curve already: hot countries have not outgrown it |
| Road, buildings, aircraft and ships | Fuel supply | Fuel no longer burnt is no longer refined | Connected, for every use of fuel, and from S4 for fuel put into stock and gas wells booked as investment. The money still flows |
| Aviation and shipping | The record | International flights and ships counted on both sides | Connected. Each region takes a fixed share of the world's, from the 2011 table |
| Every step | The crude rates | Rates re-fitted when a step before 2019 changes | By hand: `just fit-intensity` |
| Power, cars, buildings | Steel and cement | The materials they are built of | Open, and staying so: tonnes follow income. Not sized |
| The walk | The tapes | The world of the opening year, 2060 and 2100 | Connected. CO₂-equivalent is rebuilt on the way, and a fuel tape acts on the fuel still burnt |

## The scoreboard

One short report in a fixed form, printed by one job, at the end of each round. Because
the form does not change, two rounds can be set side by side and the designer can see
what the round bought. Task 3 starts the job and task 8 completes it.

1. **The past.** The walk's CO₂ in the last year of the record against the record: the
   world, the sector groups of the sector check, and the regions. Each beside its pass
   mark (Q2; proposed in R18).
2. **The path.** World fossil and industrial CO₂ at 2030, 2050 and 2100, and the total
   for 2024–2100, beside Medium's marker run, the range of the seven models that ran
   Medium, and the IEA's Current Policies Scenario at 2035 and 2050. The rate at which
   CO₂ per unit of GDP falls after 2050, beside the band of 1.4 to 1.85% a year (R17).
   Warming on a CO₂-only basis.
3. **The regions.** CO₂ at 2025, 2050 and 2100 for each game region, beside Medium's for
   the regions that line up with its own.
4. **Each step's weight.** The walk with one step left out, at 2050 and 2100.
5. **How much is still crude.** The share of the fall from the growth-only curve at 2050
   and 2100 that rests on rows marked `placeholder`.
6. **What changed since the last scoreboard,** in three lines, and the re-ranking of the
   tasks ahead that follows from it.

*Moved 2026-12-22 and 23:* Scoreboard 1, Scoreboard 0, the growth-only curve and the first numbers of round 1
are in [the history file](03-history.md#scoreboard-1-moved-2026-12-23), as written. The
latest scoreboard is below.

### Scoreboard 2b, 2026-12-23: solar and wind share what is left

After checkpoint 2's call 3 (run `walk`, stamp `6c21beca4ce1`). The past is unchanged: the new rule starts in 2026.

| World, Gt | 2 | **2b** | Medium | Seven models |
|---|---|---|---|---|
| 2040 | | **36.3** | | |
| 2050 | 31.2 | **34.4** | 33.9 | 29.3 to 38.4 |
| 2100 | 26.8 | **31.2** | 32.9 | 25.7 to 43.6 |
| Total 2024–2100 | 2,390 | **2,630** | 2,646 | |
| Fossil share of power, 2050 | 17% | **26%** | about 30% | |
| CO₂ per unit of GDP after 2050, a year | −1.54% | **−1.43%** | | band −1.4 to −1.85% |
| Warming in 2100, CO₂ only | 2.3 °C | **2.45 °C** | 2.46 °C | |
| Share of the fall that rests on the placeholder, 2050 | 8% | **9%** | | |

**What it says.** The world total is now almost on Medium's, and that is a result and not a target: the rule was chosen because Europe with 1% fossil power
under frozen policy could not be defended. The regions still differ. In 2050 USA and Canada is 1.7 Gt over Medium and Europe and
Central Asia 1.0 over; South Asia is 1.3 over in 2050 and 2.2 under in 2100. After capture and removal, which start in 2050, 2100 is 30.4 Gt.

### Scoreboard 2, 2026-12-23

After every step of round 2 (run `walk`, stamp `19e8413b98ab`).

| World, Gt | Scoreboard 1 | 1b | **2** | Medium | Seven models |
|---|---|---|---|---|---|
| 2023, against the record | −0.1% | −0.5% | **−4.6%** | | |
| 2050 | 40.0 | 34.8 | **31.2** | 33.9 | 29.3 to 38.4 |
| 2100 | 55.7 | 44.8 | **26.8** | 32.9 | 25.7 to 43.6 |
| Total 2024–2100 | 3,420 | 2,960 | **2,390** | 2,646 | |
| CO₂ per unit of GDP after 2050, a year | −0.58% | −0.74% | **−1.54%** | | band −1.4 to −1.85% |
| Warming in 2100, CO₂ only | 2.8 °C | 2.6 °C | **2.3 °C** | 2.5 °C | |
| Share of the fall that rests on the placeholder, 2050 | 64% | 46% | **8%** | | |

**Against the record of 2023:** the world, all four regions that have a mark and seven of ten sector groups pass. Shipping
(−27%), rail and pipelines (+16%, 0.05 Gt) and waste (0.1 Gt) fail; all three are as far out in the 2011 table.

| Region, walk / Medium, Gt | 2025 | 2050 | 2100 |
|---|---|---|---|
| Mainland East Asia | 12.9 / 12.5 | 6.5 / 7.6 | 2.6 / 3.0 |
| Europe and Central Asia | 5.9 / 6.1 | 4.5 / 3.8 | 3.3 / 2.5 |
| USA and Canada | 5.5 / 5.3 | 3.9 / 2.6 | 2.4 / 1.8 |
| Africa and Middle East | 3.7 / 4.5 | 5.4 / 6.4 | 8.6 / 8.4 |
| South Asia | 3.8 / 3.7 | 6.1 / 5.4 | 6.4 / 9.6 |
| South East Asia and Pacific Ocean | 3.4 / 3.5 | 3.0 / 3.5 | 2.3 / 3.1 |
| Latin America and the Caribbean | 1.7 / 1.8 | 1.7 / 2.5 | 1.3 / 1.8 |

| Weight of each step, Gt | 2050 | 2100 |
|---|---|---|
| Electricity mix | +20.8 | +35.5 |
| Other fuel | +12.0 | +28.7 |
| Buildings | +6.4 | +17.8 |
| Road transport | +5.9 | +21.4 |
| Crude intensity (placeholder) | +4.3 | +10.5 |
| Steel and cement | +3.4 | +4.9 |
| Aviation and shipping | +1.5 | +3.6 |
| Economy size | +0.4 | +0.5 |
| Spending mix | −0.1 | −0.1 |
| Electricity use | −0.5 | −0.3 |
| Total fall from growth alone | 52.7 | 128.4 |

**What it says.**

1. **The walk hangs together.** Every use of fuel has a driver, the connections below were checked one by one, and one was
   leaking: gas wells and fuel put into stock grew with the economy. Closing it took 0.3 Gt off 2050 and 1.0 off 2100.
2. **It is inside the published range, near the foot of it in 2100.** It sits 2.7 Gt under Medium in 2050 and 6.1 in 2100.
3. **The match to 2023 proves less than it did.** Most uses of fuel are set to the record. Power, steel and cement, fuel supply and the
   2011 levels are what is still tested. The world is further under than in 1b because the walk no longer grows much faster than the
   record (13% since 2011 against 11%), which had been covering the table's own shortfall: 6% in 2011.
4. **One assumption explains the gap to Medium.** Power falls to 17% fossil in 2050, and in Europe and Central Asia, Russia
   included, from 41% to 1%. With policy held at 2025 that is hard to defend. The 75% ceiling was read off a *net-zero* mix and
   applied to all generation. Read as 75% of what hydro and nuclear leave, the world is 26% fossil and the walk gives 34.5 Gt
   in 2050 and 31.2 in 2100 ([the test](../design/how_we_predict_the_future.md#electricity-forward-the-three-ceilings)).
   It is call 3 at checkpoint 2.

## One trajectory to 2100, and the assumptions we name

*Added 2026-11-14 (fifth session), from Nathan's note the same day. It says how the rest of
this plan is to be read. It does not change the task order.*

**The framing.**

1. Medium is the scenario: a standard, fairly successful world, with incremental progress
   from 2026.
2. It is one continuous path from 2026 to 2100. 2050 is a checkpoint and the year the game
   is played in.
3. A short list of uncertain technology assumptions is ours, stated out loud, each as one
   path from 2026 to 2100, so the game's story can test them.

**What that means for the wording used elsewhere in this plan.**

- **"A rule for 2050–2100" means how the 2026 path continues.** It is not a second method.
  The inventory splits its columns at 2050 because the sources split there: the IEA's
  scenario stops at 2050, and Medium, which runs to 2100, can be cited but not copied.
- **One storyline is not one rate.** Medium's own pace changes along the way. Income per
  head grows 1.9% a year to 2050 and 1.6% after. Energy per unit of GDP falls 1.9% a year
  and then 1.0%. CO₂ per unit of energy falls 1.2% a year and then 0.7% (marker run,
  re-read 2026-11-14, chunk R3). So CO₂ falls to 2050 and is flat after. "Half the rate
  after 2050" describes Medium's path; it is not a departure from it.
- **Prefer a rule that slows by itself.** A saturation level, a stock that turns over, a
  learning curve, a share approaching a floor: fitted on the years before 2050 and left to
  run, each gives the slowdown without a switch at 2050. Halving the rate is the fallback
  for a lever with no mechanism yet (the crude step of task 5). The check on the whole,
  from R17: after 2050 the world's CO₂ per unit of GDP should fall about 1.6% a year
  (1.4 to 1.85), which is where Medium, its seven models and the NGFS runs all land.
- **The world total is flat after 2050; the regions are not.** In Medium's marker, China
  and its neighbours fall from 12.5 Gt in 2025 to 3.0 Gt in 2100, India and its neighbours
  rise from 3.7 to 9.6 Gt, and Africa from 2.2 to 6.5 Gt (R3). A game with regions needs
  the second half of the century for that reason more than for the total.

**Two kinds of ledger row.** *Background* rows follow the published path (population, GDP,
steel and cement, general efficiency). *Named assumptions* are ours. Each carries a central
path to 2100, a range, its effect on CO₂ at 2050 and 2100, and a line saying where it
differs from the IEA's scenario and from Medium. The ledger loader of task 7 gains a `kind`
column for this; the sensitivity report of task 15 is the report on the named assumptions.

**Candidates.** Success criterion 4 names the first three; Nathan's note adds the next two.
The list is his to set (Q17).

| Named assumption | Step | Stated as | Central path so far | Range | Chunk |
|---|---|---|---|---|---|
| Data-centre electricity | 11 | A ceiling on its share of world electricity | The IEA's base case to 2035 (1,200 TWh), then an S-curve to 7%: 2,260 TWh in 2050, 6,730 in 2100 | Ceilings of 2.5% and 12%: 2,570 to 11,900 TWh in 2100 | R14, done |
| Fusion | 11 | The year it first supplies power, and a build rate | None by 2050 (decided 2026-11-14). Proposed: first power in 2060, 100 GW and 0.7% of electricity in 2100 | None this century, to an earlier start at fission's pace: 2.5% or more in 2100 | R15, R28 |
| Solar, wind and battery cost and pace | 12, 5 | A learning rate per technology; a rate and a ceiling for the share of generation | Way et al. 2022 for cost. Share: an S-curve to 75%, 64% of generation in 2050 | Ceilings of 60% and 90% | R27, done |
| Electric vehicles | 6 | Share of sales by region; the fleet follows by turnover | The IEA's scenario: about 40% of car sales in 2035, held | The IEA's stated-policies case; China's path | R12 |
| Carbon capture, storage and removals | Outside the table | Gt a year captured, and removed from the air | None until 2050 (decided 2026-11-15); then rising to capture 0.47 Gt and removal 0.4 Gt a year in 2100. Under 2% of the baseline over 2050–2100 | Up to about 500 Gt over 2050–2100, bounded by the fastest growth with precedent (Kazlou et al. 2024) | R25, R28 |
| Cooling | 7 | The share of households with an air conditioner, by region | Rising with income to a ceiling set by climate; about 2,100 TWh in 2035 | To set | R14 |
| Electrification of heating | 7 | The rate at which heating moves off fuel burnt on site | Slow to 2050, as in the IEA's scenario; then 0.8% a year as boilers are replaced | 0.3 to 1.5% a year | R13 |

Cooling and heating were added on 2026-11-15. Small reactors stay inside nuclear (R15).

*From 2026-11-16 (task 29):* the form of each row, its central value and range, and the
published views either side are set out in [`technology_change.md`](../design/technology_change.md). Task 7 writes the rows from that
page. Each row with a curve is stated as its three dials: start, speed and ceiling. The
electric vehicle row's central value is an open choice there (a level or a growing share
of sales); its default is a growing share, with the IEA's level share as the low case.

**A choice inside this (Q18).** A named assumption can carry our own view in its *central*
value, or only in its *range*. If the central values stay with the published path, the
baseline can still be set beside Medium and the differences are few. If a central value is
ours (say fusion from 2060), the baseline leaves Medium from that year and the comparison
has to explain it.

## The task list

One list, taken from the top ([How a plan runs](README.md#how-a-plan-runs)), in three
rounds. The first builds every step in its crudest honest form, from 2011 to 2100, so
there is a whole walk to measure. The second takes depth to the steps the scoreboard
shows matter. The third reports the named assumptions and closes. The past is not a
round of its own: each step is fitted on the early years of the record, tested on the
later ones and run to 2100 in the same task, so the hindcast is the test every step
passes through.

Task numbers are those of the list of 2026-11-14
([kept as first written in the history file](03-history.md#the-task-list-as-of-2026-11-14-superseded)), so a research chunk or a question that
names a task still points at the right one. New tasks continue from 27. **Depth** is the
level a step is taken to: *deep* (mechanism modelled from physical data), *medium* (a
measured trend with a stated rule), *assumption* (one stated row, held or on a simple
path).

The rounds as they stood until 2026-12-23 are [in the history file](03-history.md#the-rounds-as-planned-until-2026-12-23).
*Reordered 2026-12-23 (Nathan):* the open cards below are in the order of [the sessions left](#the-sessions-left).
Buildings is taken in a simpler form than its card first asked, aviation and shipping (17) and industry (18) come off
the bench at the same simple level, and Europe's steam (13), the tapes after 2050 (26) and the page on using your
own data (28) go to the bench. The reasons are in the tenth session's last entry.

### S1: buildings

Done 2026-12-23; the card is in [the history file](03-history.md#task-cards-that-are-done-moved-2026-12-23), what was
built in [step 7](../design/how_we_predict_the_future.md#7-buildings).

### S2: aviation and shipping

Done 2026-12-23; the card is in [the history file](03-history.md#task-cards-that-are-done-moved-2026-12-23), what was
built in [step 9](../design/how_we_predict_the_future.md#9-aviation-and-shipping).

### S3: the rest of industry

Done 2026-12-23; the card is in [the history file](03-history.md#task-cards-that-are-done-moved-2026-12-23), what was
built in [step 8](../design/how_we_predict_the_future.md#8-the-rest-of-industry-and-other-fuel) and
[the fuel chain](../design/how_we_predict_the_future.md#crude-intensity-steel-cement-and-fuel-supply).

### S4: scoreboard 2

Done 2026-12-23: [Scoreboard 2](#scoreboard-2-2026-12-23). The card is in [the history file](03-history.md#task-cards-that-are-done-moved-2026-12-23).

### S5: the 2050 world goes to the game

- [x] **Task 14 · Replace the constants in `engine/intensity.py` with the 2050 world**
  (issue #17), and re-export the tapes with the stamp in the export.
  - *Also here (from task 27).* The tapes still solve on `baseline_2011_agg7`, where the
    rest-of-Asia block is whole. Moving them to a split world makes at least one cover
    1.09 bricks, so covers are re-sized in this task, once; then the unsplit world goes.
  - *After 2050* a tape is scaled along the baseline's own curve (the default on Q14). Re-solving at later years is on the bench.
    *Superseded 2026-12-23:* one curve does not fit all tapes, so each is solved in the opening year, 2060 and 2100, with straight
    lines between. From 2050 to 2100 world CO₂ falls 9%, nuclear's effect 32%, the gas ban's 52% and Buy Less's 2%.
  - *Done when* no tape reads the two scalars. This meets success criterion 3.
  - *Gate.* Q10, which is the designer's call at checkpoint 2, with the pass mark (Q2).

### S5b: tapes swap energy, not money

New 2026-12-23, from two decisions of the same day ([Decided](03-decisions.md#decided)).

- [x] **Task 36 · A TWh built replaces a TWh of fossil power.** `apply_build_operation` moves the same *money* out of fossil
  electricity as the built power is worth. It moves the same *energy* instead, as the walk's own electricity step already does
  (`engine/electricity.py`), with each technology at its own price.
  - *Measured in the table's own kWh,* as the walk's electricity step does. The table books much of the region's heat-and-power
    generation under steam, so its fossil pool is smaller than the real one (526 TWh in 2050, against about 790 in the walk's
    electricity table). Its CO₂ per kWh is still right for the kWh it has, which is what a swap needs. The pool only caps how many copies fit.
  - *A starting point, with a socket.* How much fossil power a TWh replaces depends on when the plant runs and what is already on the
    grid (Nathan, 2026-12-23). So it is a stated factor for each technology, 1.0 for now, that a fuller rule can replace
    ([plan 04](04-power-pathways.md), task 14).
  - *Measured first,* as the backlog asks: TWh built against TWh replaced, and each build tape before and after.
  - *Done when* a built TWh replaces one TWh in every world a tape is solved in, the covers are re-sized once, and
    both exports are written again.
  - *Done 2026-12-23.* Ten reactors replaced 33 TWh of the 95 they make; now 95. A year of them saves 59 Mt CO₂e in 2050 and not 19, so
    the brick is 1.787 Gt (2.305 from 2040) and not 0.515, and every cover grew by about 3.5 to match. Geothermal went from 0.07 of a brick to one.
- [x] **Task 37 · Home heating, as a concordance from use to product.** One committed table: energy for heating rooms and water,
  by fuel, for Europe and Central Asia, from Eurostat's household energy by use (`nrg_d_hhq`, open licence, 37 countries).
  - *It serves* the gas ban now, and heat pumps and a lower thermostat when they become tapes. The gas ban moves the fuel
    that heats, and not everything booked under gas distribution.
  - *The sum is MacKay's:* heat needed = temperature gap × how leaky the home is; fuel = heat ÷ the heater's efficiency. A
    thermostat tape moves the first term, insulation the second and a heat pump the third.
  - *Done when* the gas ban reads its share of household emissions from the table, and not from the 27.4% inferred today.
  - *Done 2026-12-23.* Gas is 30.4% of household direct CO₂ and 29.4% of CO₂e. The score per home fell 6%: the single share had credited the ban
    with methane from wood and coal fires. A heat pump now replaces a 90% boiler (0.30, was a third). The cover is 26 million homes.
  - *Later, by the same pattern:* cooking, hot water, commuting.
  - *Read.* R39.

### S6: the sensitivity report

Done 2026-12-23: [what each named assumption is worth](../design/how_we_predict_the_future.md#what-each-named-assumption-is-worth).

- [x] **Task 31 · Connect capture and removal.** Outside the table; small. *New
  2026-12-22.* Their rows are in the ledger and nothing reads them.
  - *Done when* the walk's report shows CO₂ before and after capture and removal, from the
    ledger's rows, zero until 2050.
  - *Read.* R25, R28, R30.
- [x] **Task 15 · The sensitivity report.** Each named assumption at its low, central
  and high value: data centres, fusion, the ceiling and pace of solar and wind and their
  cost, electric vehicles, capture and removal, cooling, heating.
  - *Done when* each one's effect on world and regional CO₂ at 2050 and 2100 is in one
    table. This meets success criterion 4.
  - *Read.* R14, R15, R27, R28, R29, R30, R31, R33.
  - *From task 29.* Each assumption is varied one dial at a time. Beside each path, the
    two checks [`technology_change.md`](../design/technology_change.md) asks for: its yearly addition against the record
    (the outside view), and for technologies that wait on policy, the share history says
    gets built. The table sets our central value beside the schools the page names.

### S7: close

- [x] **Close.** Harvest decisions into `assumptions.md`, migrate what is open and the bench to the
  backlog, write the deferred topics, stamp the header (`AGENTS.md`, modelling
  discipline 5). The designer says whether the intent is met.

#### Checkpoint 3: is the intent met

| Criterion | Reading | Where |
|---|---|---|
| 1. The past, by sector and in total | Met. 4.6% under the record in 2023; seven of ten sector groups inside their marks, and the three that miss (shipping, rail and pipelines, waste) are as far out in the 2011 table | [Scoreboard 2b](#scoreboard-2b-2026-12-23-solar-and-wind-share-what-is-left) |
| 2. Every assumption a row with a source | Met | `data/baseline/`, `data/README.md` |
| 3. A 2050 world in place of the two constants, beside Medium | Met. `engine/intensity.py` is gone; 34.4 Gt against 34 | [S5](#s5-the-2050-world-goes-to-the-game) |
| 4. A sensitivity report | Met. How far solar and wind go matters most, about 4 to 5 Gt either way in 2050. How fast they get cheaper does nothing yet, because the mix does not follow cost | [The report](../design/how_we_predict_the_future.md#what-each-named-assumption-is-worth) |

What it does not do, and what each gap is worth, is in [the table of levels](#levels-one-pass-across-every-domain) and [the bench](#the-bench).

### The bench

Good to have, and not needed for [the finish line](#the-sessions-left). S4 may promote one; the rest
go to the backlog when the plan closes. In the order the evidence so far suggests.

| Task | Step; depth | What is known |
|---|---|---|
| 4 · Growth by kind of demand | 1; medium | *Benched at checkpoint 1, 2026-11-16.* About 0.15 Gt in the hindcast (R5, R6); after 2025 its effect is largely the steel and cement task 9 carries. [Its card](03-history.md#task-cards-that-are-done-moved-2026-12-23) |
| 16 · Poorer regions' budgets coming to look like rich ones | 2; medium | The task as first written is met: the spending step cannot run away (R16). What is left is a convergence rule, under 0.5 Gt in 2050 |
| 34 · Steel by where it is used | 8; medium | *New 2026-12-23 (task 9).* The rule reads steel where it is made, so a region that imports it looks like a slow builder (Africa and the Middle East close 0.4% of the gap a year). The table's own trade shares could turn tonnes made into tonnes used. Leans low after 2050 |
| 21 · Methane and nitrous oxide | 10; assumption, then medium | No effect on CO₂. Needed to compare with Medium in CO₂-equivalent, and for the temperature the game states |
| 20 · Trade: measure, then state | 13; assumption | Under 1% of world CO₂; moves CO₂ between regions (R22) |
| 22 · Food and diet | 3; assumption | About ±0.3 Gt in 2050; needed by the diet tapes more than by the baseline (R21) |
| 23 · Demographic inputs to step 2 | 2; assumption | Age is in KC's file (R2); household size has no source |
| 24 · Capital coefficients stored separately; the 2011 construction trough | 12; medium | |
| 25 · The economy-size step at 7 and at 49 regions | | Closes Q1 |
| 35 · A ceiling on solar and wind for each region | 5; medium | *New 2026-12-23 (task 10).* One ceiling for all leaves no fossil power in Europe and Latin America by 2050, where hydro and nuclear already fill much of the grid. *Tried in S4:* 75% of what hydro and nuclear leave gives 26% fossil in 2050, and 34.5 and 31.2 Gt. **Taken 2026-12-23,** and carried on in [plan 04](04-power-pathways.md) |
| 33 · Central Asia's own emissions | 1; medium | *New 2026-12-22 (task 27).* The split gives each part of the rest-of-Asia block the same emissions per euro. The Caucasus and Central Asia get 0.20 Gt in 2011 against 0.52 on record. It hides about 0.4 Gt of Europe's excess in the region the tapes are set in, so take it beside task 13. Splitting the block's emissions by the CEDS record, sector by sector, would fix it |
| 13 · Europe and Central Asia's steam product | 5; medium | *Largely met 2026-12-23: S3 set heat plants to the record in every region.* *Benched 2026-12-23.* 0.4 Gt in the region the tapes are set in. The region is inside its pass mark (8% over); power in it reads 20% under the record from 2011, which is the table's own booking |
| 26 · Tapes after 2050 re-solved at later years | | *Done 2026-12-23 in S5:* solved in the opening year, 2060 and 2100 |
| 28 · The page "Using your own data for a step" | | *Benched 2026-12-23.* Wanted, and easier to write once the steps have settled |
| 30 · Urban and rural households | 2; medium | *New 2026-11-16 (task 29, R34).* Second order for the world total; the gap is large in China (about 2.6×, mostly income) and small in India. Urban form already enters as a ceiling on cars and floor area (tasks 11, 12) |

Carried over, small: at S7 bring the source register in the design
doc up to date with the licences read on 14 and 15 November.

## Session log

Newest first. One entry per session: what it set out to do, how it went, what it found,
what changed in the plan, and what it did not verify. Entries before the tenth are in
[`03-history.md`](03-history.md), as written.

### Twelfth session, 2026-12-23: the brick becomes one reactor, and the plan closes

**Set out to do.** Nathan's answers: the intent is met; the brick is one reactor and not ten; it stays on CO₂e.

**Found.** One reactor is worth 0.179 Gt from 2050 and 0.231 from 2040, a tenth of ten to three figures, so the bend in the build solve is too small to
matter. Every other cover was solved again. The same rounded covers hold for both openings, within 7 and 8% of a brick. Smart Grid used to fall short of a brick
and now has two in it.

**Changed.** Covers, `BRICK_TONNES`, the contract, tape records and tests. The bench and the open questions are in the backlog. The source register has the
licences read since 14 November.

**Not verified.** The notebooks in `examples/`.

### Eleventh session, 2026-12-23: the tapes move to the walked world

**Set out to do.** Nathan's answers at Checkpoint 2; then S5, S6 and, from two more decisions on the way, S5b.

**Found.**

1. **Solar and wind share what other clean supply leaves** (call 3). Fossil power is 26% in 2050, and the world 34.4 Gt and not 31.2
   ([Scoreboard 2b](#scoreboard-2b-2026-12-23-solar-and-wind-share-what-is-left)).
2. **The CO₂-equivalent row was stale in every walked world,** at 92 Gt in 2050. Rebuilt, it is 62.
3. **One curve does not fit every tape after 2050.** The gas ban loses over half its yearly effect by 2100 and Buy Less 2%. Each is solved in three worlds or four.
4. **A reactor replaced a third of what it made.** The build step moved money, and Europe's fossil power costs three times nuclear's per TWh in the table. Swapping energy
   triples it, takes geothermal from 0.07 of a brick to one, and makes the brick 1.787 Gt.
5. **The gas ban's old share was nearly right for the wrong reason.** 27.4% against 30.4% from Eurostat's survey, but it had carried other fires' methane with it.
6. **75% is about what two hours of batteries allow** ([plan 04](04-power-pathways.md)). It was a judgement and now has a cause.
7. **The two sides disagreed on Smart Grid's curve.** Its record said five build years and the engine scored none. The export now states what was scored.

**Changed in the plan.** Tasks 36 and 37 are new and done. Plan 04 is written. Bench rows 26 and 35 are done.

**Checked.** 598 unit tests and all integration tests pass, the one that had been failing among them. The game's PHP and JavaScript were run on both tables: totals agree on
all nine tapes. Eurostat's licence and the CO₂ factors of five fuels were read at a source.

**Not verified.** The notebooks in `examples/`. A complete `just walk-baseline` with 2060 in its list (2060 was built with the same code and matched the walk's curve). The
methane and nitrous oxide factors of home fuels. Whether 129 g a kWh is right for geothermal plants.

### Tenth session, S4, 2026-12-23: scoreboard 2

**Set out to do.** The report, a check of every row of the two tables under [Levels](#levels-one-pass-across-every-domain), and the integration tests.

**Found.**

1. **A leak in S3's fuel chain.** USA and Canada's fuel supply stayed at 0.6 Gt to 2100 while the fuel burnt there halved. The table books gas
   wells as investment and puts some fuel into stock. Neither burns anything, so both kept growing with the economy. They now move with the fuel the
   burners need (`engine/fuel_chain.py`), and fuel supply's rates were re-fitted. The world goes from 31.5 to 31.2 Gt in 2050 and from
   27.8 to 26.8 in 2100. S3's entry below has the numbers from before.
2. **The ceiling on solar and wind is the one thing that would change the story.** A test, not in the walk, is in
   [Scoreboard 2](#scoreboard-2-2026-12-23), point 4. The card allows one deepening here; it was left for Nathan because it was already on the list as a call.
3. Every other row of the two tables stands.

**Changed in the plan.** Checkpoint 2's call 3 now recommends a yes. Scoreboard 1b moved to the history file.

**Checked.** All 17 integration tests were run: 16 pass. The one that fails is the one known
(`test_product_lifetime_cover_is_solved_independently_on_the_cached_world`): the longer-lasting-products cover is worth 1.2 Gt, and the test wants over a
quarter of its 11.1 Gt ceiling. Covers are re-sized in S5, so it waits for that.

### Tenth session, S3, 2026-12-23: tasks 18 and 19, the rest of industry

**Set out to do.** A stated reason for every rate after 2025, and refineries that follow the fuel burnt.

**Built.** `jobs/other_fuel.py` with its fit: industry other than steel and cement against income, and heat plants, farms, railways and
waste by the number of people, each after its record to 2023. `engine/fuel_chain.py` and `jobs/fuel_supply.py`: fuel products emit for the fuel
still burnt, followed up the chain. The crude step keeps steel and cement per tonne, and fuel supply.

**Found.**

1. **The world is at 31.5 Gt in 2050 and 27.8 in 2100,** from 34.0 and 36.5 (run `walk`, stamp `bd92c587825c`). Warming in 2100, CO₂ only, is 2.4 °C.
2. **The crude step's weight fell from 11.8 Gt to 4.0 in 2050, and from 25.6 to 9.5 in 2100:** 8% and 7% of the fall.
3. **Heat plants had no rule at all,** and grew with the economy to 5.1 Gt in 2100, 14% of the world. Not on the card; taken because it was larger than most of what
   was. They follow people now: 1.3 Gt.
4. **The past fits better without tuning.** Europe and Central Asia's miss in 2023 went from 0.6 Gt to 0.1, and fuel supply needs a rate of about 1% a year either way, not 2% down, everywhere but
   South Asia.
5. **East Asia's −9.1% a year was never explained,** and is no longer used: its other industry did not grow, and the step follows the record.
6. **CO₂ per unit of GDP falls 1.48% a year after 2050,** inside the published band for the first time. No rule was set to reach it.
7. **The walk now sits under Medium, as scoreboard 1b said it might.** Power is why. With the 60% ceiling it is over Medium (36.3 and 35.0).
8. **Industry leans low beside the IEA** (down 9% to 2050, against up 27%), and its curve lost to "nothing changes" on held-back years. For Nathan to hear.

**Changed in the plan.** Task 13 is largely met. Call 3 at checkpoint 2 is the one that matters most.

**Not verified.** The IEA's figures by sector are from its Annex A, which is not openly licensed; they are quoted and not in any input. The
integration tests were not run; S4 runs them.

### Tenth session, S2, 2026-12-23: task 17, aviation and shipping

**Set out to do.** The simple version: international trips counted on both sides, the record to 2023, then flying against
income and freight against world GDP.

**Built.** `jobs/aviation_shipping.py` and its fit, `jobs/fit_aviation_shipping.py`. Aviation and shipping are two groups of the check,
and *rail and pipelines* is what is left of transport for the crude step, re-fitted. The rows of the walk that set a group's
CO₂ now share one function, `sector_groups.set_group_co2`.

**Found.**

1. **The world is at 34.0 Gt in 2050 and 36.5 in 2100,** from 34.3 and 36.7 (run `walk`, stamp `bd1c9f18eecd`).
2. **The check now compares like with like, and the world is 5% under the record,** not 0%. The earlier match left 1.4 Gt of
   international trips out of the record and kept them in the walk.
3. **Shipping fails its mark (27% under).** The 2011 table holds 0.75 Gt where CEDS has 1.02; the step carries that gap forward. Rail
   and pipelines fail too (0.06 Gt over).
4. **The curve for flying lost to simpler rules on held-back years** (32% against 10% for growth in step with income). Kept because it has a ceiling.
   Aircraft rise 26% to 2050, where the IEA's Current Policies has 53% (2026 edition). Leans low.
5. **The IEA's 2026 tables were read for this step,** and correct S1: its buildings fall 5% to 2050, not the 10% of the 2025 edition. Ours fall 10%.
6. **Aircraft use the IEA's 0.9% a year and not the fitted 1.5%,** since fuller aircraft were part of the past saving. For Nathan to hear, not
   a question.

**Changed in the plan.** Nothing in the order.

**Not verified.** The 0.9% a year is the 2025 edition's, as read in the variable inventory; the 2026 tables give 1.0% when worked out from
CO₂ and passenger-kilometres. The integration tests were not run.

### Tenth session, S1, 2026-12-23: task 12, buildings

**Set out to do.** The simple version: the record to 2023, fuel against income after it, and heating that moves off
fuel from 2051.

**Built.** `jobs/buildings.py` and its fit, `jobs/fit_buildings.py`. The check's combined group is now two, *buildings* and
*other transport*, and the crude step keeps only the second. Its rates were re-fitted. The heating rows moved from the stated
ledger to `buildings.csv`, where the walk reads them.

**Found.**

1. **The world is at 34.3 Gt in 2050 and 36.7 in 2100,** from 35.0 and 41.1 (run `walk`, stamp `572f38df5055`). The
   crude step had let heating grow with the economy. The placeholder's share of the fall is a quarter, from a third.
2. **Income explains heating poorly, as the card warned.** On years held back the rule ties with "nothing changes". Each region
   keeps its own level; it is fitted for how income and time move it, and does better than no change over twenty years and more.
3. **Buildings fall 10% to 2050, as the IEA's Current Policies has it,** and were not fitted to that.
4. **Cooling is in the electricity curve already.** Hot countries have not outgrown it. No part was added, and cooling has no
   dials of its own any more (Q16).

**Changed in the plan.** Nothing in the order. *Other transport* now stands alone in the check and fails it, for the reason S2 is there to fix.

**Not verified.** The 1.5 kWh a kilogram for electric heating rests on one IEA commentary, read in extract. The IEA's −10% is its
2025 edition's. The integration tests were not run.

### Tenth session, after the reorder, 2026-12-23: electric cars follow the IEA by region

**Set out to do.** Nathan's call: take the pace of electric-car sales from the IEA's 2026 outlook, by region.

**Built.** A region with a published share for 2035 climbs at the speed that gets it there (`sales_curve` in
`jobs/road_transport.py`): Mainland East Asia, Europe and Central Asia, South East Asia and Pacific Ocean. The other four keep 0.06.

**Found.** The world goes from 35.4 to 35.0 Gt in 2050 and from 41.3 to 41.1 in 2100 (run `walk`, stamp
`35043f694ba4`). The faster cars also need more electricity, so the walk falls by less than road CO₂ does. Nothing before 2023 moved, so
the crude step was not re-fitted.

**Changed in the plan.** Task 36 is done and off the bench. Checkpoint 2 has four questions, from five.

**Not verified.** Europe and Central Asia's 80% is our reading of the IEA's "over 90%" for the European Union, lowered for the
countries outside it. The integration tests were not run.

### Tenth session, 2026-12-23: the order of what is left

**Set out to do.** Nathan asked whether the walk should go level by level across every domain,
and then for an order that a session can be pointed at and left to follow, kept to a workable,
defensible walk.

**Thought.** Round 1 was built that way: every step crude, then a scoreboard. Round 2 drifted into taking one
domain to the bottom at a time, so electricity, steel and road have mechanisms while buildings, aviation and most of
industry share one borrowed rate. Two things found in task 11 are the kind a level-by-level pass catches: refineries that ignore
the road step, and a sector check that counted ships on one side only.

**Changed in the plan.** A table of seven sessions at the top. [Levels](#levels-one-pass-across-every-domain), with a level
to finish at for each domain and a table of what each part hands to the others. Buildings (12) simplified; aviation and
shipping (17) and industry (18) brought off the bench at the same level, 18 taken with 19; 13, 26 and 28 to the
bench; 36 added there. Finished cards, Scoreboard 1 and the sixth to ninth sessions' entries moved to the
history file as written, so this file can be read in one go again.

**Kept.** The scoreboard, the decisions, the designer's choices and every default. No level is a target in
itself: steps 3, 10, 12 and 13 finish where they are.

### Tenth session, continued 2026-12-23: task 11, road transport

**Set out to do.** Make road fuel a step of its own: the record to 2023, then driving, fuel per
kilometre and electric vehicles, each a part that can be replaced.

**Built.** Road CO₂ is split out of every industry and out of households by the table's own account of road
fuel (`split_road_co2`). The rule is in `jobs/road_transport.py`, with fleet turnover in
`engine/fleet.py`. The country fit written for electricity is now shared (`jobs/country_need.py`);
electricity's table came out of it unchanged. The electricity that vehicles draw is the first part
another step hands to the need. The crude step leaves road fuel alone and was re-fitted.

**Found.**

1. **2050 rises and 2100 falls:** 35.4 and 41.3 Gt, from 34.8 and 44.8 (run `walk`, stamp
   `71a983c61310`). The crude step's −1.4% a year had been kinder to road than driving in South Asia and
   Africa is. After 2050 electric cars overtake it.
2. **The placeholder's share of the fall is 36% in 2050 and 35% in 2100,** from 46 and 49%.
3. **The sector check was comparing unlike things.** With road out, *buildings and other transport* is 46%
   over the record. The walk's air and sea transport includes international flights and ships, and the
   record it is set against leaves them out. Counted, the group is 7% over. The old combined group hid it.
4. **The reason for the electric-car pace has moved.** 0.06 a year was chosen on 2026-11-16 because it sat near
   the IEA's Current Policies (35 to 40% of sales in 2035). The 2026 outlook has about 50%, and over 90%
   in China and the European Union. The pace is left as chosen and put to the designer.
5. **The low case is not low before about 2080:** a quick climb to 40% beats a slow one to 95% until then.
6. **A loose connection:** refineries still make the fuel nobody burns.

**Changed in the plan.** Nothing in the order. The IEA's electric-vehicle data file (Q24) is not needed: the
report's text gave the sales shares.

**Not verified.** Sales shares outside China, Europe and the United States are estimates from a few
countries each. One split between cars and trucks, 60 to 40, stands for every region. The
integration tests were not run.

### Tenth session, continued 2026-12-23: tasks 32 and 10, electricity

**Set out to do.** Read the IEA's 2026 outlook (task 32, R8), then build electricity from need and
supply, in parts that can be replaced one at a time.

**Built.** The need in `engine/need.py` and `jobs/electricity_demand.py`: a curve against income
fitted on countries (`jobs/fit_electricity_demand.py`), plus data centres, plus a place for parts
from later steps. The supply in `jobs/electricity_forward.py` and `engine/plant_stock.py`: solar and
wind to a share, nuclear where the need grows, hydro by head, fusion from 2060, and fossil plants
for the rest, by age. The use step now reads the need as it reads the record, so the trend
rule is gone.

| CO₂, Gt, before → after | 2030 | 2050 | 2100 |
|---|---|---|---|
| Mainland East Asia | | 10.4 → 7.6 | 11.0 → 5.2 |
| World | 38.3 → 37.8 | 38.0 → 34.8 | 53.5 → 44.8 |

**Found.**

- *Each of the card's tests is met.* Ten TWh more need is ten TWh more fossil generation (a test).
  Plants retire at a stated age. East Asia's use per head stops at 30 kWh a day, from 101. The
  data-centre and fusion rows are read.
- *World generation in 2035 is 39,500 TWh*, close to the IEA's demand of 39,000, and solar and wind
  make 36% against its 35%. Neither was fitted to it, though the pace of solar and wind was
  chosen near the IEA's 2025 edition.
- *Fossil power falls faster than published after 2035*: 16% in 2050 against 30%. One ceiling for
  every region does that. Task 35 on the bench.
- *The curve beats "no change"* on years held back (31% error against 60%) and ties with "grows with
  income" when large countries count for more (13% each).
- *Extra need after 2050 is dirty by design.* It decides what a tape or a data-centre case is
  charged, so it belongs in the sensitivity report.

**Changed in the plan.** Task 35 on the bench. Scoreboard 1b recorded, and Q10 put to the designer.

**Not verified.** Plant lives (45 and 35 years) have no source we have read. The fossil decline
was not set against the fastest on record (Vinichenko et al. 2021, R35, unread). Global
Energy Monitor's unit data was not needed: Ember's capacity by year gives the age. The three
integration tests that need the 1.9 GB table were not run.

### Tenth session, continued 2026-12-23: task 9, steel and cement

**Set out to do.** Steel and cement by tonnes, with income as the axis and a build-speed dial, in
parts that can be replaced one at a time (both decided by the designer the same day).

**Built.** The rule is in `engine/materials.py` and `jobs/materials.py`, the record in
`jobs/prepare_materials.py`, the fit in `jobs/fit_materials.py`. Steel, and the fuel cement burns,
left the industry rate of the crude step for measured rates per tonne. The crude step was
re-fitted and the walk re-run (stamp `d2011ed64de7`).

| CO₂, Gt, before → after | 2025 | 2030 | 2050 | 2100 |
|---|---|---|---|---|
| Mainland East Asia | 12.92 → 12.19 | | 12.65 → 10.37 | 12.64 → 10.97 |
| World | 37.98 → 37.30 | 39.8 → 38.28 | 40.32 → 37.99 | 56.90 → 53.48 |

Industry in the sector check, world, 2011–2023: from −1% to −3%, against +2% on record.

**Found.**

- *The placeholder shrank.* The crude step carried 29 Gt of the fall in 2050 and now carries 23.
- *The hindcast did not improve.* 2023 went from 0.1% under the record to 0.5% under, and Mainland
  East Asia from 0.9 to 1.1 Gt under. The step swaps a fitted number for a mechanism; it was not
  expected to fit better.
- *The rule loses to "no change" over 2001–2019* (cement 35% against 32%, steel 62% against 38%).
  It is right about the shape over a century and poor over a decade.
- *What is left of East Asia's industry falls 8.3% a year.* It was 5.9% with steel and cement
  inside. Whatever cut that CO₂ was not steel or cement. A lead for tasks 19 and 18.
- *South Asia's own build speed falls between the two patterns*, where the designer wanted it.
- *The walk makes less than Medium*: 1,717 Mt of steel against 2,478 in 2050, 3,973 Mt of cement
  against 4,586. Reported, not adjusted.

**Changed in the plan.** Task 34 on the bench (steel by where it is used). Task 18 raised. A rule in
*How a session runs*: build each step in replaceable parts.

**Not verified.** The lifetime of steel in use (40 years) is from research notes, not a source read.
The 2011 steel table was checked against the PDF's text and its printed total, not by eye against
the page. Steel before 2011 is an estimate from CO₂. The full walk was run once.

### Tenth session, 2026-12-22: the plan re-read, then session 2A

**Set out to do.** Read the plan fresh after five weeks away, fix what that turned up, then
start session 2A.

**Changed in the plan before 2A** (agreed by the designer the same day). Rounds and order
stand. Four additions:

- *Named assumptions nobody reads.* Data centres, fusion, capture and removal have ledger
  rows, but no card connected them to the walk, and task 15 needs them. Data centres and
  fusion go into task 10; capture and removal are task 31.
- *Task 10's finish line* now names the fault it is meant to fix (East Asia's electricity
  use) and leaves a place for the demand of tasks 11 and 12.
- *Scoreboard 1b after 2B.* Otherwise the next full measurement, and the question of when
  the game can use the 2050 world, wait behind three more tasks.
- *Task 32,* the IEA's 2026 outlook, which was due on 19 November and had no task.

Scoreboard 0, the growth-only curve and the round 1 interim numbers moved to the history
file.

**Task 27 built.** `split_blocks` in `engine/regions.py` divides the rest-of-Asia block by
its members' 2011 GDP (R32's shares were for 2025): South Asia 18.8%, Europe and Central Asia
12.2%, Mainland East Asia 12.2%, South East Asia and Pacific 56.7%. A `game_region_id` column
in `country_to_exiobase.csv` sets both the split and where each country's record is counted.
The input tables were rebuilt, the crude step re-fitted, and the walk re-run (stamp
`8490eaac155a`). The assumptions are in [`assumptions.md`](../design/assumptions.md).

| CO₂, Gt, before → after | 2011 | 2025 | 2050 | 2100 |
|---|---|---|---|---|
| South Asia | 1.74 → 2.04 | 3.21 → 3.74 | 5.18 → 5.98 | 8.40 → 10.25 |
| South East Asia and Pacific | 3.69 → 2.99 | 4.35 → 3.52 | 4.48 → 3.48 | 6.63 → 5.01 |
| Mainland East Asia | 10.17 → 10.37 | 12.65 → 12.92 | 12.20 → 12.65 | 11.81 → 12.64 |
| Europe and Central Asia | 6.46 → 6.66 | 6.54 → 6.65 | 6.55 → 6.64 | 8.84 → 9.00 |
| World | 32.51 → 32.51 | 37.89 → 37.98 | 39.97 → 40.32 | 55.68 → 56.90 |

**Found.**

- *South Asia and South East Asia now sit close to Medium* in 2025 (3.7 against 3.7, 3.5
  against 3.5) and 2050 (6.0 against 5.4, 3.5 against 3.5).
- *Europe and Central Asia's pass got easier for the wrong reason.* It went from 18% over the
  2023 record to 9%. The added countries emit about 0.4 Gt more than their GDP share gives
  them, and that hides half of Europe's own excess. Task 33, on the bench, would fix it.
- *The tapes felt it.* They solve on the same cached 2011 world, and a cover sized to one
  brick measured 1.09. The walk now has its own base (`walk_base_2011_agg7`) and the tapes
  keep theirs until task 14.
- *The walk's eight runs are now built three at a time* (`PARALLEL_RUNS`). The run took 11
  minutes; the earlier one-at-a-time version was not timed.

- *An older test failure, not fixed.* `test_product_lifetime_cover_is_solved_independently_on_the_cached_world`
  (integration only) fails, and fails with the same numbers on the commit before this work: the
  product-lifetimes cover is 1.2 Gt against the more than 2.8 the test expects. Look at it in
  task 14, with the covers.

**Not verified.** The block's membership against EXIOBASE's own documentation (R20 checked it
against `country_converter`). The household elasticities the two SWAP tapes and BUILD re-spend by were
rebuilt with the split, which moves region 3's by at most 0.04; the tape table was not
re-exported.

### Earlier sessions

| Session | Date | What it did | Record |
|---|---|---|---|
| Fifth | 2026-11-14 and 15 | The research chunks, R1 to R30; the designer's framing decisions | [Fifth-session handoff](03-history.md#handoff-2026-11-14-fifth-session-the-research-chunks) |
| Fourth | 2026-11-14 | The wide survey, the variable inventory, one task list | [Fourth-session handoff](03-history.md#handoff-2026-11-14-fourth-session-the-wide-survey) |
| Third | 2026-11-13 | Wind and solar recipes, the change-ratio mix, the walk's skeleton, the sector check | [Third-session handoff](03-history.md#handoff-2026-11-13-third-session) |
| Second | 2026-11-12 | Economy size and spending mix against the record | [Results with three steps](03-history.md#results-with-three-steps-economy-size-spending-mix-electricity-second-session) |
| First | 2026-11-11 | The electricity step and its first hindcast | [Milestone A results](03-history.md#milestone-a-results) |
