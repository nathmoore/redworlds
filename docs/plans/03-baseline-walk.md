# 03 — The baseline walk: 2011 → 2025 → 2050 → 2100

**Status: OPEN** (opened 2026-11-11).

The design this plan builds is in [`../design/baseline_walk.md`](../design/baseline_walk.md):
the method, the steps, the inputs and their sources. This file holds the build order, the
results so far and the decisions still to make.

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

---

## Resume here — handoff, 2026-11-13 (third session)

Built this session: technology cards, wind and solar recipes (A5), the heat-and-power
finding and the change-ratio electricity mix that resolves it for the walk (A4), the walk's
skeleton (A6), a temporary electricity-use step, and a sector check. Read
[`../design/how_we_predict_the_future.md`](../design/how_we_predict_the_future.md) first: it
lists what each built step reads and assumes, and has the results. The papers and reports
are held outside this repo by Nathan; ask him for the folder.

**The main finding.** The 2025 hindcast is 8.5 Gt (22%) over observed, down from 9.5. Power
now follows the record in six of seven regions. The gap is fuel burnt outside power
stations: about 5 Gt in industry (3.5 Gt in Mainland East Asia alone) and about 3 Gt in
transport, buildings and households. The cause is one assumption: the economy-size step
grows every product at the rate of GDP, and heavy industry, investment goods and transport
fuel did not grow at that rate. So the next step to build is not B3 as written. It is
**growth that differs by product** (new item B2b below), then B3 and B4.

Next, in this order:

1. **B2b Growth by kind of demand.** See the sprint list.
2. **Walk the steam product** in Europe and Central Asia (the open half of A4).
3. **B3, B4** as before, now with a sector check to measure each against.
4. **Nathan to confirm or change** the four items under *Built, for the designer to
   confirm*.

Not yet done: the *World Energy Outlook 2025* is unread; the fusion figures are from
summaries and unconfirmed; the tape table has not been re-exported since the re-spend rule
changed; costs of wind and solar after 2024 are not set; the version stamp is not yet
carried in the tape export; no ledger loader with a `status` column spans all input
tables (each table still has its own loader).

## Sprint plan

The build order, newest state first. Each numbered item is sized for one working session.
Tick items here as they land; findings go under the results sections below.

**Done**

- [x] **A1 Data preparation for electricity** (2026-11-11). `just prepare-electricity` turns
  Ember's country data into `data/baseline/electricity_generation.csv` (targets) and
  `electricity_observed.csv` (the check), through two committed concordances.
- [x] **A2 The electricity step** (2026-11-11). `engine/electricity.py`, conserving kWh, with
  a reliability test per technology and a stand-in rule. Tested on the pymrio test world.
