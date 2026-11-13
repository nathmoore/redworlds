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

## Resume here — handoff, 2026-11-14 (fourth session: the wide survey)

This session was research and planning only. It surveyed what the walk needs to reach 2100
and replaced the queue with one task list. **Start at task 1 of [The task list](#the-task-list).**
The survey was cut short twice by a usage limit, so about half of it is done; what is
missing is listed as small research chunks under [Research chunks](#research-chunks), each
attached to the task that needs it. Nothing is blocked outright. The four things closest to
blocked are under [Blocked, or close to it](#blocked-or-close-to-it).

### Session entry, 2026-11-14

**Set out to do.** One wide look across all thirteen steps: for every variable, the source
for 2011–2025, the source for 2025–2050 under CMIP7 *Medium* and the IEA's Current
Policies Scenario (CPS), a rule for 2050–2100, and a rough size in CO₂. Then re-order the
work so depth goes where the 2050 and 2100 result is decided, with a rough walk to 2100 as
the first milestone.

**How it went.** Seven research agents were started in parallel, one per group of steps.
All seven stopped on a usage limit within minutes, were resumed, and stopped again. Six
left partial notes; the one on economy and demographics left only its downloads. The read
of the *World Energy Outlook 2025* got furthest (chapters 1–5 and 8). The lesson is in
[Research chunks](#research-chunks): research is now cut into single questions, run one or
two at a time, on the cheapest model that can do each.

**Found.** In order of how much each changes the plan:

1. **Medium is flat after 2050, and its headline figures in our docs mixed two bases.**
   Medium's fossil and industrial CO₂ (the marker run, harmonised) is 40.0 Gt in 2025,
   33.9 Gt in 2050 and 32.9 Gt in 2100; 2,646 Gt cumulative for 2024–2100. The "about 34 Gt
   in 2100" and "about 2,800 Gt" we quoted are net CO₂ including land use. All of the
   decline is before 2050. From 2050 to 2100 income per head grows 1.6% a year and is
   cancelled by energy per unit of GDP falling 1.0% a year and CO₂ per unit of energy
   falling 0.7% a year; both rates are half what they are before 2050. (Marker workbook
   v0.2 and the scenario database, IIASA licence: cited, not copied. The rates are this
   session's arithmetic on world figures.) So the 2050–2100 half of the walk is mostly a
   question of two rates and where growth happens, and the default rule for an intensity
   lever after 2050 is "half the 2025–2050 rate".
2. **CPS and Medium do not agree to 2050.** CPS holds energy CO₂ at about 39 Gt through
   2050 (WEO 2025, §3.2.2). Medium's marker falls to 33.9 Gt, and the seven models that ran
   Medium span 29 to 38 Gt in 2050. A walk built lever by lever from CPS should land at the
   top of Medium's range. That is a finding to report, not a gap to tune away
   ([Open questions](#open-questions-with-defaults), Q4).
3. **Growth is worth about +36 Gt by 2050 and the intensity levers about −35 Gt.** World
   GDP grows 2.6% a year from 2024 to 2050 (WEO 2025, Table 2.2), a factor of 1.95. A table
   scaled with GDP gives about 75 Gt. CPS gives 39. Of the difference, cleaner electricity
   is the largest single lever (about −15 Gt), then industry (about −7 Gt, most of it steel,
   cement and chemicals growing slower than GDP), then road transport (about −3.6 Gt) and
   buildings (about −1.5 Gt). The sizes are in the inventory.
4. **Most of the brake is not the technologies the design names.** In CPS heat-pump sales
   stay flat to 2050, electric cars reach about 40% of sales in 2035 and no higher, and
   industry's falling energy intensity "stems mostly from" a shift to lighter industry
   (WEO 2025, §3.3). The gap between GDP and fuel use in transport and buildings is mostly
   efficiency and saturation: from 2010 to 2024 GDP grew 54%, road CO₂ 19%, and buildings'
   direct CO₂ fell 4%. So steps 6 and 7 are first a fuel-per-activity trend, and only then
   electric vehicles and heat pumps.
5. **GDP after 2025 has a likely open route.** The OECD's long-term scenarios (Economic
   Outlook 117) carry GDP at constant purchasing power parities, annual to 2100, for 48
   countries and seven world regions. The OECD says its data is CC BY 4.0 by default since
   July 2024; its site refused automated reading, so the licence line is not yet read. It
   is the OECD's own baseline, not SSP2: world GDP grows by a factor of 1.80 from 2025 to
   2050 against 1.91 in Medium's marker. The fallback is in hand: the regional growth
   rates printed in WEO 2025's Table 2.2 (report body, CC BY 4.0), entered by hand.
6. **An open sector record exists, so EDGAR's CO₂ can be dropped.** CEDS (to 2023), Climate
   TRACE (from 2015) and the Global Carbon Project's fossil CO₂ by country and fuel are all
   CC BY 4.0 on their Zenodo records, and the Global Carbon Budget 2026 is under ICOS's
   CC BY 4.0 licence. The sector check and the observed series can become committed inputs.
7. **The World Bank's constant-price investment series has no China.** The fixed capital
   formation and government consumption series in constant prices are complete for
   2011–2023 for countries holding 78% of world GDP; China is the missing fifth. The
   share-of-GDP versions are complete for 97%.
8. **Three things the design does not name are larger than some it does.** Cooling adds
   almost 1,500 TWh of electricity by 2035 in CPS, against about 800 TWh for data centres.
   Aviation and shipping are small in 2050 and the fastest-growing source after it in
   Medium (1.3 Gt in 2025, 3.8 Gt in 2100). The loss of aerosol cooling adds more forcing
   by 2100 in Medium than methane and nitrous oxide together, so step 10 alone will not
   close the gap between a CO₂-only temperature and the published 2.8–2.9 °C.
9. **WEO 2026 launches on 19 November 2026.** Whether it keeps a Current Policies Scenario
   is not announced. Re-check before any CPS figure goes in the ledger (chunk R8).

**Changed in the plan.** The queue under *Sprint plan* is superseded by
[The task list](#the-task-list). *Open for the designer* is superseded by
[Open questions, with defaults](#open-questions-with-defaults). A
[Variable inventory](#variable-inventory) is added. Two rows of the comparison table in the
design doc were corrected, and its source register updated.

**Verified a second time.** Medium's yearly fossil and land-use CO₂ and the cumulative
totals were recomputed from the marker workbook after the agents stopped, and agree with
the figures here. The World Bank coverage figures were re-run from the downloaded series.

**Not verified.** Every licence below marked "read 2026-11-14" was read by a research
agent on the publisher's page, not a second time by the session that wrote this. Figures
from WEO 2025 were read from text, where tables can lose their layout; Tables 2.2 and B.1
need one check against the printed page (chunk R24).

## The task list

One list, taken from the top ([How a plan runs](README.md#how-a-plan-runs)). Ranked by how
much each task moves the 2050 and 2100 result, with the rough walk to 2100 first. "Needs"
names the research chunks to do before the task. Depth is the level a step is taken to:
**deep** (mechanism modelled from physical data), **medium** (a measured trend with a
stated rule), or **assumption** (one stated row, held or on a simple path).

### Milestone 1: a rough walk from 2011 to 2100

Every step present, most in crude or held form. Nothing here is tuned to Medium.

1. **Forward population and GDP, by country, to 2100.** Step 1; medium. `prepare-economy`
   gains rows after 2025 and keeps countries, aggregating to regions on load. *Done when*
   the economy table runs to 2100 with a status per row, and world GDP and population at
   2050 and 2100 are printed beside Medium's and WEO 2025's. Needs R1, R2. (Was C1.)
2. **Run the walk past 2025 with everything else held.** `walk_baseline` takes snapshot
   years to 2100; each step without a forward rule is held at its 2025 value by an explicit
   ledger row, including the temporary electricity-use step. *Done when*
   `just walk-baseline` writes 2030 to 2100 and the growth-only curve is in this plan.
   Expect about 75 Gt in 2050.
3. **The comparison table.** A small hand-entered table of Medium's and CPS's headline
   figures with sources, and a report that prints the walk beside them, with temperature
   on a CO₂-only basis. Medium. *Done when* the curve from task 2 is shown against
   Medium at 2030, 2050 and 2100 and CPS at 2035 and 2050. Needs R3. (Was C2.)
4. **Growth by kind of demand: investment, households, government.** Step 1; medium.
   The first half of the old B2b. Past: World Bank shares of GDP applied to real GDP,
   since the constant-price series lack China. Forward: a stated rule for the investment
   share as growth slows. *Done when* `just hindcast-sectors` shows Mainland East Asia's
   industry before and after, and the forward rule is one ledger row per region.
   Needs R5, R6.
5. **A crude intensity step, standing in for steps 4, 6, 7, 8 and 9.** One rate of fall in
   CO₂ per unit of output for each sector group and region: measured on 2011–2019 from an
   open sector record, tested on the years after, continued at CPS's rates to 2050 and at
   half that after. Status `placeholder`; it lands in emission rates only, so a later step
   replaces its share and nothing is counted twice. *Done when* the hindcast with it on is
   reported for the test years, and 2050 and 2100 exist with it. Needs R4, R17.
6. **Electricity forward, crude.** Step 5; medium for now. Each region's mix moves by
   change ratios toward CPS's fossil share (about 40% in 2035, 30% in 2050), with nuclear,
   wind and solar from the technology cards; after 2050 the rule from finding 1.
   Electricity use follows its measured trend per unit of output. *Done when* power-sector
   CO₂ in 2050 is printed beside CPS's (under 14 Gt) and Medium's (11 Gt). Needs R7, R8.
7. **Every remaining step as one stated row.** Steps 3, 9, 10, 11, 12 and 13 and the
   demographic inputs of step 2: a ledger row each, held or on a simple path (data centres
   on the IEA's base case to 2035, then a stated run-on). With it, the single ledger loader
   with a `status` column. *Done when* the ledger names all thirteen steps and the walk's
   stamp covers it. This meets success criterion 2 in rough form.
8. **Milestone report.** Leave one step out at 2050 and 2100; set the result beside Medium
   and CPS; update `how_we_predict_the_future.md` with the first curve to 2100. *Done when*
   the tasks below are re-ranked from the leave-one-out result and the re-ranking is
   recorded here.

### After the milestone: deepening, in provisional order

The order is from the survey's sizes and will be re-ranked by task 8.

9. **Steel and cement by tonnes.** Step 8; deep. The second half of the old B2b. Tonnes
   by country from the US Geological Survey; cement's process CO₂ from Andrew's dataset;
   forward on a saturation rule per head. *Done when* the sector check shows industry
   before and after and the rule is stated for 2050–2100. Needs R10, R11.
10. **Electricity from demand and supply.** Step 5; deep. Clean generation as an input,
    demand as a result, fossil filling the gap within what has not retired. *Done when* a
    change in demand moves fossil generation in the result and retirement follows a stated
    plant life. Needs R7, R9.
11. **Road transport.** Step 6; deep. Fuel per unit of travel first, then the electric
    share of the fleet from sales and turnover. *Done when* road CO₂ follows the record to
    2023 and CPS's sales shares give a 2050 fleet. Needs R12. (Was B3.)
12. **Buildings: fuel mix, floor area, cooling.** Step 7; medium. Heat pumps are one
    stated row, since CPS holds their sales flat. Cooling's electricity is added.
    *Done when* buildings' direct CO₂ follows the record and cooling appears in electricity
    demand. Needs R13. (Was B3.)
13. **Europe and Central Asia's steam product.** Medium. Small in the world total
    (0.4 Gt) and inside the region the game's tapes are set in. *Done when* power and heat
    in that region is within a few points of the record.
14. **Replace the constants in `engine/intensity.py` with the 2050 world** (issue #17) and
    re-export the tapes, with the stamp in the export. *Done when* no tape reads the two
    scalars. Gate: Q10. This meets success criterion 3.
15. **The sensitivity report.** Data centres (the IEA's cases and a run-on), the year
    fusion first works, and the learning rates of solar and wind, including their costs
    after 2024. Medium. *Done when* each lever's effect on world and regional CO₂ at 2050
    and 2100 is in one table. Needs R14, R15. This meets success criterion 4.
16. **A saturation rule for income elasticities.** Step 2; medium. *Done when* the step
    can be run past 2050 without a basket share leaving its plausible range. Needs R16.
17. **Aviation and shipping as their own step.** Step 9; medium. *Done when* both follow
    a stated activity and efficiency path to 2100.
18. **Industry energy and fuel switching by sector.** The rest of step 8; medium.
    Replaces the crude step for industry.
19. **General productivity, measured.** Step 4; medium. Replaces what is left of the
    crude step.
20. **Trade: measure, then state.** Step 13; assumption. Compare import shares in the
    2011 and 2019 tables. *Done when* the change is reported and the forward row says
    "held" or names a scenario. Needs R22. (Was B5.)
21. **Methane and nitrous oxide.** Step 10; assumption, then medium. No effect on CO₂.
    *Done when* the comparison with Medium can be made in CO₂-equivalent.
22. **Food and diet.** Step 3; assumption. Needed by the diet tapes more than by the
    baseline's CO₂. Needs R21.
23. **Demographic inputs to step 2** (age, household size, urban share). Assumption.
24. **Capital coefficients stored separately; the 2011 construction trough.** Step 12;
    medium.
25. **Compare the economy-size step at 7 and at 49 regions.** *Done when* the difference
    is reported and Q1 can be closed.
26. **2050 to 2100 for the tapes:** re-solved at later snapshots, or scaled along the
    baseline (Q14).

Carried over, small, to be done beside whichever task touches them: re-export the tape
table (not done since the re-spend rule changed); check `country_to_exiobase.csv` against
EXIOBASE's rest-of-world membership (R20). Medium's figures in
`how_we_predict_the_future.md` and the design doc were corrected in this session.

## Research chunks

The survey failed as seven large parallel tasks. From here research is cut small: **one
question, one short note, saved as it goes**, run one or two at a time just before the
task that needs it. Three levels of model, by what the chunk asks for:

- **Light**: open a page or a file and report what it says (a licence line, a list of
  countries, a table). The cheapest, fastest model.
- **Standard**: assemble a small dataset with a script, or read a long report for
  figures with page references.
- **Strong**: weigh the literature and propose a rule. The strongest model, or the main
  session.

Whatever the level, the session that writes the ledger row checks the figure it uses.
Notes on sources that are not openly licensed stay outside this repo.

| # | Question, and what done looks like | Level | For task |
|---|---|---|---|
| R1 | Read the OECD's terms of use and the licence on the Economic Outlook long-term scenarios (dataflow `DSD_EO_LTB@DF_EO_LTB`). Quote the line. List which EXIOBASE countries the file lacks | Light | 1 |
| R2 | Download KC's 2025-rebased SSP2 population file. Confirm the licence on the record; list countries, years, and whether age is included | Light | 1 |
| R3 | Read the country lists of Medium's ten-region set, and re-read the rates and sector figures quoted in finding 1 and in the inventory from the scenario database. (The marker workbook's yearly CO₂ and cumulative totals were confirmed on 2026-11-14) | Light | 3 |
| R4 | Download CEDS. List its sectors and countries, and write a mapping to the four sector groups of the sector check | Standard | 5 |
| R5 | Find an open constant-price series for China's fixed capital formation and government consumption, or confirm that shares of GDP are the route | Light | 4 |
| R6 | What happens to the investment share of GDP as an economy matures. Propose a forward rule per region with its support | Strong | 4 |
| R7 | The US Energy Information Administration's *International Energy Outlook 2023* (public domain): which tables, which regions, generation by source to 2050, and how it is downloaded | Light | 6, 10 |
| R8 | After 19 November 2026: does WEO 2026 keep a Current Policies Scenario, and which headline figures changed | Light | 6 |
| R9 | Global Energy Monitor's plant trackers: the licence line, the download terms, and whether commissioning and retirement years are fields | Light | 10 |
| R10 | Steel and cement per head: the saturation literature, and a rule for 2050–2100 | Strong | 9 |
| R11 | Assemble steel and cement tonnes by country for 2011–2023 from the Geological Survey's yearbooks (three editions each). Report coverage against EXIOBASE's countries | Standard | 9 |
| R12 | Road fuel by country: what detail the Energy Information Administration's international data has; a source for vehicle lifetimes; what the 2025 EV data file (CC BY 4.0) holds | Standard | 11 |
| R13 | Floor area per head and its saturation; how far warming cuts heating demand; open sources for each | Standard | 12 |
| R14 | Data centres after 2035, and cooling: a run-on rule with a range, from the IEA's *Energy and AI* and anything newer | Standard | 15 |
| R15 | Confirm the fusion figures in the IAEA's *World Fusion Outlook 2025* and the MIT report behind them, with page references. Small modular reactors in *ETP 2026* | Light | 15 |
| R16 | How income elasticities change at high income: a rule that can be applied past 2050 | Strong | 16 |
| R17 | Other frozen-policy pathways to 2100 (NGFS, Climate Action Tracker, UNEP) and their licences; do they support "half the rate after 2050" | Strong | 5 |
| R18 | What hindcast error comparable studies report over ten to fifteen years | Standard | Q2 |
| R19 | Licences still unread: UN *World Population Prospects 2024*, the AR6 scenario database, the IPCC emission factor database, Chen et al.'s data, the Energy Institute's review, the US EPA's non-CO₂ projections | Light | 7 |
| R20 | Which countries EXIOBASE puts in each rest-of-world block, against `country_to_exiobase.csv` | Light | 1 |
| R21 | How much of the food chain's emissions is fossil CO₂, by stage; open sources for diet by income to 2050 | Standard | 22 |
| R22 | How much world CO₂ changes when sourcing moves between regions; the licence of the OECD's inter-country tables | Light | 20 |
| R23 | Cap et al. 2024: the source behind each of its twelve steps, and the units of its productivity input | Standard | 19 |
| R24 | Check WEO 2025's Tables 2.2 and B.1 against the printed pages | Light | 1 |

## Open questions, with defaults

Work proceeds on the default. None of these blocks task 1. "Undo" is how hard it is to
change course later.

| # | Question | Default | If decided differently | Undo |
|---|---|---|---|---|
| Q1 | Seven regions or 49 | Seven, with inputs kept by country so 49 can be switched on | Published walks at 49: longer runs, and the reliability check must be redone at 49 | Easy while inputs stay by country |
| Q2 | The hindcast pass mark | As proposed in the design: in each major sector the residual is smaller than the effect of the tapes acting on it. For the crude step, fit on 2011–2019 and test on later years | A numeric mark (say within 10% by sector) would be simpler to check and stricter in small sectors | Easy |
| Q3 | GDP after 2025 | The OECD's long-term scenarios if R1 finds the licence open; otherwise WEO 2025's printed regional rates to 2050 and a stated rule after. Either is checked against Medium's citable totals | (b) population times a stated income path: more work, fully our own. (c) ask IIASA: slow, and exact SSP2. The OECD path is about 6% below Medium's world GDP in 2050 and about 18% below in 2100 | Easy: one input table |
| Q4 | CPS and Medium differ by about 5 Gt in 2050. Which do the levers follow | CPS, lever by lever, as decided on 2026-11-12. The difference from Medium's marker is reported and explained, and the walk is not tuned | Following Medium's marker lever by lever means a few of its figures entered by hand under a cite-only licence, and a baseline about 5 Gt lower in 2050 | Moderate: every lever's forward rows |
| Q5 | A crude intensity step fitted to the record (task 5) | Accept it as a `placeholder` for the first milestone. No tape reads a world that depends on it | Without it the rough walk overshoots 2050 by tens of Gt and says little | Easy: the step can be left out |
| Q6 | Sources that are free to use but not under one of the four named licences: IRENA, UNdata, FAOSTAT (CC BY 4.0 with added terms), CEPII's Etalab 2.0, the US EPA | Keep the test strict. US Government public-domain data passes; the rest are cited, a few figures by hand | Loosening would admit FAO food balances and UN energy statistics as committed tables | Loosening is easy. Tightening is not: the history is permanent |
| Q7 | Rounded figures derived from EDGAR's CO₂ and from WEO 2025's Annex A appear in this plan | Leave those already written as cited facts; from task 5 the sector check uses CEDS, and Annex A figures are kept to a handful, rounded | Removing them means restating the sizes from the report body only, which is coarser | Easy going forward; history stays |
| Q8 | The electricity mix moves by change ratios (built) | Keep | `base_year=None` restores the old behaviour | Easy |
| Q9 | The temporary electricity-use step | Held at its 2025 factor in the first milestone; replaced by task 10 | — | Easy |
| Q10 | When the 2050 world may replace the two scalars | When the pass mark is met in Europe and Central Asia's sectors and world CO₂ in 2050 is inside the range of the seven Medium runs (29 to 38 Gt) | Earlier: tapes rest on a rough world. Later: tapes stay on two scalars for longer | Moderate: every tape is re-based |
| Q11 | Electricity built from demand and supply, fossil filling the gap | Yes, at task 10; a share path until then | A fixed mix cannot show what data centres or electric cars do to the fossil exit | Moderate |
| Q12 | Data centres | The IEA's base case in the baseline; its high case and a run-on to 2050 as sensitivities | — | Easy |
| Q13 | Urban and rural households | Not built until the game asks | — | Easy |
| Q14 | Tapes after 2050 | Scaled along the baseline's intensity path. Medium's flat total after 2050 suggests the scaling is mild | Re-solving at each snapshot is exact and multiplies the export job | Moderate |
| Q15 | Africa and the Middle East are one game region and very different in every source | Keep the region; keep their inputs separate, by country | — | Easy |
| Q16 | Cooling is not one of the thirteen steps | Treat it inside step 7 (task 12) | A step of its own if the first milestone shows it matters | Easy |

## Blocked, or close to it

- **Regional electricity by source under CPS.** The report body prints world figures; the
  regional numbers are in charts and in Annex A (non-commercial). Stand-ins: the US EIA's
  2023 outlook (public domain, older), or world anchors shared out by region (R7).
- **Open energy use by sector and country.** The IEA's balances and efficiency indicators
  are paid; ODYSSEE and the UN's energy statistics are not open. CEDS and Climate TRACE
  give CO₂ by sector, which is enough for a CO₂-per-output trend and not for a fuel mix.
- **China's investment in constant prices** (R5).
- **The path from 2050 to 2100 in CPS.** WEO 2025 gives a 2100 temperature and no
  emissions rule after 2050. Medium supplies the rule instead (finding 1).

Not reached at all by the survey: household size, age and spending, income distribution,
food-waste shares, fossil plant efficiency, capital-cost splits beyond wind and solar,
grids and storage, the fusion figures, and the pass-mark literature.

## Variable inventory

One row per variable the walk needs. **CO₂ at 2050** is Gt a year, world: the variable on
its Medium or CPS path against the same variable held at its 2025 value; for an intensity
lever, against a table scaled with GDP (a factor of 1.95 from 2024; WEO 2025, Table 2.2).
Rows overlap and do not add up. Sizes marked *A* use a few rounded figures from WEO 2025's
Annex A (CC BY-NC-SA: cited, never committed); the arithmetic is this session's.
**Status:** *have* (in the repo); *source found* (identified, licence read unless noted);
*gap* (nothing adequate found, or not researched); *blocked*. Licences were read on
2026-11-14 unless a row says otherwise.

| Step · variable (what it changes) | 2011–2025 | 2025–2050, Medium / CPS | 2050–2100 rule | CO₂ at 2050 | Status |
|---|---|---|---|---|---|
| 1 · Population, by country (`Y`, with income) | World Bank WDI, CC BY 4.0, committed | KC 2025-rebased SSP2, Zenodo, CC BY 4.0. Check: UN medium variant in WEO 2025 Table B.1, 8.1 to 9.6 billion | Same file to 2100; Medium peaks near 10.2 billion about 2080 | +7 (18% more people at today's emissions per head) | Source found (R2) |
| 1 · Real GDP, by country (`Y`) | World Bank WDI, committed | OECD long-term scenarios: 48 countries, seven regions, annual to 2100, 2021 PPP dollars; licence line unread. Fallback: WEO 2025 Table 2.2 (CC BY 4.0), 17 regional rates. SSP v3.2 is cite-only | OECD path, or income per head at Medium's citable rate (+1.6% a year) | +36 (GDP ×1.95 on 38 Gt, before any intensity change) | Source found, licence to confirm (R1); was blocked |
| 1 · Investment, household and government shares (`Y` by column) | World Bank shares of GDP, CC BY 4.0: complete for 97% of world GDP. Constant-price series lack China | No published path. A rule (R6); Medium's steel and cement are an indirect check | Share settles at a mature-economy level | −3 to −5, rough: the hindcast's 3.5 Gt excess in East Asian industry, which grows if China's GDP doubles while its steel and cement fall | Source found; China a gap (R5) |
| 2 · Income elasticities (`Y`, household) | Bjelle et al. 2021, CC BY 4.0, committed | Same, fixed | A saturation rule (R16) | Under 0.5; 0.07 in the 2025 hindcast | Have; rule a gap |
| 2 · Age structure | — | KC's release, if age is in the file (R2) | Same | Not sized | Gap (not researched) |
| 2 · Household size | — | None found | Stated per region | Not sized | Gap (not researched) |
| 2 · Urban share | — | Chen et al. 2022, CC BY (licence on the data record unread). WEO 2025 Table B.1 prints 58% to 68% as a check | Chen et al. to 2100 | 3–7% of a region's footprint (Ottelin et al. 2019, EU) | Source found |
| 3 · Food supply per head by product (`Y`) | FAOSTAT food balances: CC BY 4.0 with added terms (no use promoting a commercial enterprise) | Not researched | Diet by income from reference regions, saturating | Not sized in CO₂; the food chain is 13.7 Gt CO₂e (Poore & Nemecek 2018) | Source found for the past (Q6); gap forward |
| 3 · Food waste share (`Y`) | — | — | Held | Not sized | Gap (not researched) |
| 3, 10 · Farm methane and nitrous oxide rates (`S`) | EDGAR 2026 (CC BY 4.0 for these gases), PRIMAP-hist v2.6, CEDS | US EPA projections, 196 countries, annual to 2100, by source. Licence unclear: public domain by default, with a non-commercial line on the site | EPA baseline, or rates held | 0 on CO₂ | Source found; licence to settle (R19) |
| 10 · Methane from energy and waste (`S`) | Same three | CPS: 145 Mt today, 140 Mt in 2035 (WEO 2025 §3.2.2). EPA: methane +23% and nitrous oxide +18% by 2050 | Medium: methane 364 to 436 Mt by 2100 (cited) | 0 on CO₂; about +2.5 Gt CO₂e | Source found. EXIOBASE has no nitrous oxide row for industry or waste |
| 4 · General productivity (`A`) | None measured. Candidates: EXIOBASE's later tables (estimates), the OECD's tables. Cap et al. took it from the SSP growth model; De Koning et al. extrapolated 0 to 0.9% a year | CPS: final energy per unit of GDP −1.6% a year to 2035, −1.4% after (WEO 2025 §3.3) | Half the rate: Medium −1.0% a year (seven-model median −1.06) | About −25 with steps 6 to 9 (energy per GDP down a third) | Rule found; data a gap (R23) |
| 8 · Steel tonnes by country (`A`, `Y`) | US Geological Survey yearbooks, public domain, about 95 countries, to 2023. worldsteel: cite-only | CPS world 1.9 to 2.4 billion tonnes (*A*); China past its 2020 peak, India and South East Asia nearly double by 2035 (body). Medium 1.9 to 2.5 (cited) | Saturation per head (R10); Medium +0.4% a year | −2.5 *A* (2.75 Gt today, 2.9 in CPS, 5.4 if scaled with GDP) | Source found (R11) |
| 8 · Cement tonnes by country (`A`, `Y`) | US Geological Survey, about 155 countries; Andrew's cement CO₂, Zenodo, CC BY 4.0 | CPS world 4.0 to 4.4 billion tonnes (*A*); China 25% below its 2014 peak. Medium 4.3 to 4.6 | Medium +0.1% a year | −2.1 *A* | Source found (R11) |
| 8 · Chemicals, aluminium | Geological Survey for aluminium | CPS: petrochemicals +30% by 2035 (body) | — | −1 *A* | Gap (not researched) |
| 8 · Industry energy per unit of output, and fuel mix (`A`) | No open energy data by sector. CEDS and Climate TRACE give CO₂ by sector, CC BY 4.0 | CPS −1.2% a year to 2035, mostly structure; coal's share of industry energy 25% to 19% by 2050 (*A*) | Medium: industry's CO₂ rises after 2050 | −7 for industry as a whole *A* (9.1 Gt today, 10.4 in CPS, 17.7 with GDP) | Gap for the past; rule found |
| 5 · Clean generation by source and country (`A`, `Y`) | Ember, CC BY 4.0, committed | CPS world: fossil share 60% to 40% (2035) to 30% (2050); nuclear +35% and +80%; solar 540 GW and wind 150 GW a year to 2035 (WEO 2025 §3.4). Regional split: charts and Annex A only. Technology cards. Medium: fossil 57% to 30% | Medium: fossil share to about 19% by 2100 (2% to 39% across models) | About −15 (15 Gt today; under 14 in CPS on about 1.9 times the generation) | Have; forward by region close to blocked (R7, R8) |
| 5 · Electricity use (result of 6, 7, 8, 11) | Ember totals (temporary step) | CPS +3% a year to 2035, 37,800 TWh; China +50%, India +80% | Medium: electricity 23% of final energy today, 37% in 2050, 50% in 2100 | About +14 at today's mix | Have for the past; forward rule to state |
| 5 · Fossil plant stock and retirement | — | Global Energy Monitor trackers; licence line not found. CPS: 55 GW of coal added a year, 280 GW under construction | Stated plant life | Inside the −15 | Gap (R9) |
| 5 · Hydro, nuclear | Ember | Nuclear as above; hydro not researched | Held per head | Inside the −15 | Source found for nuclear |
| 12 · Wind, solar and battery cost by build year (`A`) | IRENA figures, by hand; Ember capacity | Way et al. 2022 rates (CC BY) on CPS additions | Learning continues on Medium's capacity | Under 0.5 (the fleet's supply chain) | Source found |
| 12 · Capital split for other technologies; capital coefficients | Wiebe et al. 2018 for wind and solar | — | — | Not sized | Gap (not researched) |
| 11 · Data-centre electricity (`A`) | IEA *Energy and AI*, CC BY 4.0: 415 TWh in 2024 | About 945 TWh in 2030, 1,200 in 2035; 700 to 1,700 across cases. Nothing printed after 2035 | A stated run-on (R14) | About +0.3 in 2035 (800 TWh more, mostly gas and renewables); 2050 not sized | Source found to 2035; gap after |
| 11 · Fusion, small reactors | — | Figures from summaries, unconfirmed | Central path and a range | 0 by 2050 in CPS | Gap (R15) |
| 6 · Road fuel by country (`F_Y`, `A`) | CEDS road CO₂, CC BY 4.0; US EIA international data, public domain (detail unconfirmed). IEA balances, JODI: not open | CPS: road oil in 2035 about as today; cars' CO₂ −3% and trucks' +26% by 2050 on 1.8 times the travel (*A*) | Half the rate after 2050 | −3.6 *A* (cars −2.6, trucks −1.0) | Source found (R12) |
| 6 · Electric share of sales and fleet (`Y`, `A`) | IEA EV data file, 2025 edition, CC BY 4.0. The 2026 file is not open | CPS: a quarter of car sales in 2025, about 40% in 2035, slightly lower by 2050; China about 90%; 430 million cars in 2035 (WEO 2025 §3.3.1). Cards | Sales share held by region; fleet turns over | About −0.9 in 2035 (6 million barrels a day avoided), inside the −3.6 | Source found |
| 7 · Building fuel by country (`F_Y`, `A`) | CEDS; Eurostat for Europe (CC BY 4.0, EU and EFTA only) | CPS: direct CO₂ −10% by 2050 on 45% more floor area (*A*); coal in buildings −6% a year; no rise in retrofits | Floor area per head saturates | −1.5 *A* | Source found (R13) |
| 7 · Heat pumps (`Y`, `A`) | Cards | CPS: sales flat to 2050 except where already competitive | Held | Small | Have; assumption is enough |
| 7 · Cooling electricity (`A`, `Y`) | — | CPS: +1,500 TWh by 2035; no efficiency gain in new units | Ownership saturates | About +0.5 in 2035, rough | Source found; not in the design (Q16) |
| 9 · Aviation (`A`, `S`) | CEDS bunkers supplement, CC BY 4.0 | CPS: CO₂ +61% by 2050 on 2.1 times the travel; efficiency +0.9% a year (*A* and body) | Medium: bunkers 1.3 Gt today, 1.9 in 2050, 3.8 in 2100 | −0.5 *A* | Source found |
| 9 · Shipping (`A`, `S`) | Same | CPS: CO₂ +25% on 1.5 times the freight. The IMO's net-zero framework is not adopted, so it is outside frozen policy | With aviation | −0.2 *A* | Source found |
| 13 · Who buys from whom (`A`, `Y`) | EXIOBASE 3.8.2's later tables, CC BY-SA (estimates after 2011); CEPII BACI, Etalab 2.0 | Held | Held | Not sized; mostly moves CO₂ between regions | Source found; assumption |
| Check · Observed CO₂, world and by country | Global Carbon Budget 2026 (ICOS, CC BY 4.0); Global Carbon Project by country and fuel, Zenodo, CC BY 4.0 | — | — | — | Source found: can now be committed |
| Check · CO₂ by sector | CEDS to 2023; Climate TRACE from 2015; both CC BY 4.0. PRIMAP-hist has no transport or buildings split | — | — | — | Source found: replaces EDGAR (R4) |
| Check · Medium | — | Marker workbook v0.2, world, annual; the full database has 717 variables, ten regions, seven models. IIASA licence: cited only. Harmonised to 2023 | Fossil CO₂ 33.9 Gt in 2050, 32.9 in 2100; 2,646 Gt for 2024–2100 | — | Source found (R3) |
| Check · Temperature | — | 1.27 °C in 2023 plus 0.45 °C per 1,000 Gt of the walk's CO₂; Medium on the same basis adds 1.19 °C | — | — | Rule found |
| Outside the table · Land-use CO₂, removals, hydrogen, aerosols | Global Carbon Budget for land use | Medium: land use 3.8 Gt today, 2.2 in 2050, 1.5 in 2100 (cited). Hydrogen: under 1 Mt low-emissions today | Borrowed and labelled | Not in the table | Source found |

---

## Handoff, 2026-11-13 (third session)

*Superseded by the handoff of 2026-11-14 above; its "next, in this order" list is replaced by
[The task list](#the-task-list). Kept as the record of where the third session stopped.*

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

**Next, in order** *(superseded 2026-11-14 by [The task list](#the-task-list); kept as the
record. B2b is now tasks 4 and 9, the steam product 13, B3 tasks 11 and 12, B4 tasks 18, 19
and 21, B5 task 20, C1 task 1, C2 task 3, forward costs task 15.)*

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

*Superseded 2026-11-14 by [Open questions, with defaults](#open-questions-with-defaults),
which carries each of these with a default. Kept as first written.*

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

*Checked on 2026-11-14: the Global Carbon Budget's terms (CC BY 4.0 through ICOS); the
Geological Survey's coverage (about 95 countries for steel, 155 for cement, to 2023); the
World Bank's capital-formation series (no China in constant prices); Medium's base year
(2023), regions and variables. What is still unread is chunk R19 and R20 under
[Research chunks](#research-chunks).*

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
