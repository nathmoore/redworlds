# 04 — Power pathways: what decides how far each source of electricity goes

**Status: OPEN** (written and started 2026-12-23).

**Designer intent (Nathan, 2026-12-23).** "We need to look at multiple pathways of how far solar and
wind and hydro and nuclear can go." Nathan would rather the limits rested on "expected technology
maturity", on the fossil plants we assume stay in as firm power, or on the IEA's reports, than on one
round number. Simple assumptions are fine for now.

**Success criteria.**

1. No single number stands in for storage, firm power and politics at once. Each has its own row, with a source or a stated reason.
2. Every region's 2050 and 2100 mix can be explained in a sentence: what runs when the sun and wind do not, and why that.
3. At least four named pathways run from the same code, side by side, each beside a published relative.
4. One pathway is the baseline, by decision. The others are only in the sensitivity report.

**Added rigour (agent).** Three rounds with a checkpoint after each, a licence for every source, and the
simple version kept as the thing to beat. Drop any that stop serving the intent.

---

## For Nathan: checkpoint A, one choice

**Which of two worlds is the baseline?** It decides how much fossil power is left for the tapes to replace. Nothing is waiting on it: the walk uses the first until you say.

| | What it says | Fossil share of the world's electricity, 2035 / 2050 / 2100 | World CO₂, Gt, 2040 / 2050 / 2100 | Sits beside |
|---|---|---|---|---|
| **Keeps climbing** (in use) | Regions go on building solar and wind about as they have been | 41 / 24 / 17% | 35.1 / 33.3 / 29.3 | IEA Stated Policies: 23% in 2050, if announced plans happen |
| **Frozen policy** | No new policy, so every region slows to one low speed | 46 / 32 / 18% | 37.4 / 35.8 / 29.4 | IEA Current Policies: 31% in 2050. CMIP7 *Medium*: 30%, then 19% in 2100; 33.9 Gt and 32.9 |

*For the first:* it predicts the last few years best, and you chose on 2026-11-15 to keep solar and wind climbing. *For the second, which the agent would pick:* the baseline is
meant to be a world where nobody does anything new, everything else in the walk is set beside *Medium*, and it lands near the published figures by region too (Africa and the
Middle East 54%, where the IEA has 59% and the first has 32%). By 2100 the two meet. Changing it is two rows and a new run.

**A second choice: is a TWh worth a TWh?** Your point of 2026-12-23, now measured (task 14). In Europe a plant that runs all year replaces 0.6 TWh of fossil power for each TWh it makes
in 2040, 0.5 in 2050 and 0.4 by 2100. The rest pushes out sun and wind that had it covered.

| One tin, 2040 to 2100 | One for one (in use) | By the hourly model |
|---|---|---|
| One reactor, which is the brick | 0.231 Gt | 0.097 Gt |
| Fusion, 1.3 plants | 0.230 Gt | 0.094 Gt |
| Geothermal, 1.7 GW | 0.237 Gt | 0.053 Gt |

*If you say yes,* the brick shrinks to 42% and every other tin with it: about 1.7 million cars, 1 million homes, a week of longer life for things. Geothermal becomes the weakest build.
*The model leans low:* it has no power lines between places and no hydro that waits its turn, so the truth is between the two columns. The agent would use it, because one for one is
certainly too kind to building. *Until then:* one for one.

**And which piece deserves depth next?** The agent's order: power lines between places (task 6), which would sharpen the choice above, then the hardest hours (task 10).

## Where to pick this up

Round 1 is done and everything is run, exported and written up on walk `f0b8d63131bb` (2026-12-24). Three things can go next, none waiting on the choices above:

1. **Methane and nitrous oxide after 2011** (in the [backlog](../backlog.md), and it needs a plan of its own). The most useful: 43% of what *Buy Less* is worth rests on gases that have no rule.
2. **Task 6, power lines between places.** It sharpens what a TWh is worth. The atlas on disk has yearly results for each place and no hours, so it needs hourly weather or another source first.
3. **Tasks 7 and 8,** nuclear and new geothermal in more depth. Smaller, and useful to the pathways alone.

When Nathan has chosen: for *Frozen policy*, copy the low values of `solar_wind_speed` and `solar_wind_own_pace` into the central rows and swap the first two rows of
`power_pathways.csv`. For the hourly model, pass `worth_by_year` to `solve_over_window` in the export. Then `just walk-baseline`, `just sensitivity`, both exports, the covers, and the figures in the docs.