- [x] **A3 First electricity-only hindcast** (2026-11-11). `just hindcast-electricity`.
- [x] **Reliability check across all products** (2026-11-12). `just diagnose-intensities`
  writes `data/baseline/intensity_outliers.csv`; findings in
  [design § Which regions can describe which products](../design/baseline_walk.md#which-regions-can-describe-which-products).
- [x] **B1 Economy size** (2026-11-11). `engine/economy.py` scales each region's final demand
  by its real GDP growth; `just prepare-economy` builds `data/baseline/economy.csv` from
  World Bank data; `just hindcast-walk` runs both built steps against observed CO₂.
- [x] **B2 Spending mix** (2026-11-12). `just prepare-spending` turns the supplement to
  [Bjelle et al. 2021](https://doi.org/10.1016/j.eneco.2021.105114) into `data/baseline/income_elasticities.csv` and a product
  concordance; `engine/spending.py` applies them as in [Cap et al. 2024](https://doi.org/10.1016/j.spc.2023.12.031) Eq. 1. The
  supplement held the elasticities themselves for all 49 regions, so they are used
  directly and the six region groups and projected shares were not needed.
- [x] **Elasticity-weighted re-spend for SWAP** (2026-11-12). `rebalance_economy` takes
  weights; the tape export passes the same elasticities. Backlog: "Rebalancing weighting
  scheme".
- [x] **Technology cards** (2026-11-13). `data/baseline/technology_cards.csv`: market
  status, and deployment today and in CPS, STEPS and NZE for 2035 and 2050, from sixteen
  of the seventeen technology dashboards of the IEA's *Energy Technology Perspectives
  2026* (CC BY 4.0), with solar and wind entered separately, and a row for fusion. 211
  rows, each with its page; 143 are figures printed in the report, 57 are read off charts
  and marked approximate, 11 are derived from printed figures. Recycling's dashboard is
  not transcribed. No step reads the table yet.
- [x] **A5 Wind and solar recipes** (2026-11-13). `engine/technology.py` (experience curve,
  fleet capital consumption, price), `engine.electricity.install_recipe`,
  `jobs/technology_recipes.py`, inputs in `technology_costs.csv` and
  `electricity_capacity.csv`. Stand-ins fall from a fifth of East Asia's 2025 generation
  to under 2% everywhere. Installed costs confirmed in IRENA's report (USD 691 and 1,041
  per kW in 2024; 5,283 and 2,324 in 2010). What it assumes:
  [`assumptions.md`](../design/assumptions.md), "The baseline walk: wind and solar recipes".
- [x] **A4 Region 3's heat-and-power plants** (2026-11-13). Confirmed by country on the
  49-region table; see *Results, third session*. The walk no longer imposes the observed
  mix: each source moves by its observed change
  (`engine.electricity.mix_from_change_ratios`). The steam product itself is still not
  walked (backlog: "Region 3's power sector").
- [x] **A6 The walk's skeleton** (2026-11-13). `jobs/walk_baseline.py`: `walk_to` applies
  any subset of the built steps in a fixed order, `just walk-baseline` caches the
  checkpoint years beside the 2011 world, and each snapshot carries a stamp made from the
  steps and the contents of every input table. The hindcast is its first caller. Not
  done: one ledger loader across all tables, and the stamp in the tape export.
- [x] **Sector check** (2026-11-13). `just hindcast-sectors`, with a committed
  product-to-sector concordance. The observed side is EDGAR's sector CO₂, which is
  CC BY-NC-ND and so is read from a local download only.

**Next, in order**

1. **B2b Growth by kind of demand.** The sector check says the economy-size step is where
   most of the gap is made. Two parts, each needing an open source first:
   - *Investment grows at its own rate.* Scale each region's gross fixed capital formation
     by observed investment, and consumption by observed consumption, in place of one GDP
     factor. The World Bank's national-accounts series (CC BY 4.0, the source already
     used) carry both in constant prices.
   - *Heavy materials by tonnes.* Steel and cement per unit of construction and investment,
     from production statistics (the US Geological Survey's are public domain; check
     coverage by country and year). This is design step 8's "steel and cement demand per
     head saturating", brought forward.
   Measure each against `just hindcast-sectors` before building the next.
2. **Walk the steam product.** Move its fuel use and emissions in Europe and Central Asia
   by the observed change in fossil generation, or split it by country at 49 regions.
3. **B3 Road transport and heating.** Data preparation for EV stock and heat pumps; apply
   `apply_swap`'s mechanism at baseline scale. The cards give the IEA's sales shares; the
   stock needs a fleet-turnover rule. Expect it to be small to 2025 and large after.
4. **B4 Industry, productivity and non-CO₂**, then the residual by sector. Closes
   Milestone B. EDGAR's methane and nitrous oxide series are CC BY 4.0 and can be an
   input; its CO₂ cannot.
5. **B5 Trade and where things are made.** Measure first: compare each region's import
   shares by product group in the 2011 table with EXIOBASE 3.8.2's 2019 table, and the
   regional split of output with observed value added by sector. If sourcing moved enough
   to matter, add step 13.
6. **C1 Forward population and GDP.** `just prepare-economy` gains the years after 2025.
   Population from the 2025-rebased SSP2 projections of KC (Zenodo, CC BY 4.0: countries,
   five-year steps to 2100; filter on its region-level column before summing). GDP needs a
   decision first: see *Open for the designer* 6. Read *What Medium changes in our inputs*
   below before starting.
7. **C2 The Medium comparison.** A small hand-entered table of Medium's headline figures
   with their sources (CO₂ per year at 2030, 2050 and 2100, the cumulative total,
   population, warming), and a report that sets the walk beside it. See
   [design § Tracking against CMIP7 Medium](../design/baseline_walk.md#tracking-against-cmip7-medium).
   Before entering anything, read the explorer's variable and region definitions.
8. **Forward costs for wind and solar**: Way et al. 2022's learning rates on a stated
   capacity path (the cards' CPS figures), replacing "held at 2024".
9. **C and D** as under *Milestones*.

A run of the hindcast takes about half a minute on a 16 GB machine at seven regions (ten to
thirty minutes on 8 GB). Parsing the full 49-region table takes about half a minute and
needs no solve for the checks done so far.

## Built, for the designer to confirm

Four things were built this session on a judgement that is Nathan's to make. Each is easy
to reverse.

1. **The electricity mix moves by change ratios, not to the observed shares.** This is the
   method the design names, and it fixes Europe. Its cost: the table's own 2011 mix is
   taken as the starting point even where it differs from the record for reasons other
   than heat-and-power plants (the table has more coal and less gas in USA and Canada than
   Ember does). `shift_all_regions(..., base_year=None)` gives the old behaviour.
2. **A temporary electricity-use step** set from observed generation. It explains nothing
   and has no forward version; it is there to keep the power sector honest while the steps
   that should produce electricity demand are unbuilt. Leave it out with
   `walk_to(..., steps=...)`.
3. **IRENA's figures are committed as a few hand-entered rows.** IRENA's terms allow free
   use with attribution but are not one of the four licences the test names. Decide
   whether the test should admit terms of this kind, or whether these rows should be
   reduced further.
4. **Rounded sector figures from EDGAR appear in the results** (percent changes by sector,
   and the model's excess in Gt). The CO₂ series is CC BY-NC-ND. The figures are cited
   facts about the record, not a reproduction of the data, but this is the kind of line
   Nathan asked to be consulted on.

## What Medium changes in our inputs

Naming the scenario CMIP7 *Medium* was more than a rename. Medium fixes a policy rule and
comes with updated SSP2 drivers, so each input the walk reads, and each demographic
quantity it plans to read, needs checking against it. This is that check, input by input.
Items marked *to confirm* were not verified this session.

| Input | Under "SSP2" as first planned | Under Medium | What to do |
|---|---|---|---|
| Population, by region | The 2013–2017 SSP2 projections, as used by the papers this walk follows (Cap et al. 2024 take theirs from KC and Lutz 2017) | The 2024 update, rebased to 2025: a later and higher peak, about 10.1 billion near 2080 | Use KC's 2025-rebased release (CC BY 4.0) in C1. Do not carry over any population-dependent figure from a pre-2024 SSP2 paper without rescaling it |
| GDP, by region | OECD projections of 2017 (Dellink et al.) | The SSP basic elements v3.2 (2025), which start from a lower post-pandemic base | No open source: *Open for the designer* 6. Whichever route is taken, it should be checked against v3.2's regional totals, which are citable |
| Income per head | GDP over population | The same, from the two rows above | Follows. It drives step 2, so the elasticity saturation rule matters more under a population that keeps growing to 2080 |
| Age structure | Planned for step 2, source not chosen | KC's release carries age, sex and education by country | Take age shares from the same release as population, so the two agree. Education is carried there too and has no use in the walk yet |
| Urban share | Chen et al. 2022 (CC BY), built on the older SSP populations | Not updated: v3.2 covers population and GDP only | Keep Chen et al.'s urban *shares* and apply them to the new population. Record the mismatch |
| Household size | No source | No source | Stays a stated assumption per region, from observed trends |
| Income distribution | Rao et al. 2019, on the older SSPs | *To confirm* whether an update exists | Not needed until a step uses it. Note the vintage when it is |
| Clean technology deployment | "SSP2 trends", unspecified | Policies in force in 2025, held; technology still improving | IEA Current Policies Scenario, lever by lever: `technology_cards.csv`. This was decided on 2026-11-12 and is now what the scenario itself says |
| After 2050 | Unspecified | Medium runs to 2100 and has an extension beyond; the IEA's scenarios stop at 2050 | A rule is needed for 2050–2100 that keeps policy frozen and lets learning continue. Not yet written: Milestone D |
| Emissions base year | The table's 2011 | Medium is tied to recent observed emissions (*to confirm* which year) | Compare the hindcast at that year as well as at 2025, so the walk and Medium start from the same place |
| Methane, nitrous oxide, land use, removals | Borrowed from an SSP2 run | Borrowed from Medium | Citable, not a ledger input. Step 10 can instead use EDGAR's non-CO₂ series (CC BY 4.0) for the hindcast |
| Regions for comparison | Five SSP regions | Five, nine or ten (*to confirm* for the Medium release) | A concordance to the seven game regions; compare at world level first |
| Comparison curve | SSP2-4.5 | Medium's marker run | C2. Drop SSP2-4.5 from any figure |

Three things follow that are not about data sources:

- **"Trends do not shift markedly from historical patterns" now has numbers behind it.**
  The hindcast measures the 2011–2025 trends the forward walk should continue: how fast
  electricity use per unit of output fell in rich regions, how fast it rose in East Asia,
  how far investment and heavy materials lagged GDP. Under Medium those measured rates,
  region by region, are the default for the future, with a stated rule for when a trend
  saturates.
- **A frozen-policy world still changes.** Medium holds policy, not technology or people.
  Fleet turnover, learning curves and ageing all continue. A ledger row that stops a
  trend in 2025 because "policy is frozen" is wrong; one that accelerates it because of a
  pledge is a departure from Medium.
- **Demographics do more work than before.** With population peaking around 2080 and not
  2070, and growth concentrated in Africa and South Asia, the regions where the walk fits
  best today (growth explains most of the change) are the ones that grow most. The steps
  that matter there are the ones that describe a region industrialising, which is what
  the sector check shows the walk cannot yet do for East Asia.

## Milestone A results

*The first version of the electricity step, which imposed the observed mix. Kept as the
record; the current step and its results are under "Results, third session".*

First run, 2026-11-11: every region's electricity mix walked from the 2011 table to the
observed mix of each year, everything else held at 2011.

| Region | Model 2011 | Model 2025 | Change | Observed 2011 | Observed 2025 | Change | Stand-in 2025 |
|---|---|---|---|---|---|---|---|
| Europe and Central Asia | 369 | 262 | −29% | 405 | 284 | −30% | 9% |
| USA and Canada | 465 | 318 | −32% | 504 | 360 | −29% | 0% |
| Mainland East Asia | 723 | 532 | −26% | 725 | 525 | −28% | 22% |
| South East Asia and Pacific | 529 | 499 | −6% | 572 | 542 | −5% | 11% |
| South Asia | 798 | 772 | −3% | 722 | 671 | −7% | 11% |
| Latin America and Caribbean | 266 | 215 | −19% | 292 | 249 | −15% | 13% |
| Africa and Middle East | 626 | 535 | −15% | 648 | 592 | −9% | 4% |

Grams per kWh. Model: direct CO₂ from the table. Observed: Ember's lifecycle CO₂e.

What it shows:

- **The step works.** The modelled fall in carbon intensity follows the observed fall in the
  four largest regions to within three percentage points.
- **The level sits about 8% under Ember's** in most regions, which is the expected gap
  between direct CO₂ and lifecycle CO₂e. South Asia is the exception, 10–15% above: the
  table's coal there emits 1,067 g per kWh.
- **The 2011 table does not hold Ember's 2011 mix.** Left as it stands, the table's Europe
  generates at 274 g per kWh, not 369, and supplies 3,337 TWh against 5,074 observed. The
  rest is under *Steam and hot water supply services* (item A4). World-wide the table's
  electricity products supply 18,940 TWh against 22,036 observed.
- **Mix change alone is worth about 7% of world CO₂.** With 2011 demand, world CO₂ falls from
  32.9 Gt on the 2011 mix to 30.5 Gt on the 2025 mix.
- **Stand-ins are not a detail.** They cover a fifth of East Asia's generation by 2025 (A5).

## Results, third session: recipes, change ratios and electricity use

Run 2026-11-13. World CO₂ in Gt, each column adding one step.

| Year | Economy size | + spending mix | + electricity mix | + electricity use | Observed | Over observed |
|---|---|---|---|---|---|---|
| 2011 (table as it stands) | 32.5 | 32.5 | 32.5 | 32.5 | 34.5 | −6% |
| 2015 | 37.63 | 37.62 | 36.9 | 36.4 | 35.5 | +3% |
| 2019 | 43.45 | 43.41 | 41.5 | 41.0 | 37.1 | +11% |
| 2025 | 51.95 | 51.88 | 47.6 | 47.5 | 39.0 | +22% |

By region for 2025, over observed: Africa and Middle East +1%, South Asia +10%, South East
Asia and Pacific +13%, Latin America +18%, USA and Canada +19%, Mainland East Asia +38%,
Europe and Central Asia +44% (it was +57%).

**Heat-and-power plants, by country.** Electricity the table's twelve electricity products
supply in 2011, against Ember's observed generation, on the 49-region table:

| | Table, TWh | Observed, TWh | Shown | CO₂ in electricity products, Mt | CO₂ in the steam product, Mt |
|---|---|---|---|---|---|
| Russia | 377 | 1,055 | 36% | 21 | 437 |
| Poland | 13 | 163 | 8% | 9 | 121 |
| Germany | 370 | 605 | 61% | 176 | 32 |
| Netherlands | 54 | 113 | 48% | 25 | 12 |
| Italy | 193 | 298 | 65% | 77 | 1 |
| China | 4,656 | 4,702 | 99% | 3,554 | 381 |
| United States | 3,951 | 4,089 | 97% | 2,058 | 104 |

- Seventeen of the 49 regions show under 70% of their observed generation; together they
  are short by about 1,600 TWh and hold 674 Mt in the steam product.
- The steam product's largest buyers worldwide are the electricity distribution and
  transmission services. The generation is there; it is filed under another name.
- Not every shortfall is heat-and-power. Germany's and Italy's steam products are small,
  so their missing generation is somewhere else in the table, or absent. China's large
  steam product is district heat beside a complete electricity sector.

**Electricity use per unit of output, 2025 against 2011** (the factor the temporary step
applies): Europe and Central Asia 0.78, USA and Canada 0.78, South Asia 0.95, South East
Asia and Pacific 0.97, Latin America 1.02, Mainland East Asia 1.08, Africa and Middle East
1.08.

**By sector, 2011 to 2024.** From `just hindcast-sectors`; the record is EDGAR 2025.

| Sector | Model | Record | Model above its observed change |
|---|---|---|---|
| Power and heat | +26% | +18% | 0.6 Gt |
| Industry | +62% | +8% | 4.9 Gt |
| Transport, buildings and households' own fuel | +43% | +11% | 2.8 Gt |
| Fuel supply | +48% | +16% | 1.0 Gt |

Mainland East Asia's industry is 3.5 Gt of the 4.9. Power and heat in Europe and Central
Asia is 0.4 Gt of the 0.6.

## Results with three steps: economy size, spending mix, electricity (second session)

*Superseded by the section above; kept as the record of the first version of the
electricity step.*


Run 2026-11-12. World CO₂ in Gt, each column adding one step; observed is the Global Carbon
Budget's fossil and industrial series.

| Year | Economy size | + spending mix | + electricity mix | Observed | Over observed |
|---|---|---|---|---|---|
| 2011 (table as it stands) | 32.5 | 32.5 | 32.5 | 34.5 | −6% |
| 2015 | 37.63 | 37.62 | 37.4 | 35.5 | +5% |
| 2019 | 43.45 | 43.41 | 42.1 | 37.1 | +14% |
| 2025 | 51.95 | 51.88 | 48.5 | 39.0 | +24% |

What it shows:

- **The starting point is close.** The 2011 table is 6% under observed world CO₂, and each
  region is within 7%.
- **"The 2011 world, bigger" overshoots by a third.** Growth alone gives 52 Gt for 2025.
- **The spending mix barely moves the total**: 0.07 Gt in 2025. On households' own
  supply-chain footprint it is −1.4% in South Asia, −0.5% in USA and Canada, −0.2% in
  Mainland East Asia and Europe. This agrees with [Bjelle et al. 2021](https://doi.org/10.1016/j.eneco.2021.105114), and has a plain
  cause: every fuel and all electricity sit in one consumption category whose income
  elasticity is close to one.
- **The electricity mix closes about a quarter of the gap** (3.4 of 13 Gt).
- **The remaining 9.5 Gt is what the unbuilt steps must explain**: efficiency and
  productivity, industry, electrification of transport and heat. That is the same ordering
  [Cap et al. 2024](https://doi.org/10.1016/j.spc.2023.12.031) found, where productivity was the largest brake.
- **By region for 2025:** Africa and Middle East lands on observed; South Asia and South
  East Asia are 14–15% over; Latin America 20%, USA and Canada 30%, Mainland East Asia 35%,
  Europe and Central Asia 57%.
- **Europe moves the wrong way under the electricity step** (8.34 Gt before it, 8.35 after,
  and higher with it in 2015 and 2019). Imposing the observed mix raises its emissions
  because the table books its heat-and-power plants outside electricity (sprint item A4).
  Until that is resolved, Europe's electricity result should not be read.

Regional observed figures are territorial and exclude international aviation and shipping;
the model's regional figures include what each region's carriers emit.

## Decided

- **The baseline scenario is CMIP7 *Medium*** (Nathan, 2026-11-13). Until now the walk named
  SSP2 as its storyline and compared itself with SSP2-4.5 and other SSP2 runs. The CMIP7
  scenario set (Van Vuuren et al. 2026) replaced that framework in 2026. Its *Medium* is
  what this plan was already building: SSP2's population and economy, and only the climate
  policy already in force, which is the Current Policies rule decided on 2026-11-12. So the
  walk's assumptions do not change. What changes is the name, the comparison curve, and
  the population and GDP sources, which move to the 2024/25 SSP update. The rationale is in
  [design § The scenario](../design/how_we_predict_the_future.md#the-scenario-current-policies-carried-forward)
  and [`assumptions.md`](../design/assumptions.md). References to "the SSP2 walk" in the
  current docs and code were renamed the same day; closed plans 01 and 02 and ticked
  backlog items keep the old wording as history.
- **Technologies are described by maturity curves, not one vintage** (Nathan, 2026-11-11).
  Cost and performance by build year, with a learning curve forward and a range for
  technologies with no track record. See
  [design § Technology maturity](../design/baseline_walk.md#technology-maturity). This settles the vintage
  question raised under sprint item A5: the fleet in each snapshot is a mix of build years.
- **The baseline reaches 2100, so unproven technologies get a central path** (Nathan,
  2026-11-12): an invented recipe, a first year and a deployment path with a range, all
  marked as assumptions. See [design § Technology maturity](../design/baseline_walk.md#technology-maturity).
- **IEA and MacKay are read side by side** (Nathan, 2026-11-12). The IEA's outlook is that of
  building and swapping; MacKay's physical arithmetic is the check that keeps it from
  becoming the frame. See [design § Reference scenarios](../design/baseline_walk.md#reference-scenarios).
- **Baseline technology growth follows the IEA's Current Policies Scenario unless a ledger
  row states an exception and its reason** (Nathan, 2026-11-12). *Energy Technology
  Perspectives 2026* also sets which technologies the walk treats explicitly.
- **Bjelle et al. 2021's data is used for spending shares and for rebound** (Nathan,
  2026-11-12): the paper and its supplement are CC BY 4.0, so derived tables are committed
  with attribution. Built the same day; the case for and against using it for rebound is in
  [design § Rebound](../design/how_we_predict_the_future.md#rebound-where-re-spent-money-goes).
- **The IEA's scenarios are the reference set** (Nathan, 2026-11-12). Baseline levers are read
  against Current Policies and Stated Policies; tapes are measured against Net Zero
  Emissions by 2050. Technologies are described in the style of the IEA's technology
  dashboards. SSP2 stays the storyline for the walk's own assumptions. See
  [design § Reference scenarios](../design/baseline_walk.md#reference-scenarios).
- **Physical-to-money conversion is a designed, stated input** (Nathan, 2026-11-11), shared
  by the walk and the tapes and free to differ by tape and year. See
  [design § Prices are an input](../design/baseline_walk.md#prices-are-an-input).
- **SSP2 is the storyline, not a dataset** (Nathan, 2026-11-11). Each lever is set on
  evidence in the spirit of SSP2: trends do not shift markedly from historical patterns
  ([O'Neill et al. 2017](https://doi.org/10.1016/j.gloenvcha.2015.01.004); [Riahi et al. 2017](https://doi.org/10.1016/j.gloenvcha.2016.05.009) — quote the paragraph when this plan opens).
  Published SSP2 series are the comparison. No milestone waits on a scenario dataset.

## Open for the designer

1. Electricity built from demand and supply with fossil filling the gap
   ([design § Electricity](../design/baseline_walk.md#electricity)).
2. Data centres: IEA base case in the baseline; its high case, and a run-on to 2050, as
   sensitivities.
3. Walk the seven game regions (minutes per snapshot), with electricity computed from country
   data before aggregating; the alternative is all 49 EXIOBASE regions.
   *Proposed 2026-11-13 (Nathan), not decided:* make the resolution a switch. Seven regions
   for building and testing; all 49 for the walks that are published; the 2050 world
   aggregated to seven for the game. What this needs: input ledgers kept at EXIOBASE-region
   level and aggregated on load, steps that take whatever region list the table has, and
   first a one-off comparison of the economy-size step at 7 and at 49 to see how much the
   answer moves. All 200 products are already kept, so only regions are in question.
4. The pass mark proposed under [Checking the walk](../design/baseline_walk.md#checking-the-walk).
5. Whether the game wants the urban and rural households.
6. **An open source for GDP after 2025.** The SSP2 GDP projections (OECD, in the SSP basic
   elements v3.2) are under a licence that forbids reproducing a substantial portion, so
   they cannot be a committed input. Options: (a) cite regional growth rates from the
   published papers and enter them by hand as ledger rows, a few numbers per region;
   (b) build GDP from the open population projections and a stated income-per-head path
   per region, checked against the published totals; (c) ask IIASA for permission.
   (a) is the least work and stays within the licence if the rows are few.

## Milestones

A can start now; each later one builds on the one before.

- **A. Electricity-only hindcast** — done: recipes, change ratios and the skeleton are built.
- **B. Full hindcast to 2025.** Steps 1–10 and 12 on observed values; residual by sector.
- **C. To 2050.** Levers set under CMIP7 *Medium*; step 11 and its sensitivity. Replaces
  the constants in `engine/intensity.py` and re-bases every tape.
- **D. 2050 to 2100.** Open question: tapes re-solved at later snapshots, or scaled along the
  baseline's intensity path.

## To verify

- The Global Carbon Budget's own data terms. Its fossil CO₂ series (38.6 Gt for 2024, 39.0 Gt
  projected for 2025, as distributed by Our World in Data) is used as a check and not
  committed until they are confirmed.
- Which countries EXIOBASE puts in each rest-of-world block. `country_to_exiobase.csv` assigns
  them by continent, which is an assumption.
- Whether the US Geological Survey's steel and cement production statistics cover enough
  countries and years for B2b, and the terms of the World Bank's capital-formation series.
- The three items marked *to confirm* under *What Medium changes in our inputs*.
- Every licence marked **?**. IRENA's and EDGAR's were read on 2026-11-13 and are recorded
  in [design § Sources](../design/baseline_walk.md#sources). Two were tried the same day and not found: the UN's terms for
  *World Population Prospects 2024*, and the Global Carbon Budget's (neither site's pages
  stated them where looked).
- ~~The release name and licence of the IIASA SSP basic-drivers update.~~ Checked
  2026-11-13: "SSP basic elements v3.2", May 2025, GDP and population only (urbanisation
  not yet updated). IIASA's adapted licence: citable, not a ledger input. Recorded in
  [design § Sources](../design/baseline_walk.md#sources).
- Whether the ScenarioMIP explorer's variable list includes electricity by source and
  final energy for Medium, and which regions it uses.
- The 2100 temperature the walk should be compared with on a CO₂-only basis.
