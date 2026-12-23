# 03 — The baseline walk: 2011 → 2025 → 2050 → 2100

**Status: OPEN** (opened 2026-11-11).

The design this plan builds is in [`../design/baseline_walk.md`](../design/baseline_walk.md):
the method, the steps, the inputs and their sources. This file is what a session reads
first: the intent, where to resume, the task list and the log of sessions. Decisions,
research and the record of earlier sessions are in three companion files, listed under
[The files of this plan](#the-files-of-this-plan).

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
| This file | Intent, where to resume, how a session runs, the scoreboard, the task list with a card per task, the session log | Every session, in full, first |
| [`03-decisions.md`](03-decisions.md) | What is waiting for the designer and by when, the open questions with their defaults, the open research rated, and everything decided | The designer, when he has time for a call. A session reads the entries its task card names |
| [`03-research.md`](03-research.md) | The research chunks and each result (R1 to R31), the variable inventory, what is blocked, what Medium changes in the inputs, how data is held | A lookup. A session reads the results its task card names, and no more |
| [`03-history.md`](03-history.md) | Every earlier handoff and session entry, the sprint plan, the task list as first written, the hindcast results of the first three sessions | Nobody by default. Read it to see how the thinking got here, or why the order changed |

The move was made on 2026-11-15. Sections were moved as written; nothing was condensed.
The convention is in [`README.md`](README.md#a-plan-is-workings).

## Resume here

*Written 2026-12-23, tenth session, after task 10 and scoreboard 1b.*

**Where the walk is.** 34.8 Gt in 2050 and 44.8 Gt in 2100, against Medium's 34 and 33. 2050 is
inside the range of the seven Medium runs for the first time. Regions are split (27), steel and
cement follow tonnes (9), and electricity is worked out from need and supply (10). A little under
half of the fall from growth alone still rests on the crude step. Every step and
named assumption has a row (`data/baseline/ledger.csv`, `just ledger`).

**Where the plan is.** Sessions 2A and 2B are done. Round 2 goes on with 11 and 12 (2C), 19 and
13 (2D), then scoreboard 2 and checkpoint 2 (2E). [Scoreboard 1b](#scoreboard-1b-2026-12-23) puts
Q10 to the designer: the 2050 world could go to the game now. The default is to carry on.

**Next.** Session 2C: task 11, road transport. The gap to Medium in 2100 is now mostly fuel burnt
in Europe and North America, which is what 11 and 12 replace. Each hands its electricity to
`electricity_demand.demand_parts` as an extra part. Beside it, tidy the comments in
`data/baseline/electricity_forward.csv` that still call its rules crude (left alone because the
file is in the walk's stamp).

**The prompt.** For 2C, "Plan 03, session 2C". The session follows
[How a session runs](#how-a-session-runs).

## How a session runs

1. **Read** `AGENTS.md`, then this file in full. Then the cards for the session's tasks,
   and only what those cards name: results in [`03-research.md`](03-research.md) (search
   for `**R4 ·` to find result R4), entries in [`03-decisions.md`](03-decisions.md),
   sections of the design doc, modules. The history file is not required reading.
2. **Take the first unticked task** in the list and work to its finish line ("done
   when"). Then the next. The sessions marked in the list are sensible places to stop,
   because their tasks share data and code. They are not a schedule: a session that gets
   further carries on.
3. **Work on the defaults.** An open question has a default in
   [`03-decisions.md`](03-decisions.md); use it. Stop for the designer only where a card
   says so.
4. **A surprise becomes a task.** Write it into the list where its size earns a place (or
   onto [the bench](#the-bench)), say why in the session entry, and carry on with the task
   in hand.
5. **In round 1, a task that will not finish is cut down, not carried.** Leave the
   crudest form that runs, mark its rows `placeholder`, and write what is missing as a
   task for round 2. Round 1 exists to get a whole walk that can be measured; the
   scoreboard then says which crude parts deserve the depth.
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

**Build each step in replaceable parts** (Nathan, 2026-12-23). A part that predicts something
starts as the simplest honest version, a flat number or a trend, behind a function that can be
swapped for a fuller one later. The pattern and a worked example are in
[Start simple, leave a socket](../design/baseline_walk.md#start-simple-leave-a-socket).

Two rules from `AGENTS.md` bite hardest in this plan. **Nothing is tuned** to Medium, to
the IEA's scenario or to the game: a walk that lands away from a published path is a
finding to report. **Only openly licensed data is committed**; the tiers are under
[How data is held](03-research.md#how-data-is-held-four-tiers-proposed).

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

*Moved 2026-12-22:* Scoreboard 0, the growth-only curve and the first numbers of round 1
are in [the history file](03-history.md#earlier-scoreboards-moved-2026-12-22), as written. The
latest scoreboard is below.

### Scoreboard 1, 2026-11-16

End of round 1, by `just walk-baseline` (run `walk`, stamp `d6f102c41738`, OECD GDP) and
`just scoreboard`. The walk itself is the one in [Round 1 so far](03-history.md#round-1-so-far-2026-11-16);
session 1C added the ledger (no step reads it) and the report's missing sections.

**1. The past, 2023** (pass marks proposed in R18, not decided, Q2). The crude step is
fitted on 2011–2019, so 2023 is a test year.

| | Walk, Gt | Record, Gt | Walk over record | Mark |
|---|---|---|---|---|
| World (record without international aviation and shipping) | 37.3 | 37.3 | −0.1% | 10%: pass |
| Power and heat | 14.1 | 14.7 | −4.5% | 15%: pass |
| Industry | 8.8 | 8.9 | −0.1% | 20%: pass |
| Transport, buildings and households | 10.0 | 10.1 | −0.5% | 15%: pass |
| Fuel supply | 3.4 | 3.1 | +9.4% | 30%: pass |
| Agriculture | 0.69 | 0.44 | +55% | 15%: fail |
| Waste | 0.20 | 0.05 | +273% | 15%: fail |
| Europe and Central Asia, the worst region | 6.5 | 5.5 | +18% | 25%: pass |

Every other region is within 8%. The two failures are 0.4 Gt together.

**2. The path.** Unchanged from round 1 so far: 40.0 Gt in 2050 (Medium 33.9; its seven
models 29.3 to 38.4), 55.7 in 2100 (32.9; 25.7 to 43.6), 3,420 Gt over 2024–2100 (2,646).
CO₂ per unit of GDP falls 0.58% a year after 2050, against the band of 1.4 to 1.85%. On a
CO₂-only basis, 2.8 °C in 2100 against Medium's 2.5. The rough sum of 28 to 30 Gt for 2050
assumed the steel and cement rule was in; it is not yet.

**3. The regions,** Gt, the walk beside Medium's marker (native, summed to game regions;
not committed, Q21):

| Region | 2025 | 2050 | 2100 | Lines up |
|---|---|---|---|---|
| Mainland East Asia | 12.7 / 12.5 | 12.2 / 7.6 | 11.8 / 3.0 | yes |
| Europe and Central Asia | 6.5 / 6.1 | 6.6 / 3.8 | 8.8 / 2.5 | yes |
| USA and Canada | 5.7 / 5.3 | 4.6 / 2.6 | 6.0 / 1.8 | yes |
| Africa and Middle East | 3.8 / 4.5 | 5.3 / 6.4 | 11.5 / 8.4 | yes |
| Latin America and the Caribbean | 1.7 / 1.8 | 1.7 / 2.5 | 2.5 / 1.8 | yes |
| South Asia | 3.2 / 3.7 | 5.2 / 5.4 | 8.4 / 9.6 | no: ours is India alone |
| South East Asia and Pacific Ocean | 4.4 / 3.5 | 4.5 / 3.5 | 6.6 / 3.1 | no |

The walk is close to Medium in 2025 and in the poorer regions throughout. The distance in
2100 (23 Gt) is almost all in East Asia (8.8), Europe (6.3) and North America (4.2): the
places where Medium's emissions fall while ours stay level or rise.

**4. Each step's weight,** world Gt: the walk with the step left out, minus the walk
(positive: the step lowers CO₂).

| Step | 2050 | 2100 |
|---|---|---|
| Crude intensity (placeholder) | +28.9 | +66.6 |
| Electricity mix | +21.4 | +42.8 |
| Spending mix | −0.1 | −0.3 |
| Electricity use (placeholder) | −0.8 | −1.3 |
| Economy size | −8.6 | +20.3: not meaningful, see below |
| Total fall from growth alone | 44.0 | 99.2 |

**5. How much is still crude.** The two steps whose forward rows are all placeholders carry
28 Gt of the 44 Gt fall in 2050 (64%) and 65 of 99 Gt in 2100 (66%). Electricity mix
carries most of the rest; its ceiling is a named assumption and its hydro and fossil-split
rules are placeholders.

**6. What changed since round 1 so far.** Nothing in the walk. The report now has all its
sections, the ledger states every step, and the leave-one-out shows what the curve rests on.

**7. The physical check,** electricity generated per person per day, kWh (after 2025 the
forward rule's estimate), beside MacKay's 18 for Britain and 48 for his electrified Britain:

| Region | 2025 | 2050 | 2100 |
|---|---|---|---|
| USA and Canada | 37 | 33 | 37 |
| Europe and Central Asia | 17 | 15 | 17 |
| Mainland East Asia | 22 | 45 | 82 |
| Latin America and the Caribbean | 8 | 13 | 28 |
| South Asia | 4 | 10 | 25 |
| South East Asia and Pacific Ocean | 7 | 9 | 19 |
| Africa and Middle East | 4 | 6 | 19 |
| World | 10.6 | 15.1 | 26.2 |

**What it says.**

1. **The past now passes at world and group level, by construction.** The crude step was
   fitted to make 2011–2019 fit, and 2023 holds. That shows the step is stable for four
   years. It does not show that anything is explained.
2. **Two thirds of the fall from growth alone rests on the crude step.** It is the
   largest weight in the walk, 29 Gt in 2050 and 67 in 2100, and its rate after 2050 is
   the halving fallback. Replacing it with mechanisms is round 2's job, as planned.
3. **The 2100 gap to Medium is in East Asia, Europe and North America.** In East Asia
   that is steel and cement still being made at China's rate (task 9). In the two rich
   regions it is fuel burnt in cars, buildings and industry: their power is already
   fossil-free by 2050 in the walk, so tasks 11 and 12 are where their gap sits.
4. **Rich regions' electricity stays flat, as expected.** USA and Canada stay near 37 kWh
   and Europe near 17, against MacKay's 48 for an electrified country. Tasks 11 and 12
   must add electricity as they take fuel out.
5. **East Asia's electricity runs away: 82 kWh a head in 2100, more than twice
   North America's today.** The use step carries forward fifteen years in which China
   electrified faster than it grew, and the rule keeps going. A new finding; task 10
   replaces the rule.
6. **The electricity rule grows with GDP on its own.** Leaving economy size out of the
   walk raises 2100's CO₂, because the forward rule still makes 2100's electricity, now
   for an economy of 2011's size. So the economy-size weight is not meaningful after 2025.
   The same fault means electricity is not yet a result of demand. Task 10 again.

### Scoreboard 1b, 2026-12-23

Half way through round 2, after tasks 27, 9, 32 and 10 (run `walk`, stamp `bf3c0268f1cb`).

| World, Gt | Scoreboard 1 | After steel and cement | **Now** | Medium | Seven models |
|---|---|---|---|---|---|
| 2023, against the record | −0.1% | −0.5% | **−0.5%** | | |
| 2050 | 40.0 | 38.0 | **34.8** | 33.9 | 29.3 to 38.4 |
| 2100 | 55.7 | 53.5 | **44.8** | 32.9 | 25.7 to 43.6 |
| Total 2024–2100 | 3,420 | 3,270 | **2,960** | 2,646 | |
| CO₂ per unit of GDP after 2050, a year | −0.58% | −0.56% | **−0.74%** | | band −1.4 to −1.85% |
| Warming in 2100, CO₂ only | 2.8 °C | 2.7 °C | **2.6 °C** | 2.5 °C | |

2023 by group is as before: every mark passes but agriculture (+55%) and waste (+273%), 0.4 Gt
together. Europe and Central Asia is 9% over.

| Region, walk / Medium, Gt | 2025 | 2050 | 2100 |
|---|---|---|---|
| Mainland East Asia | 12.2 / 12.5 | 7.6 / 7.6 | 5.2 / 3.0 |
| Europe and Central Asia | 6.7 / 6.1 | 6.5 / 3.8 | 8.6 / 2.5 |
| USA and Canada | 5.7 / 5.3 | 4.8 / 2.6 | 5.9 / 1.8 |
| Africa and Middle East | 3.8 / 4.5 | 5.1 / 6.4 | 10.9 / 8.4 |
| South Asia | 3.8 / 3.7 | 6.0 / 5.4 | 8.0 / 9.6 |
| South East Asia and Pacific Ocean | 3.5 / 3.5 | 3.3 / 3.5 | 4.0 / 3.1 |
| Latin America and the Caribbean | 1.7 / 1.8 | 1.6 / 2.5 | 2.1 / 1.8 |

| Weight of each step, Gt | 2050 | 2100 |
|---|---|---|
| Crude intensity (placeholder) | +22.5 | +54.0 |
| Electricity mix | +19.9 | +31.3 |
| Steel and cement | +3.6 | +5.0 |
| Electricity use | −0.2 | +0.1 |
| Spending mix | 0.0 | 0.0 |
| Economy size (growth, so it adds) | −15.1 | −29.1 |
| Total fall from growth alone | 49.0 | 110.4 |

**What it says.**

1. **2050 is inside the published range.** That is one of the two tests in Q10. The other, the
   pass mark in Europe and Central Asia's sectors, is not met. The region is 9% over in total, but
   its sectors in 2023 are: power and heat 1.65 Gt against 2.07 (−20%), fuel supply 0.76 against 0.43
   (+79%), transport and buildings 2.66 against 2.31 (+15%), industry 1.34 against 1.15 (+16%). Power
   and fuel supply were already −39% and +74% in 2011, which is the table's own booking.
2. **Some of the agreement is luck.** Power is cleaner than Medium's (16% fossil in 2050 against
   30%) while cars, heating and industry in rich regions burn more. The two errors offset in
   the world total. Tasks 11 and 12 will pull the second down, and the walk may then sit below
   Medium in 2050.
3. **What separates 2100 from Medium is now fuel burnt in Europe and North America** (10 of the
   12 Gt), not East Asia.
4. **The placeholder's share fell from 64 to 46%** in 2050, partly because electricity use no
   longer counts as one.
5. **Electricity per head now behaves**: 15 to 42 kWh a day everywhere in 2100, against 101 for
   East Asia before.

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

| Round | Session | Tasks | Ends with |
|---|---|---|---|
| **1 · A rough walk, 2011 to 2100** | 1A · Inputs and the frame | 1, 2, 3 | The growth-only curve to 2100 beside Medium |
| | 1B · The two large brakes, crude | 5, 6 | A hindcast with the crude step; a first 2050 that can be believed roughly |
| | 1C · The ledger and the first scoreboard | 7, 8 | Scoreboard 1. **Checkpoint 1:** the designer re-ranks round 2 |
| **2 · Depth where it matters** | 2A · Regions and heavy materials | 27, 9 | |
| | 2B · Electricity from demand and supply | 32, 10, 8 again | Scoreboard 1b. **Mid-round check:** is the 2050 world good enough for the game yet (Q10) |
| | 2C · Road transport and buildings | 11, 12 | |
| | 2D · What is left of the crude step | 19, 13 | |
| | 2E · The 2050 world goes to the game | 8 again, 14 | Scoreboard 2. **Checkpoint 2:** the pass mark (Q2) and when the game uses the 2050 world (Q10) |
| **3 · The named assumptions, and closing** | 3A · Sensitivity | 31, 15, 26, 28 | Scoreboard 3 |
| | 3B · Close | The closing steps in `AGENTS.md` | **Checkpoint 3:** is the intent met |

Round 2's order was set at checkpoint 1 (Nathan, 2026-11-16) from Scoreboard 1: task 4 to the bench, general productivity (19) from the bench into 2D. The reasons are in the ninth session's entry. Tasks 31 and 32 and the scoreboard after 2B were added on 2026-12-22; the reasons are in the tenth session's entry.

### Round 1: a rough walk from 2011 to 2100

Every step present, most in crude or held form. Nothing here is tuned to Medium.

#### Session 1A: inputs and the frame

- [x] **Task 1 · Population and GDP, by country, to 2100.** Step 1; medium. *Done
  2026-11-15, seventh session.*
  - *Does.* `prepare-economy` gains the years after 2025 and keeps countries, which are
    aggregated to regions on load.
  - *Done when* the economy table runs to 2100 with a status on every row, and world GDP
    and population at 2050 and 2100 are printed beside Medium's and the IEA's.
  - *Decided.* Medium supplies the people and the economy. Population is KC's SSP2 file,
    joined to the World Bank's 2025 level by its growth ratios, so there is no jump. GDP
    is the OECD's long-term path, case `BAU1`, used as it comes with its median climate
    damage (2026-11-15, Q19). The OECD file is fetched, not committed (Q3), so the
    committed fallback is the IEA's printed regional growth rates and a fresh clone
    still walks.
  - *Read.* R2, R1, R24, R20. [What Medium changes in our inputs](03-research.md#what-medium-changes-in-our-inputs).
    [How data is held](03-research.md#how-data-is-held-four-tiers-proposed), for "fetched" and "a fresh clone still
    walks". `jobs/prepare_economy.py`, `engine/economy.py`.
  - *First step.* Population: sum KC's file to country and year, with the name map R2
    describes.
  - *Also here.* Measure the rest-of-Asia block (Q20): the population and GDP of each
    member country and the game region it belongs in. Report the figures. The split is
    task 27.
  - *Leave crude.* The four countries the OECD file lacks take the growth of the OECD
    region around them. The fallback after 2050 is income per head at one stated rate.
  - *Report to the designer.* The OECD's world GDP against Medium's at 2050 and 2100
    (expected about 6% and 18% under).

- [x] **Task 2 · The walk past 2025, everything else held.** *Done 2026-11-15, seventh
  session. The curve came out at 84 Gt in 2050, not 75: see
  [The growth-only curve](03-history.md#the-growth-only-curve-2026-11-15).*
  - *Does.* `walk_baseline` takes snapshot years to 2100. Each step with no forward rule
    is held at its 2025 value by an explicit row, the temporary electricity-use step
    included.
  - *Done when* `just walk-baseline` writes 2030 to 2100 and the growth-only curve is
    recorded under [The scoreboard](#the-scoreboard). Expect about 75 Gt in 2050.
  - *Read.* `jobs/walk_baseline.py` (`walk_to`, `STEPS`, `walk_stamp`).
    [Design § How the walk is built to be re-run](../design/baseline_walk.md#how-the-walk-is-built-to-be-re-run).
    The paragraph "What follows for how the walk is built" under
    [How data is held](03-research.md#how-data-is-held-four-tiers-proposed).
  - *Note.* This is the first task to write a "held" row, so it fixes the columns such a
    row has: step, region or country, year, variable, value, unit, `status`, `kind`
    (background or named assumption), `tier`, source, licence. Task 7 writes the one
    loader and fills in the rest.
  - *Leave crude.* Five-year snapshots. The electricity mix stays at 2025 until task 6.

- [x] **Task 3 · The comparison table.** Medium. *Done 2026-11-15, seventh session, on
  the 2025 edition of the IEA's outlook; its rows are marked to re-read (R8).*
  - *Does.* A small hand-entered table of Medium's and the IEA's headline figures, each
    with its source, and a report that prints the walk beside them, with warming on a
    CO₂-only basis. The report is the start of the scoreboard job.
  - *Done when* the curve from task 2 is shown against Medium at 2030, 2050 and 2100 and
    against the IEA's scenario at 2035 and 2050.
  - *Decided.* Medium's figures are a comparison and never an input. The baseline is held
    to the story's bounds, not to Medium's marker (2026-11-15). Default for Q21: the 28
    world figures, each marked harmonised or native; regional figures appear in reports
    and are not committed.
  - *Read.* R3, R17.
    [Design § Tracking against CMIP7 Medium](../design/baseline_walk.md#tracking-against-cmip7-medium).
    The two "Check" rows for Medium and for temperature in the [variable inventory](03-research.md#variable-inventory).
  - *Note.* The IEA publishes its 2026 outlook on 19 November 2026 (R8). A session before
    that date enters the 2025 edition's figures and marks those rows to re-read; a
    session after it does R8 first.

#### Session 1B: the two large brakes, crude

- [x] **Task 5 · A crude intensity step,** standing in for steps 4, 6, 7, 8 and 9. *Done
  2026-11-16, seventh session.*
  Status `placeholder`.
  - *Does.* One rate of fall in CO₂ per unit of output for each sector group and region,
    measured on 2011–2019 from an open sector record, tested on the years after,
    continued at the IEA scenario's rates to 2050 and at half that after.
  - *Done when* the hindcast with it on is reported for the test years, and 2050 and
    2100 exist with it.
  - *Decided.* It lands in emission rates only, so a later step replaces its share and
    nothing is counted twice. Accepted as a placeholder for round 1 (Q5); no tape reads
    a world that depends on it. Power and heat belongs to the electricity steps and is
    not fitted here.
  - *Read.* R4, R17. `jobs/hindcast_sectors.py`,
    `data/concordances/exiobase_to_emission_sector.csv`.
  - *First step.* A `prepare-sector-co2` job: the CEDS file to a committed table by
    region, sector group and year (about 550 rows), with process CO₂ as its own group.
    Move the sector check from EDGAR to it; the check's last year becomes 2023.
  - *Settle in the session and note.* Where CEDS's "other transformation" sits (1.7 to
    2.3 Gt); China's jump in it between 2019 and 2023, before fitting on it.
  - *The check after 2050.* The world's CO₂ per unit of GDP falling 1.4 to 1.85% a year
    (R17). Halving the rate is the fallback this step uses because it has no mechanism.
  - *Leave crude.* It absorbs East Asia's 3.5 Gt of excess industry for now; task 9
    takes that over. Do not split industry further here. Growth stays one GDP factor per
    region, since task 4 has moved to round 2.

- [x] **Task 6 · Electricity forward, crude.** Step 5; medium for now. *Done 2026-11-16,
  seventh session. The pace of solar and wind is chosen, not fitted; see the session log.*
  - *Does.* Each region's share of generation from solar and wind follows an S-curve
    from its observed 2025 share toward a ceiling; nuclear follows the technology cards
    and hydro is held per head; fossil generation is what remains. Electricity use
    follows its measured trend per unit of output.
  - *Done when* power-sector CO₂ in 2050 is printed beside the IEA scenario's (under
    14 Gt) and Medium's (11 Gt). R27 expects about 7.7 Gt at a 75% ceiling.
  - *Decided.* Solar and wind keep growing; they are not held at a level number of
    panels a year (2026-11-15, Q29). The ceiling is 75%, with 60 and 90% as the range
    (R29); the central value is the designer's to confirm. Capture and fusion are zero
    until 2050. This replaces the task as first written, which moved the mix toward the
    IEA scenario's fossil share.
  - *Read.* R27, R29, R7; R8 once it exists. `engine/electricity.py`
    (`mix_from_change_ratios`, `shift_all_regions`), `jobs/technology_recipes.py`,
    `data/baseline/technology_cards.csv`.
  - *First step.* Costs after 2024. Checked on 2026-11-15:
    `installed_cost_by_build_year` in `jobs/technology_recipes.py` fits one experience
    curve through IRENA's 2010 and 2024 costs and applies it to every later year, so
    forward costs would fall 31% a doubling for solar and 26% for wind. The decision
    recorded in `assumptions.md` is Way et al. 2022's rates after 2024 (20% and 13%),
    with the 2024 cost as the anchor. The world capacity path it needs comes from the
    S-curve.
  - *Leave crude.* A share path, not demand and supply (task 10, Q11). One ceiling for
    all regions. The EIA's regional tables give how regions differ; they are not a
    level.
  - *Report to the designer.* Power's CO₂ in 2050 and 2100 at the three ceilings.

#### Before 1C: the technology framework

- [x] **Task 29 · A design doc: how the walk models technology change.** *New 2026-11-16,
  from the designer's note after session 1B.* A working session with the designer, not a
  build session.
  *Done 2026-11-16, eighth session:* [`technology_change.md`](../design/technology_change.md), read and agreed
  by the designer the same day. The four families of the card became one maturity curve
  with three dials (start, speed, ceiling), used for need per person against income and
  for supply against time.
  - *Does.* One page in `docs/design/` that sorts the technologies the walk names into
    families by how their future is written down (mature on a learning curve; bought by
    households and turned over as stock; heavy materials; unproven), states for each
    family the form of its rule, what is the project's own view and what follows a
    published path, and sets beside each the published views that bracket it: policy
    outlooks, empirical cost forecasting, integrated models, diffusion and feasibility
    limits, physical arithmetic, and lower-growth or sufficiency views.
  - *Done when* the designer has read it and every named assumption in
    [One trajectory to 2100](#one-trajectory-to-2100-and-the-assumptions-we-name), and
    steel and cement, has a family, a form and a central value with its range and the
    sources either side.
  - *Why now.* Session 1B showed the pace of clean technology is the question the walk
    has to be credible on, and that most of the distance to Medium in 2050 sits outside
    power, where one borrowed rate stands in for every technology. Task 7 writes the
    named assumptions as ledger rows; it should write them from this page.
  - *Read.* The design doc's "Technology maturity" and "Reference scenarios";
    `data/baseline/technology_cards.csv`; R10, R12, R13, R14, R15, R25, R27, R28, R29,
    R30, R31.

#### Session 1C: the ledger and the first scoreboard

- [x] **Task 7 · Every remaining step as one stated row, and the ledger loader.** *Done
  2026-11-16, ninth session:* `data/baseline/ledger.csv` (86 rows), `jobs/ledger.py` and
  `just ledger`; every input table carries `status`, `kind` and `tier`.
  - *Does.* Steps 3, 9, 10, 11, 12 and 13 and the demographic inputs of step 2 each get
    a row, held or on a simple path. One loader reads every input table and checks its
    columns, with `status`, `kind` and `tier`.
  - *Done when* the ledger names all thirteen steps and the walk's stamp covers it. This
    meets success criterion 2 in rough form.
  - *Decided.* The named assumptions are the seven in the table under
    [One trajectory to 2100](#one-trajectory-to-2100-and-the-assumptions-we-name).
    Capture, removal and fusion are zero until 2050 and rise to the 2100 values proposed
    in R28. Food and trade are one stated row each (R21, R22). "Central" is the value
    the baseline uses; low and high are the bounds the sensitivity report will show.
  - *Read.* [`technology_change.md`](../design/technology_change.md) first: it gives each named assumption's form, central value,
    range and sources, and the defaults under *From task 29* in
    [`03-decisions.md`](03-decisions.md#waiting-for-you). Then, as needed, R14, R15, R28,
    R30, R25, R31, R13, R21, R22, R19.
    [How data is held](03-research.md#how-data-is-held-four-tiers-proposed), "What makes plugging in easy".
    *Waiting for you* in [`03-decisions.md`](03-decisions.md), for the central values
    still to confirm.
  - *State the dials.* A named assumption with a curve carries `start`, `speed` and
    `ceiling` as its variables, so the sensitivity report (task 15) and a tape can move one
    dial at a time.
  - *Leave crude.* A row may be stated and not yet acted on by any step; its status says
    so. The loader checks shape and gives a clear error; it is not a framework.

- [x] **Task 8 · The scoreboard.** *Done 2026-11-16, ninth session:*
  [Scoreboard 1](#scoreboard-1-2026-11-16). Re-ranking proposed in the session entry;
  checkpoint 1 is open.
  - *Does.* Completes the scoreboard job: the walk with one step left out at 2050 and
    2100, the share resting on placeholders, the regions. Brings
    `how_we_predict_the_future.md` up to date with the first curve to 2100.
  - *Done when* Scoreboard 1 is recorded in this file, and the tasks of round 2 are
    re-ranked from it with the reasons in the session entry.
  - *Read.* R3, R17, R18.
  - *Add the physical check* from [`technology_change.md`](../design/technology_change.md) (§ The physical check):
    electricity generated per person per day by region in 2025, 2050 and 2100, beside
    MacKay's 18 and 48 kWh. Rich regions held flat while transport and heat are still to
    electrify is the expected first finding; it says what tasks 11 and 12 must add.
  - *Report to the designer.* Where 2050 lands. A rough sum of the research puts it at
    28 to 30 Gt, against 29 to 38 across the models that ran Medium. Which crude parts
    carry the most weight. Then checkpoint 1.

### Round 2: depth where it matters

Order set at checkpoint 1, 2026-11-16. Each task replaces part of the crude step with a mechanism, fitted on
the record and run to 2100. The cards are shorter than round 1's and are filled in at
checkpoint 1.

#### Session 2A: regions and heavy materials

- [x] **Task 27 · Split the rest-of-world blocks across game regions by GDP.** *Done
  2026-12-22, tenth session.* *New 2026-11-15, from the decision on Q20.* The backlog item "Split EXIOBASE's
  rest-of-world blocks across game regions" is the specification. First in round 2
  because every fit by region after it depends on which countries a region holds.
  - *Done when* South Asia holds Pakistan, Bangladesh and their neighbours, Central Asia
    and the Caucasus sit in Europe and Central Asia, and the scoreboard is re-run.
    Tapes are re-based once, with task 14.
  - *Read.* R3 (regions), R20, task 1's measurement,
    [`../backlog.md`](../backlog.md).
- [x] **Task 9 · Steel and cement by tonnes.** Step 8; deep. *Done 2026-12-23, tenth session.*
  - *Does.* Observed tonnes for 2011–2023; from the last observed year, production per
    head moves toward a mature level for the region. Applied by scaling the steel and
    cement that construction and machinery buy. Cement's process CO₂ per tonne from
    Andrew's dataset.
  - *Done when* the sector check shows industry before and after, the speeds for India,
    South East Asia and Africa are fitted on the 2011–2023 tonnes and not guessed, and
    the rule is stated to 2100.
  - *Decided.* Use levels off when a country is built (Q27). The rule includes the
    1.5 Gt that R6 gave to the investment share and replaces it.
  - *Read.* R11, R10. Check by eye the 2011 steel values read from a PDF, and India's
    revised cement, before committing the table.
  - *From task 29 (2026-11-16).* Yearly cement per head is a hump, not an S: it rises,
    peaks and falls to a plateau of 110 to 400 kg a head (18 countries, 1950–2023, in
    [`technology_change.md`](../design/technology_change.md) § Testing it). So the rule is a stock that saturates and a
    flow that follows it. Default, to confirm with the designer when this is built: the
    axis is income per head, with a build-speed dial separating an East Asian pattern (a
    high early peak) from a Latin American one (a low plateau), and India's central path
    between them. Andrew's cement series runs from 1880 (CC BY 4.0), so speeds outside East
    Asia can be fitted on other countries' histories rather than guessed. Clean steel and
    cement routes are treated as unproven: the IEA's Stated Policies amount (under 2%) to
    2050, modest after.
- [ ] **Task 4 · Growth by kind of demand: investment, households, government.** *Moved to the bench at checkpoint 1, 2026-11-16: task 9 carries what it would do after 2025.* Step 1;
  medium. *Moved from round 1 on 2026-11-15:* R5 and R6 found it moves the hindcast by
  about 0.15 Gt, not the 3.5 Gt it was first ranked for, and its effect after 2025 is
  largely the steel and cement that task 9 now carries.
  - *Done when* `just hindcast-sectors` shows Mainland East Asia's industry before and
    after, and the forward rule is one ledger row per region.
  - *Read.* R5, R6. Default for Q23: growth only. Steel and cement do not follow the
    investment column once task 9 is in.

#### Session 2B: electricity from demand and supply

- [x] **Task 32 · Re-read the IEA's figures in the 2026 outlook (R8).** Light. *Done 2026-12-23.
  New 2026-12-22.* The outlook was due on 19 November 2026 and every IEA figure here is from the
  2025 edition. Before task 10, whose result is set beside them.
  - *Done when* every row of `comparison.csv` and `gdp_growth_outlook.csv` marked to re-read
    is confirmed or replaced, R8 is written up, and anything that moved a default is
    reported. If the edition drops the Current Policies Scenario, or is not out, the 2025
    rows stay and say so.
- [x] **Task 10 · Electricity from demand and supply.** Step 5; deep. *Done 2026-12-23, tenth
  session.* Clean generation
  is an input, demand a result, and fossil plant fills the gap within what has not
  retired.
  - *Done when* a change in demand moves fossil generation in the result, and retirement
    follows a stated plant life; the temporary electricity-use step is replaced (Q9), so
    no region's use per head runs away (East Asia reaches 82 kWh a day in 2100 today);
    and the data-centre and fusion rows of the ledger are read by the walk.
  - *Leave open.* Demand is a sum of named parts, with a place for the electricity that
    cars (task 11) and buildings (task 12) add, at zero until those tasks fill it.
  - *Read.* R27, R7, R9. The plant stock is Global Energy Monitor's open summary sheets
    unless the designer has read the licence on its download form. A source for plant
    life is still to read: Tong et al. 2019 (Nature) are reported to assume about 40
    years for power plants, which was seen in press coverage and not in the paper.
    The fossil remainder is checked against the fastest declines on record (Vinichenko
    et al. 2021; numbers not yet read, proposed R35).

- [x] **Task 8 again · Scoreboard 1b.** *Done 2026-12-23. New 2026-12-22.* The same report, half way
  through round 2, so the region split, steel and cement, and electricity are measured
  before three more tasks are added.
  - *Done when* it is recorded beside Scoreboard 1 and Q10 is put to the designer with it.
    If he says yes, task 14 moves up to here. The default is to carry on to 2C.

#### Session 2C: road transport and buildings

- [x] **Task 11 · Road transport.** Step 6; deep. *Done 2026-12-23, tenth session.* Fuel per unit of travel first, then the
  electric share of the fleet from sales and turnover.
  - *Done when* road CO₂ follows the record to 2023 and a stated path of sales shares
    gives a 2050 fleet.
  - *Read.* R12, R26. Needs the IEA's electric vehicle data file, which the designer
    downloads (Q24). Without it, the drafted regional table goes in as `placeholder`.
  - *From task 29.* The sales share is an S-curve and the fleet follows by turnover. The
    IEA's frozen-policy share held level leaves 65% of cars on fuel in 2100; the default
    is a share that keeps climbing, with that as the low case. Cars per head is a need on
    its own curve, with a ceiling that falls with density (Dargay et al. 2007; R34): the
    dial a compact-cities tape would move.
- [ ] **Task 12 · Buildings: fuel mix, floor area, cooling, heating.** Step 7; medium.
  - *Done when* buildings' direct CO₂ follows the record, cooling appears in electricity
    demand, and heating moves off fuel at a stated rate after 2050.
  - *Decided.* Cooling and the electrification of heating are named assumptions
    (2026-11-15; Q16, Q28).
  - *Read.* R13, R14, R31, R34. Run the terms by region: much of the world's fall in CO₂ per
    square metre is new floor area in warm places. Floor area per head is a need curve
    against income; the low-demand level (30 m² a head in homes, Grubler et al. 2018) is
    its low case ([`technology_change.md`](../design/technology_change.md)).

#### Session 2D: what is left of the crude step

- [ ] **Task 13 · Europe and Central Asia's steam product.** Medium. Small in the world
  (0.4 Gt) and inside the region the game's tapes are set in.
  - *Done when* power and heat in that region is within a few points of the record.
- [ ] **Task 19 · General productivity, measured.** Step 4; medium. *Promoted from the
  bench at checkpoint 1, 2026-11-16.* Taken before task 13.
  - *Does.* Measures the fall in inputs other than energy per unit of output from
    EXIOBASE's own tables, and states a rule to 2100 that replaces the crude step's
    halving after 2050.
  - *Done when* the walk's CO₂ per unit of GDP after 2050 is set by a measured rule, and
    the scoreboard shows the crude step's weight before and after.
  - *Read.* R23 (Cap et al. 2024; De Koning et al. 2016's 0.02 to 0.9% a year), R17.

#### Session 2E: the 2050 world goes to the game

- [ ] **Task 8 again · Scoreboard 2.**
- [ ] **Task 14 · Replace the constants in `engine/intensity.py` with the 2050 world**
  (issue #17), and re-export the tapes with the stamp in the export.
  - *Also here (from task 27).* The tapes still solve on `baseline_2011_agg7`, where the
    rest-of-Asia block is whole. Moving them to a split world makes at least one cover
    1.09 bricks, so covers are re-sized in this task, once; then the unsplit world goes.
  - *Done when* no tape reads the two scalars. This meets success criterion 3.
  - *Gate.* Q10, which is the designer's call at checkpoint 2, with the pass mark (Q2).

### Round 3: the named assumptions, and closing

- [ ] **Task 31 · Connect capture and removal.** Outside the table; small. *New
  2026-12-22.* Their rows are in the ledger and nothing reads them.
  - *Done when* the walk's report shows CO₂ before and after capture and removal, from the
    ledger's rows, zero until 2050.
  - *Read.* R25, R28, R30.
- [ ] **Task 15 · The sensitivity report.** Each named assumption at its low, central
  and high value: data centres, fusion, the ceiling and pace of solar and wind and their
  cost, electric vehicles, capture and removal, cooling, heating.
  - *Done when* each one's effect on world and regional CO₂ at 2050 and 2100 is in one
    table. This meets success criterion 4.
  - *Read.* R14, R15, R27, R28, R29, R30, R31, R33.
  - *From task 29.* Each assumption is varied one dial at a time. Beside each path, the
    two checks [`technology_change.md`](../design/technology_change.md) asks for: its yearly addition against the record
    (the outside view), and for technologies that wait on policy, the share history says
    gets built. The table sets our central value beside the schools the page names.
- [ ] **Task 26 · 2050 to 2100 for the tapes:** re-solved at later snapshots, or scaled
  along the baseline (Q14, decided when this task is planned).
- [ ] **Task 28 · The page "Using your own data for a step".** *New 2026-11-15, from the
  emphasis under* [How data is held](03-research.md#how-data-is-held-four-tiers-proposed): the table shape for a
  step, a worked converter, and how to point the walk at the result.
- [ ] **Close.** Harvest decisions into `assumptions.md`, migrate what is open to the
  backlog, write the deferred topics, stamp the header (`AGENTS.md`, modelling
  discipline 5). The designer says whether the intent is met.

### The bench

Tasks with no place in a round. A scoreboard promotes one; the rest are migrated to the
backlog or cut when the plan closes. In the order the evidence so far suggests.

| Task | Step; depth | What is known |
|---|---|---|
| 4 · Growth by kind of demand | 1; medium | *Benched at checkpoint 1, 2026-11-16.* About 0.15 Gt in the hindcast (R5, R6); after 2025 its effect is largely the steel and cement task 9 carries. Card kept in round 2's list |
| 17 · Aviation and shipping as their own step | 9; medium | The fastest-growing source in Medium after 2050: 1.3 Gt today, 3.8 Gt in 2100. No research chunk has looked at it |
| 18 · Industry's energy and fuel switching by sector | 8; medium | *Raised 2026-12-23:* with steel and cement out, the rest of Mainland East Asia's industry needs −8.3% a year, the largest rate in the crude step. Needs energy use by sector, which is not open (R26); waits on the tier 3 question |
| 16 · Poorer regions' budgets coming to look like rich ones | 2; medium | The task as first written is met: the spending step cannot run away (R16). What is left is a convergence rule, under 0.5 Gt in 2050 |
| 34 · Steel by where it is used | 8; medium | *New 2026-12-23 (task 9).* The rule reads steel where it is made, so a region that imports it looks like a slow builder (Africa and the Middle East close 0.4% of the gap a year). The table's own trade shares could turn tonnes made into tonnes used. Leans low after 2050 |
| 21 · Methane and nitrous oxide | 10; assumption, then medium | No effect on CO₂. Needed to compare with Medium in CO₂-equivalent, and for the temperature the game states |
| 20 · Trade: measure, then state | 13; assumption | Under 1% of world CO₂; moves CO₂ between regions (R22) |
| 22 · Food and diet | 3; assumption | About ±0.3 Gt in 2050; needed by the diet tapes more than by the baseline (R21) |
| 23 · Demographic inputs to step 2 | 2; assumption | Age is in KC's file (R2); household size has no source |
| 24 · Capital coefficients stored separately; the 2011 construction trough | 12; medium | |
| 25 · The economy-size step at 7 and at 49 regions | | Closes Q1 |
| 35 · A ceiling on solar and wind for each region | 5; medium | *New 2026-12-23 (task 10).* One ceiling for all leaves no fossil power in Europe and Latin America by 2050, where hydro and nuclear already fill much of the grid. The walk's world fossil share in 2050 is 16% against the IEA's and Medium's 30%, worth 4 to 5 Gt. A ceiling on what is left after hydro and nuclear is the simplest form |
| 33 · Central Asia's own emissions | 1; medium | *New 2026-12-22 (task 27).* The split gives each part of the rest-of-Asia block the same emissions per euro. The Caucasus and Central Asia get 0.20 Gt in 2011 against 0.52 on record. It hides about 0.4 Gt of Europe's excess in the region the tapes are set in, so take it beside task 13. Splitting the block's emissions by the CEDS record, sector by sector, would fix it |
| 30 · Urban and rural households | 2; medium | *New 2026-11-16 (task 29, R34).* Second order for the world total; the gap is large in China (about 2.6×, mostly income) and small in India. Urban form already enters as a ceiling on cars and floor area (tasks 11, 12) |

Carried over, small, to be done beside whichever task touches them: re-export the tape
table (not done since the re-spend rule changed); bring the source register in the design
doc up to date with the licences read on 14 and 15 November.

## Session log

Newest first. One entry per session: what it set out to do, how it went, what it found,
what changed in the plan, and what it did not verify. Entries before the sixth are in
[`03-history.md`](03-history.md), as written.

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

### Ninth session, 2026-11-16: session 1C, the ledger and scoreboard 1

**Set out to do.** Tasks 7 and 8, then stop at checkpoint 1.

**How it went.** The main session wrote the ledger's rows. Two Sonnet subagents built the
rest from cards at the same time: the loader and its tests, and the walk's and the
scoreboard's new sections. Their handoff notes are `data/research/notes/1C-task7-handoff.md`
and `1C-task8-handoff.md`. The main session then wired the ledger into the walk, ran the
walk (eight runs) and wrote the scoreboard up. One question went to the designer: the
electric-car sales path. He chose a share that climbs to 95% at about the IEA's pace (37%
of sales in 2035, 58% in 2050).

**Built.**

- `data/baseline/ledger.csv`: 86 rows, all read by no step yet. It has the demographic
  inputs of step 2; steps 3, 4 and 6 to 13; steel and cement for task 9; and the named
  assumptions, each curve as start, speed and ceiling in three cases. Capture and removal
  sit outside the table.
- `jobs/ledger.py` and `just ledger`. It checks nine input tables for columns, status,
  kind and tier, the nine dials of every named assumption, and that all thirteen steps are
  named. The walk runs it before solving, and the walk's stamp now covers `ledger.csv`.
- `kind` and `tier` added to the generation, capacity, elasticity and cost tables;
  re-running the jobs that write them gives the same files. Solar and wind's `rate` is now
  `speed`, with `start` rows beside it. Two new statuses: `stated` (read by no step) and
  `open` (a dial with no value yet).
- The walk makes five leave-one-out runs, builds 2023 for the past, and writes
  `walk_sectors.csv` and `walk_electricity.csv`. The scoreboard prints all seven sections.

**Found.** See [Scoreboard 1](#scoreboard-1-2026-11-16). In short: two thirds of the fall
from growth alone rests on the crude step; the 2100 gap to Medium sits in East Asia, Europe
and North America; East Asia's electricity per head runs away under the use rule; and the
forward electricity rule grows with GDP on its own, which also makes the economy-size
weight meaningless after 2025.

**The re-ranking of round 2 this proposes** (the designer's call at checkpoint 1):

1. **Task 27, the region split, stays first.** Every regional fit after it depends on it,
   and it is cheap.
2. **Task 9, steel and cement, stays second.** East Asia is the largest share of the 2100
   gap (8.8 Gt), and the page on technology puts saturation at about 4.8 Gt in 2050.
3. **Task 10, electricity from demand and supply, moves ahead of task 4.** Electricity mix
   is the second weight in the walk (21 Gt in 2050), and three of this scoreboard's
   faults are in the forward rule: rich regions' fossil power at zero by 2050, East
   Asia's 82 kWh a head, and generation that grows with GDP on its own.
4. **Tasks 11 and 12, road transport and buildings, unchanged.** The rich regions' gap
   (10.5 Gt in 2100) is fuel outside power, and the physical check says they must add
   electricity.
5. **Task 19, general productivity, promoted from the bench into session 2D**, before
   task 13. The walk falls 0.58% a year after 2050 against 1.4 to 1.85%. Each 0.2 points
   of that rate is about 3.5 Gt in 2100, and the crude step's halving is the only thing
   setting it.
6. **Task 4, growth by kind of demand, back to the bench.** R5 and R6 sized it at 0.15
   Gt, and task 9 carries what it would do after 2025.
7. **Task 13, Europe's steam,** stays in 2D. Europe is the worst region in 2023 (+18%) but
   inside its mark.

Agriculture and waste fail their proposed marks (0.4 Gt together). That is not worth a task
yet; it goes with Q2 at checkpoint 2.

**Changed in the plan.** Tasks 7 and 8 ticked; Scoreboard 1 recorded. The designer
accepted the re-ranking the same day: task 4 to the bench, task 19 into 2D, and the
session table updated.

**Not verified.** The leave-one-out runs of spending mix and crude intensity were run
once in the full walk and not checked separately. The tiers on `technology_costs.csv`
follow each row's licence and were not reviewed row by row. The physical check after 2025
is the forward rule's estimate of generation, not the walked table's output of
electricity.

### Eighth session, 2026-11-16: the point of view and the technology framework

**Set out to do.** Task 29, as a working session with the designer. It began one step
earlier: the designer asked for the project's point of view to be written down first,
since the technology choices are where it shows.

**How it went.** The point of view was drafted, edited by the designer and committed as
`docs/design/the_conversation.md`, with a pointer in AGENTS.md and an entry in the game
repo's DECISIONS.md. The four families of the task card were tested against the data and
the designer simplified them: one maturity curve, three dials, used twice. Two research
chunks (R33, R34) ran on a standard model, two at once, while the main session tested the
framework on two open records. The page was then written on that footing.

**Found.**

1. **The three-dial curve is the literature's standard form,** for supply (Cherp, Kazlou,
   Odenweller, Bento and Wilson) and for need against income (Dargay, Pauliuk, Bodirsky).
   It needs a speed check against the record, a delivery discount for technologies that
   wait on policy, and a step from stock to flow for materials.
2. **Yearly cement per head is a hump, not an S** (Andrew's data, 18 countries,
   1950–2023): peaks of 323 to 1,721 kg a head at $13,000 to $32,000, then plateaus of 110
   to 400 kg. How fast a country builds matters as much as its income. India following the
   East Asian rather than the Latin American pattern is about 0.8 Gt a year of cement CO₂.
3. **Wind and solar have outrun the older feasibility medians.** Leading countries added
   3 to 6 points of share a year and the world 1.6 in 2025 (Ember), against national
   medians of 0.6 to 0.8 a point per technology in Cherp et al. 2021. The central path
   needs about 2 for the world.
4. **The IEA's frozen-policy sales share for electric cars leaves 65% of cars on fuel in
   2100,** by fleet turnover at a 17-year life. A choice like the one made for solar.
5. **The urban/rural split is second order for the total**; urban form matters through
   the ceiling on cars and floor area.

**Changed in the plan.** Task 29 done and agreed. Its consequences were written into the
cards for tasks 7, 8, 9, 10, 11, 12 and 15 and the named-assumption section; task 30
(urban and rural households) added to the bench; R35 to R37 proposed. No change to the
order of the rounds: the ranking of what moves the result agrees with it. R33 and R34 added to the
research page. *Decided* and *Waiting for you* updated in `03-decisions.md`.

**Not verified.** Most figures in R33 and R34 were read at abstract or summary level and
are marked there. Whether Kazlou et al.'s 1.45% a year is in the same units as Ember's
share points. The OWID income column's own source and licence (used only in a local
test, nothing committed from it).

### Seventh session, continued 2026-11-16: session 1B built

**How it went.** Tasks 5 and 6 were built in parallel by two subagents that left the walk
untouched and wrote handoff notes; a third wired both in, re-ran everything and wrote the
design docs. The usage window ran out during the wiring and the work resumed the next
morning with nothing lost. The session ended when the designing model's own window ran
out; the bookkeeping was finished by a second model.

**Found.**

1. **The first whole walk lands at 40 Gt in 2050 and 56 Gt in 2100:** see
   [Round 1 so far](03-history.md#round-1-so-far-2026-11-16). Most of the fall from the growth-only
   curve comes from the crude intensity step, which is a placeholder.
2. **The pace of solar and wind is chosen, not fitted.** A logistic fitted on Ember's
   2011–2025 world share gives a rate of 0.157 a year; the central case uses 0.12, which
   puts 2035 near the IEA's level, as decided under Q29. The ceiling sets 2100 more than
   anything else in power.
3. **Fossil generation reaches zero by 2050 in Europe and Central Asia and in USA and
   Canada.** Their measured fall in electricity use holds generation flat while the
   world's nuclear growth is applied to every region alike. An artefact of the crude
   rule, stated in the design doc; task 10 replaces it.
4. **Heat plants are not walked** and carry about 3 Gt in 2050. Task 13 is the natural
   home.
5. **The handover at 2025 is abrupt.** The fitted rates give way to one published rate
   for every group and region; East Asia's industry goes from −5.9% to −1.6% a year.
6. **China's "other transformation" in CEDS more than doubles after 2019** (0.41 to 0.91
   Gt by 2023), with nothing in its industry rows falling to match. It is after the fit
   years and explains most of East Asia's miss in fuel supply at 2023. Not explained.
7. **Forward costs of wind and solar** now fall at Way et al.'s rates, which makes them
   50 to 85% dearer by 2050 than the old extrapolation. It moves no CO₂ figure.
8. **After 2050 the walk does not slow emissions enough** (CO₂ per unit of GDP −0.6% a
   year against −1.4 to −1.85%). The halving rule for a lever with no mechanism is doing
   most of the work and is the weakest part of round 1.

**Changed in the plan.** Tasks 5 and 6 ticked. Task 29 added before session 1C, from the
designer's note of 2026-11-16. *Round 1 so far* recorded under the scoreboard.

**Not verified.** The IEA's nuclear figure for 2050 (×1.80) was not re-read at the
source; the technology card reads ×1.73. The CEDS method paper and three references on
high-renewable systems are marked "to be confirmed" in `references.md`. CEDS's 2023 drop
in iron and steel process CO₂ (594 to 413 Mt) was not looked into.

### Seventh session, 2026-11-15: session 1A built

**Set out to do.** Session 1A (tasks 1, 2 and 3), and as much of 1B as one usage window
allows. Also to learn how a session runs when one model designs and reviews and cheaper
models build.

**How it went.** The orchestrating model read the plan, fixed the design of each task and
wrote a brief; each task was built by one subagent (tasks 1 and 2 by a larger model, task
3 by a smaller one), with tasks 1 and 3 in parallel because they share no files. Each
came back in 5 to 13 minutes, was reviewed against the diff and the checks, and was
committed. 1A took about 45 minutes of clock time. All the data it needed was already on
disk.

**Found.**

1. **The growth-only curve is 84 Gt in 2050 and 155 Gt in 2100,** not about 75: see
   [The growth-only curve](03-history.md#the-growth-only-curve-2026-11-15). The walk starts 22% over
   the record and grows a little faster than world GDP.
2. **The walk's world GDP grows more slowly than the sources it reads,** because regions
   are summed at market rates. The OECD path gives a factor of 1.68 for 2025–2050 summed
   that way and 1.80 at purchasing power. No single region is affected; the world total
   is. It matters wherever the walk's world GDP is set beside Medium's.
3. **Mainland East Asia's economy is flat after 2050 on the OECD path** (China's GDP in
   2100 is 3% under 2050). On the committed fallback it keeps growing, which is most of
   the 10 Gt between the two runs in 2050.
4. **Rebasing population to the World Bank's 2025 level puts the world at 9.67 billion
   in 2050 and 10.01 in 2100,** just above KC's own 9.59 and 9.89 and beside Medium's
   9.65 and 9.96.
5. **The rest-of-Asia block is measured (R32):** 1,099 million people, of whom 527
   million belong in South Asia and 101 million in Europe and Central Asia.
6. **Medium's comparison figures: 28 are committed.** The first draft held 37. Medium's
   steel, cement and final energy (nine figures, all in R3's list) were held back to
   keep to the number decided under Q21; the range across models, the base year and
   power's CO₂ took their places. Task 9 will want the steel and cement figures.

**Changed in the plan.** Tasks 1 to 3 ticked. The growth-only curve recorded under the
scoreboard. R32 added. The designer's tentative approvals recorded in
[`03-decisions.md`](03-decisions.md).

**Not verified.** The IEA's regional membership behind the fallback GDP follows its
usual definitions; Annex C of the 2025 edition was not read. Three of the IEA rows in the
comparison table (population) and the band after 2050 rest on research notes and were not
re-read at the source. The OECD file's regions were checked against its own population
totals and agree within 1% only where it models every country. The committed economy
table is 1.5 MB, larger than a "small derived table" suggests; holding it by EXIOBASE
region in place of by country would shrink it and lose what task 27 needs.

### Sixth session, 2026-11-15: the plan restructured

**Set out to do.** Make the plan something a session can start from and the designer can
steer: one short file to read, tasks in an order, and his decisions in one place.

**How it went.** One session, no research agents. The plan was read whole, with
`AGENTS.md`, the plans README, the two closed plans and the design doc.

**Found.**

1. **The plan could no longer be read in one go.** It grew from 813 to 2,053 lines in
   the fifth session. The file reader this session used returned the first third of
   it, so a session told to "continue plan 03" would have started from a partial read.
2. **The list was already rough-first, and stopped giving structure after task 8.**
   Tasks 9 to 26 were eighteen items with no checkpoint. The title and the old
   milestones A to D still read as past first, then 2050, then 2100.
3. **The past is a test, not a stage.** One rule for steel and cement closes most of the
   2025 gap and is worth about 4.8 Gt in 2050 (R10, R11).
4. **Task 4 was ranked on a size the research has since removed** (R5, R6).
5. **Forward costs of wind and solar already run in the code,** at the wrong rate: see
   task 6.
6. **Cooling's ceiling had no source.** R31 found a published form for it, read at
   second hand: in hot regions the ceiling is close to every household, so the
   assumption that matters there is the pace, which follows income.

**Changed in the plan.** Four files in place of one, sections moved as written. Three
rounds with a scoreboard and a checkpoint each. A card per task. Task 4 moved to round
2; tasks 27 and 28 added from decisions of 2026-11-15; tasks 16 to 25 put on a bench.
*Waiting for you* written in [`03-decisions.md`](03-decisions.md), by when each call is
needed. The plans README gained two paragraphs and `docs/calibrating-corrections.md` a
worked example.

**Not verified.** No code was run. The cards restate the research results; no figure in
them was re-read at its source. The expected sizes (75 Gt growth-only, 7.7 Gt from power,
28 to 30 Gt in 2050) are the earlier sessions' estimates.

### Earlier sessions

| Session | Date | What it did | Record |
|---|---|---|---|
| Fifth | 2026-11-14 and 15 | The research chunks, R1 to R30; the designer's framing decisions | [Fifth-session handoff](03-history.md#handoff-2026-11-14-fifth-session-the-research-chunks) |
| Fourth | 2026-11-14 | The wide survey, the variable inventory, one task list | [Fourth-session handoff](03-history.md#handoff-2026-11-14-fourth-session-the-wide-survey) |
| Third | 2026-11-13 | Wind and solar recipes, the change-ratio mix, the walk's skeleton, the sector check | [Third-session handoff](03-history.md#handoff-2026-11-13-third-session) |
| Second | 2026-11-12 | Economy size and spending mix against the record | [Results with three steps](03-history.md#results-with-three-steps-economy-size-spending-mix-electricity-second-session) |
| First | 2026-11-11 | The electricity step and its first hindcast | [Milestone A results](03-history.md#milestone-a-results) |