---

## Is 75% arbitrary?

Partly. It was a judgement, placed just above a published figure.

**Where it came from.** The IEA's net-zero plan has solar and wind making 71% of the world's electricity in 2050, still rising (plan 03,
[R29](03-research.md)). We rounded up to 75%, with 60% and 90% either side.

**What it does not show.** No source gives 75% as a maximum. It came from a world trying to reach net zero, and our baseline is not that
world. The record cannot settle it either: growth to 2025 fits 60, 75 and 90% equally well.

**What the simple version does now.** Since 2026-12-23 the 75% is a share of what hydro, nuclear and the other clean sources *leave*. Fossil plants keep the
other quarter of that room. World electricity is then 51% solar and wind and 26% fossil in 2050. The IEA has 44% and 31% if policy stays as it is (Current
Policies), and 50% and 23% if announced plans happen (Stated Policies). So today's rule sits between the two, nearer the second.

**Is it a hard limit?** No. Measured the same way, six countries were already past it in 2025: Ethiopia, Sweden, Norway, Denmark, Finland and
Switzerland, at 84% or more. They lean on hydro, nuclear, bioenergy or their neighbours. The world is at 23%. (Our arithmetic on Ember's data, countries over 20 TWh.)

## What the research found

### 1. 75% is about what two hours of batteries gives you

Ember ran ten years of hourly weather at 4,465 places and asked how much of a constant load solar, wind and batteries could meet. We averaged its
results over our regions, weighted by electricity use, for plants that could make 1.15 times what is needed over a year:

| Batteries, in hours of average use | 0 | 2 | 4 | 8 | 12 | 24 |
|---|---|---|---|---|---|---|
| Share of the load met, world | 70% | **75%** | 79% | 85% | 89% | 93% |

The first hours are worth the most. Going from 2 hours to 12 adds 14 points and takes six times the batteries.

The IEA's Current Policies path has about 0.9 hours in 2035 and about 1.8 in 2050. So 75% is a fair number for 2050 under frozen policy, for a
reason we did not have when we chose it. It should also move: up with storage, down without it.

The limits of this: a constant load, no power lines between places (both make it harder than real life), and the best mix at each place whatever it costs (easier).
It is a think tank's model, not a peer-reviewed paper.

### 2. The weather hardly separates our regions. Fuel and pace do

With two hours of batteries the seven regions run from 72% to 77%. What the IEA expects them to *build* differs far more. Fossil share of electricity in 2050:

| Region | The walk | IEA, Current Policies | IEA, Stated Policies |
|---|---|---|---|
| Africa and Middle East | 41% | 59% | 48% |
| South East Asia and Pacific Ocean | 31% | 51% | 42% |
| South Asia | 31% | 29% | 24% |
| Mainland East Asia | 26% | 24% | 15% |
| USA and Canada | 20% | 35% | 26% |
| Latin America and the Caribbean | 17% | 15% | 8% |
| Europe and Central Asia | 11% | 21% | 16% |
| World | 26% | 31% | 23% |

The IEA's areas are not quite ours: India for South Asia, China for East Asia, South East Asia with Japan, North America with Mexico. Shares are our arithmetic on its tables.

We are close in three regions and 10 to 20 points under Current Policies in the other four. Those four include the places with their own cheap gas: North America, the
Middle East, Russia. One ceiling cannot say that. A pace for each region can.

### 3. A plant that is kept is not a plant that runs

In the IEA's net-zero path, a third of today's coal, gas and oil capacity is still standing in 2050 (1,660 of 4,854 GW). It makes 0.4% of the electricity. Gas
plants there run about 3% of the hours in a year.

So "what stays in as firm power" is two questions. How many plants are *kept*? How much do they *run*? Only the second makes much CO₂. The walk answers both with one leftover.

### And two gaps in our clean supply

- **It grows too little.** Hydro follows population, and bioenergy and geothermal stand still. Hydro, nuclear and the rest come to about 3,450 TWh less than
  the IEA has in 2050, about 7% of the walk's electricity that year.
- **New nuclear goes to the wrong places.** It is shared out by growth in need. South Asia gets 959 TWh in 2050 (the IEA: India 502). USA and Canada gets 1,020 (North America 1,859).

## What replaces the one number

Five questions, each a part that can start crude and be swapped later
([Start simple, leave a socket](../design/baseline_walk.md#start-simple-leave-a-socket)).

| Question | Function | Today | First version | Could later read |
|---|---|---|---|---|
| How much *can* solar and wind supply here? | `usable_share(region, year)` | 75% | A table: hours of batteries to share | Grids between countries, long storage, real demand hour by hour |
| How fast *does* it get built? | `logistic_share` | One speed everywhere | A speed per region, from its own record | Fuel prices, policy, public support |
| What clean firm supply is there? | `clean_firm_twh` | Population, a world multiplier, flat | A path for each source, capped by what the region has | Costs, building times, dry years |
| Which fossil plants are *kept*? | `firm_power.firm_table` | Not asked | A fixed amount of firm plant per unit of use | Hardest hours by region, plant ages |
| How much do they *run*? | `forward_generation_mix` | What is left | What is left, checked against plants kept | Fuel prices |

**The seam.** In `jobs/electricity_forward.py`, `forward_generation` calls `logistic_share(start_share, rule.ceiling, rule.rate, …)`. The
constant `rule.ceiling` becomes a value for each region and year. Everything downstream still receives one share, and a table filled with 0.75 must give today's answer exactly.

**The data.** Dials stay as rows in `data/baseline/electricity_forward.csv`, in its present columns, with real region names and a pathway in the variable's
name where a case is today. One new file, `usable_solar_wind.csv`, kept out of git (question 2), holds hours of batteries against share met: seven regions by six
levels, 42 rows. Rows are by year, so a game that opens in 2040 needs nothing extra.

### The dials for each technology

Start, speed and ceiling, as in [How the walk models technology change](../design/technology_change.md). These are where the range sits, not yet values chosen.

| Technology | Start | Speed | Ceiling or range |
|---|---|---|---|
| **Batteries** | Now: about 0.3 hours of average use | 0.9 hours in 2035 (Current Policies) to 1.5 (net zero). $190 a kWh in 2025, $100 in 2050 (IEA) | None known; worth less with each hour |
| **Long storage** (over 100 hours) | Not at scale | Not known | Has to reach about $1 a kWh to replace *all* firm plant, $20 to help much (Sepulveda et al. 2021, abstract) |
| **Large nuclear** | Now: 421 GW | 16 GW a year net (Current Policies) to 31 (net zero). The world connected 6.8 GW in 2024. Reactors finished in 2021–24 took a median 8.5 years | 561 to 992 GW in 2050 (IAEA, 2025 edition) |
| **Small reactors** | After 2030 | Inside nuclear | 5% of new nuclear by 2050 (IAEA low) to 24% (high) |
| **New geothermal** (deep, drilled anywhere hot enough) | About 2030, our guess | US: $330 a MWh now; in 2035 $195 (Current Policies) or $50 (the IEA's hopeful case) | 59 GW of all geothermal in 2050 (Current Policies) to 800 GW (hopeful) |
| **Hydro** | Now: 4,400 TWh | Its own record, 2010–2025 | About 5,300 TWh more could pay without breaking strict river limits: Asia 3,900, Africa 600, South America 340, North America 330 (Xu et al. 2023) |
| **Fossil plants** | Today's fleet, by age | Retire at 45 years (coal) or 35 (gas) | Kept for backup beyond that: the new dial |

## The pathways

*As planned; what was built, with its names and settings, is in the [log](#session-log), task 5.* Each is one setting of the same dials. **Only the first is the baseline.** The rest are for the sensitivity report, and show the room a tape has.

| Pathway | Batteries, hours of use: 2035, 2050, 2100 | Solar and wind | Nuclear in 2050 | Fossil | Published relative |
|---|---|---|---|---|---|
| **Frozen policy** (baseline) | 0.9, 1.8, then 4 (ours) | Today's central speed | 2 × 2025 | Ages out; replaced like for like | IEA Current Policies (31% fossil in 2050); CMIP7 *Medium* (30%, then 19% in 2100) |
| **Fast storage** | 1.5, 4, 12 | The pace of 2011–2025 kept up | 2 × | Kept for backup, seldom run | Way et al. 2022, fast transition (solar and wind 90% in 2050) |
| **Nuclear-heavy** | 0.9, 1.8, 4 | Central | 2.6 to 2.9 × | Ages out | IAEA high case; IEA net zero for nuclear only |
| **Gas stays** | 0.9, then level | Slow, and stops at 60% | 2 × | New gas where gas is cheap | US EIA reference case (42% fossil in 2050) |
| **New firm power** (round 2) | 0.9, 1.8, 4 | Central | 2 × | Ages out | IEA *Future of Geothermal*, 800 GW |

IEA Stated Policies (23% fossil in 2050) is a marker between the first two, not a pathway of ours. The figures for Medium, Way and the EIA are from plan 03's R27.

No battery at all still allows about 70%, so the old low case of 60% was never about the weather. It says people stop building. That is why it is now a pathway with a reason.

## The sources

| Source | Gives us | Licence, as its page states it | Use |
|---|---|---|---|
| Ember yearly data | Generation and capacity by country | CC BY 4.0 | Committed already |
| Ember, *Harnessing the winds* (Nov 2026) and its atlas | Share met by hours of battery, 4,465 places | CC BY 4.0 on the report and the atlas site. The code repository states none | Fetched and kept out of git, with a stand-in from the report (below) |
| IEA *World Energy Outlook 2026*, body and Annex B | Storage to 2035; costs of plants and batteries to 2050 | CC BY 4.0 | Commit figures |
| The same, Annex A, and the free dataset | Mix by region to 2050 | CC BY-NC-SA 4.0 | Cite and compare only |
| IEA *Energy Technology Perspectives 2026* | Battery energy in 2035, three scenarios | CC BY 4.0 | Committed: `technology_cards.csv` |
| IEA *The Future of Geothermal Energy* (2024) | New geothermal's potential and cost | CC BY 4.0 | Commit figures |
| NREL Annual Technology Baseline 2025 | US costs, three cases to 2050 | CC BY 4.0 | Fetch if the IEA's are not enough |
| Global Energy Monitor | Every plant, with its year built | CC BY 4.0 on its form (plan 03, R9) | A person fills in the form once; commit a summary |
| IAEA RDS-1 and RDS-2 (2025 editions) | Nuclear by region to 2050; building times | None stated in the reports; the terms page would not load | Cite only |
| Xu et al. 2023, *Nature Water* | Hydro still worth building, by continent | All rights reserved | Cite only |
| Hoes et al. 2017, *PLOS ONE* | Every river's physical potential | Article CC BY 4.0; data under the archive's own terms, not read | Cite |
| Tong et al. 2021 | Hourly reliability, 42 countries | Article CC BY 4.0; data "other (open)", no licence text | Cite; do not commit the data |
| US EIA hourly grid data | Demand hour by hour, one region | Public domain | Fetch, round 2 |
| IPCC AR6 scenario database | Ranges to 2100 | Restricted redistribution (plan 03, R19) | Cite only |
| BloombergNEF, Lazard, Project InnerSpace | Prices; heat maps | In copyright, or no licence found | Cite, or leave |

## The tasks

Taken from the top. A task that will not finish is cut to its crudest form and marked `placeholder`.

### Round 1: the whole thing, crudely

- [x] **1 · The ceiling comes from storage.** *Done 2026-12-23; the result is in the [log](#session-log).* Build `usable_solar_wind.csv` with a small job. Add a row of battery hours for 2025, 2035, 2050
  and 2100. Replace the constant with `usable_share`. The table is built locally and not committed; without it the walk
  uses the stand-in from Ember's report, and the stamp says which. *Done when:* a table of 0.75 gives today's numbers exactly in a test; the walk's ceiling
  reads about 72% in 2035, 75% in 2050 and 79% in 2100; and a printed table sets each region beside the IEA. *Default:* the baseline row of
  the pathway table, and 1.15 times the need built. One session. The 2050 total should hardly move: the gain is that the number has a cause and can be argued with.
- [x] **2 · The other clean sources grow.** *Done 2026-12-23; the result is in the [log](#session-log).* Hydro follows its own record and slows toward what is left to build. Bioenergy and
  geothermal follow theirs. New nuclear goes first where plants already are. *Done when:* each source has a path by region, and the 3,450 TWh gap is closed or explained.
  *Default:* fit on Ember; use the IEA and IAEA only to compare.
- [x] **3 · A pace for each region.** *Done 2026-12-23, with a halfway pace and not the default below; the result is in the [log](#session-log).* Fit solar and wind's speed on each region's 2015–2025. *Done when:* all seven speeds are printed beside the one we use, with
  what each does to 2050. *Default:* use a region's own speed only where it predicts the last three years better than the shared one.
- [x] **4 · Plants kept, plants run.** *Done 2026-12-24, with each region's own ratio and not 2.1; the result is in the [log](#session-log).* Hold firm plant at today's 2.1 GW for each GW of average use, met by hydro, nuclear, batteries and fossil. Report how many
  fossil plants that keeps and how many hours they run. *Done when:* no region is short, and the hours are printed. *Default:* it reports and does not change the mix.
- [x] **5 · Four pathways, side by side.** *Done 2026-12-24, and there are five; the result is in the [log](#session-log).* *Done when:* one command prints each pathway's mix, by region, in 2035, 2050 and 2100, beside its
  published relative. This is the electricity rule alone, seconds and not a full solve.

**Checkpoint A (Nathan):** which pathway is the baseline, and which piece deserves depth.

### Round 2: depth where round 1 shows it matters

- [ ] **6 · Long storage and power lines.** How the 2-hour to 12-hour curve bends with neighbours connected. *Done when:* the table has a second version with regions pooled.
  *Default:* the first table stays in use.
- [ ] **7 · Nuclear and small reactors.** Start, speed and ceiling by region, checked against the fastest years on record. *Default:* the IEA's Current Policies pace.
- [ ] **8 · New geothermal.** The fifth pathway. *Default:* none in the baseline.
- [ ] **9 · Plant ages from Global Energy Monitor.** *Done when:* retirements by region come from real start years. *Default:* the ages built from Ember's yearly capacity.
- [ ] **10 · The hardest hours.** Replace today's plant per unit of use (task 4) with what the hardest hours need, starting with the USA. *Default:* today's ratio.

- [x] **14 · What a new plant really replaces.** *First version done 2026-12-24, as a report; whether the tapes use it is for Nathan ([top](#for-nathan-checkpoint-a-one-choice)). The result is in the [log](#session-log).* Raised by Nathan, 2026-12-23. A tape that builds power replaces one TWh of fossil power with each TWh it makes
  (plan 03, task 36). In life it depends on *when* the plant runs and on what is already there. Nuclear runs day and night, all year, so it replaces fossil
  power at night and in winter too. Solar comes at midday and in summer: the first of it replaces fossil power, and later, on a grid already full of
  solar, more of it is thrown away or pushes out other clean power. Hydro and batteries can choose their hours. So the answer differs by technology, season and region,
  and changes as the mix does. *First version:* one factor for each technology and region, in a table, falling as solar and wind's share rises, read from the same hourly model as
  task 1. *Later:* by season, and by hour (task 10). *Done when:* each factor has a source or a stated reason, and the build tapes are printed with
  and without it. *Default:* 1.0 for every technology, which leans high for solar and wind on a grid that already has a lot of them.

**Checkpoint B:** is any region still hard to defend?

### Round 3: into the walk

- [ ] **11 · Storage in the table.** Batteries have to be bought and made; EXIOBASE has no product for them. *Done when:* a kWh from solar and wind carries its storage. *Default:* the
  electrical machinery product as a stand-in.
- [ ] **12 · Full runs and the sensitivity report.** All pathways through the walk to CO₂, with 2050 and 2100 beside Medium.
- [ ] **13 · Close.** Move decisions to `assumptions.md` and open questions to the backlog.

## Questions, and what we do meanwhile

| | Question | Default | If the answer is different | To undo |
|---|---|---|---|---|
| 1 | **For Nathan, at checkpoint A.** Should the baseline follow frozen policy strictly (31% fossil in 2050), or keep solar and wind climbing as they have been (24% since task 3)? Set out at the [top](#for-nathan-checkpoint-a-one-choice). | Keep them climbing, as decided 2026-11-15 | 7 points of fossil power in 2050. The 60% and 75% runs, 11 points apart, differ by 3.9 Gt of world CO₂ | Easy: one row |
| 2 | How is the atlas data used, when its code repository states no licence? | **Settled by the rule we have** (`AGENTS.md`, sources, rule 2), 2026-12-23: treat it as not open. The download and the table made from it stay out of git, as the OECD's growth file does. The repo carries a stand-in: the world's average, six rounded figures of our own arithmetic. (Ember's own report prints only one of them, 90% at about 12 hours, so it could not serve alone, as first written here) | If Ember adds a licence, the table can be committed | Easy |
| 3 | Does storage keep growing after 2050? No frozen-policy source says | Yes, slowly: 4 hours in 2100, our own assumption | Each doubling of hours is worth about 4 to 6 points | Easy |
| 4 | May a region's dials differ because it has cheap gas? | Yes, through its own record, not by hand | One speed for all, as now | Easy |
| 5 | Who fills in Global Energy Monitor's form? | Nobody yet; Ember's capacity stands in | Real ages, mostly for China, India and the USA | Easy |

## What this leaves out, on purpose

- **Prices.** Nothing here chooses the cheapest plant. Costs inform a dial and do not turn it.
- **An hourly model of every grid.** We borrow one's results. Building one is another project.
- **Carbon capture on power plants.** The IEA has almost none under Current Policies in 2050 (12 GW).
- **Fusion.** It has its own rows and stays as it is.
- **Demand that moves to suit the sun**, such as cars charging at midday. It would lift the share with no batteries. Leans high for fossil.
- **Dry years and a changing climate**, for hydro.

## Not verified

- The IEA's text has solar and wind at 35% of electricity in 2035 under Current Policies; its own table works out at 32%. We could not reconcile them.
- Battery hours in 2050 take the IEA's GW and assume 3 hours each, its figure for 2035. That GW is from Annex A, which is not open, so the row
  goes in as our own assumption with the IEA cited beside it. The IEA's other 2026 book counts fewer GW.
- Plan 03's R27 put the IEA's Current Policies at about 55% solar and wind in 2050, an estimate from the 2025 edition. The 2026 edition gives 44%.
  R27's figures for Medium, Way and the EIA were not checked again.
- Sepulveda et al. 2021 was read in the abstract only. Nuclear's fastest years are not read at a source.
- A 2026 edition of the IAEA's nuclear outlook, to 2060, is reported in the press and was not found.

Citations are in [References](../references.md#power-pathways-plan-04). The fuller research note, R38, is kept locally.

## Session log

*2026-12-23, first working session.*

**Task 1, done.** The constant is gone. Solar and wind head for what the year's batteries let them supply, in each region
(`jobs/prepare_usable_solar_wind.py`, `electricity_forward.usable_share`). A table of 0.75 everywhere gives the old numbers to the last digit. `just power-pathways` prints
every region's mix in a second, so a rule can be looked at before a walk. World ceilings: 72% in 2035, 74% in 2050 (the plan said 75), 79% in 2100.

| Fossil share of electricity in 2050 | Before | Task 1 | IEA, Current Policies | IEA, Stated Policies |
|---|---|---|---|---|
| Africa and Middle East | 44% | 44% | 59% | 48% |
| South East Asia and Pacific Ocean | 32% | 34% | 51% | 42% |
| South Asia | 31% | 32% | 29% | 24% |
| Mainland East Asia | 26% | 27% | 24% | 15% |
| USA and Canada | 23% | 22% | 35% | 26% |
| Latin America and the Caribbean | 19% | 20% | 15% | 8% |
| Europe and Central Asia | 20% | 20% | 21% | 16% |
| World | 28% | 29% | 31% | 23% |

**A correction to finding 2.** Its column "The walk" was read from the input-output table, which books Europe's heat-and-power plants under heat and so shows
11% there. The rule itself, which is what the IEA's figures should be set beside, always had 20%, a point from Current Policies. So **three** regions
are 13 to 17 points under Current Policies and not four: USA and Canada, South East Asia and Pacific, Africa and the Middle East.
Storage does not explain them, as finding 2 said.

**What it cost.** The fast case no longer reaches 90% by 2050: with 4 hours of battery it is 79%. That is the honest reading of the table.
Way et al.'s 90% needs more storage than any case here has.

**Task 2, done.** Hydro, bioenergy and geothermal each go on at their region's own pace of the last ten years, and add a little less each year
(`electricity_forward.steady_clean_twh`). New nuclear is shared half by where plants are and half by where the need grows (`nuclear_twh`).
World fossil power in 2050 goes from 29% to 28%.

| World, TWh in 2050 | Before | Now | IEA, Current Policies | Why it still differs |
|---|---|---|---|---|
| Hydro | 4,667 | 5,616 | 6,392 | The pace halves every 25 years, our placeholder. North America and Latin America have hardly added any in ten years |
| Nuclear | 5,504 | 5,504 | about 6,100 | "More than doubles" is read as 2.0, the least it says |
| Bioenergy | 651 | 1,065 | 1,452 | USA and Canada's has shrunk, so it stays level |
| Geothermal | 91 | 132 | 415 | The IEA counts on the new, deep kind. That is task 8 |
| Together | 10,900 | 12,300 | 14,400 | The gap was about 3,450 and is about 2,050 |

So 1,400 TWh of the gap is closed and the rest has a reason.

| Nuclear, TWh in 2050 | By need (before) | Now | IEA, Current Policies, nearest areas |
|---|---|---|---|
| USA and Canada | 1,019 | 1,379 | 1,859 (North America) |
| Europe and Central Asia | 1,203 | 1,547 | 1,399 |
| Mainland East Asia | 1,132 | 1,239 | 1,409 (China) |
| South Asia | 960 | 558 | 502 (India) |
| Africa and Middle East | 590 | 350 | 209 |
| South East Asia and Pacific Ocean | 357 | 273 | 335 |
| Latin America and the Caribbean | 243 | 158 | 63 |

*How the half was picked.* Four ways of sharing were set beside the IEA: by need, by existing plants, half and half, and the two multiplied. Half and half sat
nearest overall and is the easiest to explain. So the comparison is not an independent check of it.

*Does the pace predict?* Fitted on 2011–2020 and asked for 2021–2025, it halves the error for bioenergy (65 TWh against 120 for "no change"), ties for geothermal, and
is a little worse for hydro (342 against 301), because those years were dry and China built less. We keep it for hydro because no change for 75 years is the stranger claim.
Mainland East Asia's hydro reaches 2,670 TWh in 2100, nearly twice today's: the figure here most likely to be too high.

**Task 3, done, and not as the default had it.** The default was to give a region its own speed only where that beat the shared one. Testing it showed something better:
a region's own speed overshoots (in six of seven), the shared one undershoots (in all seven), and halfway between them beats both. Fitted on seven years and asked for the next three, from
five starting years, the mean miss is 1.35 points of share for the shared speed, 1.38 for the region's own and 0.76 for halfway. It holds with five or seven
years of record and with any of our ceilings; with ten years of record, a quarter of the way does as well.

| Region | Shared | Its own | Used | Fossil share in 2050: shared | own | used | IEA, Current Policies |
|---|---|---|---|---|---|---|---|
| Africa and Middle East | 0.12 | 0.21 | 0.17 | 46% | 25% | 32% | 59% |
| South East Asia and Pacific Ocean | 0.12 | 0.16 | 0.14 | 32% | 26% | 29% | 51% |
| South Asia | 0.12 | 0.16 | 0.14 | 34% | 28% | 30% | 29% |
| Mainland East Asia | 0.12 | 0.20 | 0.16 | 25% | 21% | 22% | 24% |
| USA and Canada | 0.12 | 0.14 | 0.13 | 21% | 19% | 20% | 35% |
| Latin America and the Caribbean | 0.12 | 0.24 | 0.18 | 21% | 19% | 19% | 15% |
| Europe and Central Asia | 0.12 | 0.13 | 0.13 | 18% | 17% | 17% | 21% |
| World | | | | 28% | 22% | 24% | 31% |

*What it does not do.* Finding 2 hoped a pace for each region would explain the three regions where the IEA has far more fossil power. **It does the opposite**: every region's record is
faster than the shared speed, so the gap widens, most of all in Africa and the Middle East (32% against 59%). The IEA expects those regions to slow down, for cheap gas
and policy, and nothing in their record shows it yet. A three-year test cannot say who is right about 2050.

*In its favour:* solar and wind reach 35% of the world's electricity in 2035, where the IEA's text puts Current Policies. With the one speed it was 31%, below what 0.12 was chosen to give.

*2026-12-24.*

**Task 4, done.** `just power-pathways` now also prints how many fossil plants each region keeps and how much they run (`jobs/firm_power.py`). It reports and changes nothing.

*Not 2.1.* That figure set the IEA's plant against the IEA's demand. On Ember's figures the world has 1.77 GW of firm plant for each GW of average use, and
the regions 1.58 (Mainland East Asia) to 2.15 (Latin America). Each region keeps its own.

| World | 2025 | 2035 | 2050 | 2100 |
|---|---|---|---|---|
| Fossil plants the walk has, for what they make, GW | 4,600 | 4,500 | 3,500 | 3,600 |
| Fossil plants to keep, if batteries count in full, GW | 4,600 | 5,100 | 5,100 | 4,600 |
| Fossil plants to keep, if batteries do not count, GW | 4,600 | 6,000 | 7,900 | 14,200 |
| Share of the year they run | 45% | 32 to 37% | 18 to 28% | 11 to 35% |

*What it says.* In 2050 the world makes a third less fossil power than today and still needs more fossil plants standing. The IEA's Current Policies have 5,700 GW in 2050, inside our range. So
the walk is 1,600 to 4,400 GW short of backup plant that year: it counts what those plants burn (almost nothing) and not that somebody has to build and keep them. Six of the seven
regions are short; Mainland East Asia is not, if batteries count. By 2100 the answer depends almost wholly on what a battery is worth in a still winter week, which is task 10.

**Task 5, done. Round 1 is complete.** The pathways are rows in `data/baseline/power_pathways.csv`, each a setting of the same dials, and `just power-pathways` prints them
beside their published relatives, by region.

| World, 2050 | Solar and wind | Nuclear | Fossil | Published relative |
|---|---|---|---|---|
| **Keeps climbing** (the walk's) | 52% | 11% | 24% | IEA Stated Policies: 50% and 23% fossil |
| **Frozen policy** | 45% | 11% | 32% | IEA Current Policies: 44% and 31% |
| **Fast storage** | 57% | 11% | 20% | Way et al. 2022, fast transition: 90% and none |
| **Nuclear-heavy** | 49% | 15% | 23% | IAEA high case, for nuclear only |
| **Gas stays** | 38% | 11% | 38% | US EIA reference case: 42% fossil |

*Why five.* The plan had the baseline as "frozen policy". Task 3's pace moved the baseline beside Stated Policies, so frozen policy became a pathway of its own. Its speed is the
low case that was in the ledger already (0.10 a year), not one fitted to the IEA. It came out a point from the IEA's world figures.

*More nuclear hardly lowers fossil power here.* It is 1.4 times as much nuclear for one point less fossil, because solar and wind take a share of what nuclear leaves: more nuclear leaves them less.
Real grids may do better, since nuclear runs when the sun does not. That is the same gap as task 14, and it leans against nuclear as a pathway. A nuclear *tape* is not
touched by it: that replaces fossil power one for one.

*Fast storage is not Way's fast path.* Theirs has solar and wind at 90% in 2050, which needs far more than the four hours of battery here.

**Task 14, a first version, as a report.** `jobs/prepare_plant_worth.py` reads the same hourly model as task 1. Put a plant that meets a tenth of the need beside the solar, wind and battery a place
already has, and see how much less fossil power it burns. World average, TWh of fossil power replaced for each TWh made:

| Hours of battery | Solar and wind at 0% | 20% | 40% | 60% | 70% | 80% |
|---|---|---|---|---|---|---|
| 0 | 1.00 | 0.93 | 0.81 | 0.58 | 0.45 | out of reach |
| 2 | 1.00 | 0.97 | 0.84 | 0.66 | 0.52 | 0.36 |
| 4 | 1.00 | 0.98 | 0.87 | 0.71 | 0.58 | 0.41 |
| 12 | 1.00 | 0.99 | 0.94 | 0.83 | 0.73 | 0.58 |

Shares are of what hydro, nuclear and other clean supply leave. *A second view agrees on the direction:* the Nuclear-heavy pathway made 2,060 TWh more nuclear power in 2050 and burnt about 640 TWh less
fossil, 0.3 for one, because there planners build less sun and wind.

`just plant-worth` solves the three power-station tapes both ways (figures at the [top](#for-nathan-checkpoint-a-one-choice)). *Not done:* by season and hour, and tapes that *add* a use of electricity, which
would lean the same way (some of the new power for cars would be sun and wind thrown away today).

**The new walk** (`f0b8d63131bb`), after tasks 1 to 5: 35.1 Gt in 2040, 33.3 in 2050 and 29.3 in 2100, and 2,547 Gt from 2024 to 2100. Before, 36.3, 34.4, 31.2 and 2,627. *Medium* has 33.9, 32.9 and 2,646.
2023 is unchanged, 4.6% under the record.

**The game opens in 2040** (Nathan). `just export-tapes` writes that table; the 2050 one is `just export-tapes 2050`.


*2026-12-23.* Plan written with one session of research. It set out to replace a guess and found that the guess has a cause (finding 1), and that the
regional error lies somewhere else (finding 2). That is why task 3 sits in round 1. No code changed.

*2026-12-23, later the same day.* Task 14 added from Nathan's point that a TWh is not always worth a TWh: it matters when a plant runs. It sits in round 2
because it needs task 1's table first, and is numbered last so that no other task's number moves.
