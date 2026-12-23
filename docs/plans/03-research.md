# Plan 03 — research: chunks, results and the variable inventory

Part of [plan 03, the baseline walk](03-baseline-walk.md). This page is a lookup. A task
card in the plan names the results it needs (R4, R17 and so on); read those and no more.
To find a result, search this page for its number in the form `**R4 ·`.

What is here, in this order:

- [Research chunks](#research-chunks): how research is cut up and run, and the table of
  questions R1 to R31 with the task each serves.
- [Research results](#research-results): one entry per chunk, in the order they were
  finished.
- [How data is held](#how-data-is-held-four-tiers-proposed): what is committed, what is
  fetched, and how a step is built so its data can be replaced.
- [Blocked, or close to it](#blocked-or-close-to-it).
- [Variable inventory](#variable-inventory): one row per variable the walk needs, with
  its sources and rough size. Written by the wide survey of 2026-11-14; where a research
  result is later, the result is the better guide.
- [What Medium changes in our inputs](#what-medium-changes-in-our-inputs).

The sections were moved here from the plan on 2026-11-15, as written. The fuller note
behind each result is kept locally under `data/research/` (gitignored), with the shared
brief a research chunk is given.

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
| R25 | Carbon capture, storage and removals: how much Medium and the IEA's scenario carry by 2050 and 2100, in which sectors, and what a central path and a range would be (added 2026-11-14) | Standard | 15 |
| R26 | The US EIA's end-use file of energy by sector, fuel and country: where it comes from, whether it can be committed, what it covers (added 2026-11-14, found while doing R12) | Standard | 11, 12, 18 |
| R27 | Way et al. 2022: what its scenarios give for solar and wind's share and the fossil share of electricity in 2050 and after, set beside the IEA's 30% and the EIA's 42%; a rule for the pace of clean electricity that agrees with the cost curves (added 2026-11-14) | Strong | 6, 10, 15 |
| R28 | A moderate, conservative baseline for fusion and carbon removal after 2050: what published current-policy pathways carry by 2100, and the feasible-growth literature (added 2026-11-14; follows R15 and R25) | Standard | 15 |
| R29 | Published support for the ceiling on solar and wind's share of electricity: the IEA's technology report and net-zero mix, and studies of high-renewable systems; whether it differs by region (added 2026-11-15) | Standard | 6, 15 |
| R30 | What Medium itself carries for carbon capture, removal and fusion: a handful of world figures from the scenario database (added 2026-11-15) | Light | 15 |
| R31 | A published form for the ceiling on household air conditioner ownership, by climate, and what it gives by region (added 2026-11-15, sixth session) | Standard | 7, 12, 15 |
| R32 | The population and GDP of each member of the rest-of-world blocks, and the game region it belongs in (added 2026-11-15, seventh session; measured inside task 1) | Light | 1, 27 |
| R33 | Is one S-curve with three dials (start, speed, ceiling) how the diffusion and feasibility literature writes down a clean technology's future, with numbers for the walk's technologies; how integrated models and the IEA differ; where it breaks (added 2026-11-16, eighth session) | Standard | 29 |
| R34 | Saturation of need per person against income (cars, steel, cement, floor area, food) and the low-demand levels; does an urban/rural split change the curves, especially in Asia (added 2026-11-16, eighth session) | Standard | 29 |
| R35 | Vinichenko et al. 2021: the fastest declines of coal and gas generation on record, by system size; the check on the walk's fossil remainder (proposed 2026-11-16) | Light | 10 |
| R36 | Dargay et al. 2007 in full: the car-ownership ceiling, how it falls with density and urbanisation, and the income where it is approached; the same for floor area by region (Deetman et al. 2020) (proposed 2026-11-16) | Standard | 11, 12 |
| R37 | The income column in Our World in Data's CO₂ dataset: its source and licence, or an open long series of income per head to fit task 9's speeds on (proposed 2026-11-16) | Light | 9 |

**Status, 2026-11-14 (fifth session, two runs).** Done: R2, R3, R4, R6, R7, R10, R11,
R14, R15, R16, R17, R20, R24, R26, R27, R29, R30 (the last two on 2026-11-15). Partial, with what is missing stated in its
result: R1 (the licence was then read by Nathan), R5, R9, R12, R13, R18, R19, R21, R22,
R23, R25, R28. R8 was done on 23 December 2026.

**Status, 2026-11-15 (sixth session).** R31 added and done in part, by the main session.
New chunks are numbered from R32.

**Status, 2026-11-16 (eighth session).** R33 and R34 run for task 29, both partial; most
primary papers were read at abstract or summary level. R35 to R37 proposed. New chunks are numbered from R38.

### Research results

*Fifth session, 2026-11-14.* One entry per finished chunk: the answer, then what the task
can now do. The fuller note for each, with URLs, quoted licence lines, downloads and
scripts, is kept locally under `data/research/` (`notes/R<nn>-….md`; gitignored, like the
other raw downloads). Each chunk was run by a single research agent on a smaller model
with one shared brief (`data/research/BRIEF.md`). Figures here were read once by that
agent; the session that writes a ledger row checks the figure it uses.

**R1 · The OECD's GDP path (task 1). Data in hand; licence still unread.**
The OECD's terms page, its open-access policy page and the dataset's own page all refuse
automated reading. The licence line needs a person with a browser: it is the one thing a
session cannot do here. Until it is read the series is treated as cite-only and task 1
builds on the fallback (R24).

- *The file.* One request to the OECD's SDMX service for three measures returns 31 MB:
  64 areas (49 countries and 15 aggregates, the world and seven World Bank-style regions
  among them), six scenarios, yearly to 2100. The earlier 421 MB download was cut off and
  is not needed.
- *Fields.* `GDPVTRD` (potential GDP in 2021 dollars at purchasing power parity) is the
  only GDP measure that has the world and the seven regions; `POP` is population.
- *Coverage.* 40 of EXIOBASE's 44 named countries. Cyprus, Malta, Russia and Taiwan are
  absent (Russia is 1.6% of world GDP); each can take the growth rate of the OECD region
  around it. The file's countries hold 87% of world GDP. A rest-of-world block is a
  region's total less the countries the file names.
- *Scenarios.* Two "business as usual" cases and four faster-transition cases. Both
  business-as-usual cases **include climate damage to GDP**; they differ in how severe it
  is. With the median damage curve (`BAU1`) world GDP grows 2.4% a year to 2050, a factor
  of 1.80, and 1.4% a year after. With the high curve (`BAU2`) it is 5% lower in 2050 and
  17% lower in 2100. Medium's GDP carries no climate damage (Q19).

**R2 · Population after 2025 (task 1). Done; can be committed.**
The KC 2025-rebased projections (version zen2025V01, 1 August 2026) are CC BY 4.0 on
their Zenodo record.

- *The file.* SSP2 for 200 countries, five-year steps from 2025 to 2100, split by age,
  sex and education. It is 130 MB; the job sums it to one small table of country and
  year. The age structure that step 2 needs is in the same file.
- *World.* 8.15 billion in 2025, 9.59 in 2050, a peak of 10.13 in 2080, 9.89 in 2100.
  (The inventory's "about 10.2 billion" is 1% high.) No rule is needed after 2050: the
  file runs to 2100 and the decline after 2080 is in it.
- *The join.* Countries carry UN names, not codes, so a name map is needed: 20 renames,
  and 14 small territories and Kosovo with no row.
- *The seam at 2025.* The file's 2025 is a projection, 0.8% under the World Bank's world
  figure (China 1.4% over, India 1.3% under). Default: keep the World Bank's 2025 level
  and apply the file's growth ratios from there, so there is no jump.

**R3 · Medium's regions and headline figures (task 3). Done.**
Every figure this plan quotes from Medium was re-read and matches. The marker run is
IMAGE 3.4.

- *Two series.* The 40.0, 33.9 and 32.9 Gt and the 2,646 Gt cumulative are the
  *harmonised* series (adjusted to match the historical record in 2023). The rates, the
  shares, the bunker figures and the range across models are the *native* series (the
  model's own output), which is 38.6, 33.6 and 33.9 Gt. The two differ by up to 1.4 Gt.
  Each row of the comparison table has to say which it is.
- *Range across the seven models.* 29.3 to 38.4 Gt in 2050; 25.7 to 43.6 Gt in 2100.
- *Regions.* Medium reports ten regions. Five of our seven line up with them: USA and
  Canada, Mainland East Asia, Latin America and Caribbean, Africa and Middle East, and
  the European part of Europe and Central Asia. Two do not, because `region_mapping.csv` assigns
  EXIOBASE's one "rest of Asia and Pacific" block whole to a single region (splitting it
  is an open item in the backlog): Pakistan, Bangladesh and the
  rest of South Asia (513 million people) and the eight Caucasus and Central Asian
  republics (98 million) all sit in our South East Asia and Pacific. **Our South Asia is
  India alone** (Q20).
- *The table.* 28 world figures, or 43 with fossil CO₂ for the five clean regions at
  2030, 2050 and 2100. Whether 43 figures is a "part" under IIASA's licence is for the
  designer (Q21).

**R20 · EXIOBASE's rest-of-world blocks (task 1). Done.**
The `country_converter` package, already installed, carries EXIOBASE 3's membership. Our
concordance agrees on 208 of 209 countries. Egypt is the exception (Middle East block
there, Africa block here), and both blocks are in the same game region, so nothing
changes at seven regions. Not checked against EXIOBASE's own documentation.

**R8 · What the IEA's 2026 outlook changes (task 32). Done; little moves, except nuclear.**
*Read 2026-12-23 in the report itself (CC BY 4.0; Annex A not used).*

The outlook came out in November 2026 and keeps the Current Policies Scenario (CPS). It is framed by
an energy crisis that began in 2026 with the closure of the Strait of Hormuz; the IEA has older
trends reassert themselves after it.

| World, CPS | 2025 edition | 2026 edition | Page |
|---|---|---|---|
| Energy-related CO₂, 2050 | 39 Gt | 38 Gt (38.7 in 2025) | 133, 191 |
| GDP growth, to 2035 and 2035–2050 | 3.0%, 2.4% | the same; regions move by up to 0.3 points | 115 |
| Population, 2050 | 9.57 billion | 9.62 billion | 490 |
| Solar and wind, share of generation, 2035 | about 36 to 39% | 35% (17% in 2025) | 152 |
| Renewables, share of generation, 2050 | | close to 60% | 153 |
| Nuclear, 2050 | 80% over 2024 | more than double 2025; about 4% a year to 2035 | 130, 152 |
| Electricity demand, 2035 | | 39,000 TWh, from 28,500 | 150 |
| Data centres | 945 TWh in 2030 | just under 500 TWh in 2025, doubling by 2030 | 151 |
| Coal's share of generation, 2035 | | under a quarter, from over a third | 152 |

- *What it does not print.* Power's share of CO₂ in 2050, and the fall in end-use energy per unit of
  GDP. The 2025 figures stay for both and say so.
- *What moved.* The GDP fallback (world GDP 0.8% lower in 2050). Nuclear's growth, which task 10
  takes in. No default the designer set.
- *Its scenario warms 2.9 °C by 2100*, the same as Medium.

**R24 · WEO 2025's Tables 2.2 and B.1 (task 1). Done; no differences.**
All 68 figures of Table 2.2 (page 107) and the Table B.1 figures quoted here (page 449)
match the printed pages. Annex B is under the report's CC BY 4.0: the imprint page says
the work is CC BY 4.0 and names Annex A alone as non-commercial.

- *The fallback GDP table.* 17 rows (eight regions, nine countries or groups shown inside
  them) by two forward periods, 2024–2035 and 2035–2050: 34 independent growth rates.
  Enter both periods, since the slowdown between them is what the path after 2050
  continues.
- *What it cannot give.* Countries beyond the nine shown; a yearly path; anything after
  2050. Its "Asia Pacific" spans three of our regions and its "North America" includes
  Mexico. A remainder (Asia Pacific less China, India, Japan and Southeast Asia) cannot
  be had from rates alone, so GDP levels in 2024 are needed beside it; the World Bank
  series already committed supplies them.
- *Population.* Table B.1 gives levels for 2024, 2035 and 2050 for the same rows. With
  R2 done it is a check only.

**R5 · China's investment in constant prices (task 4). No open series; use shares.**
No openly licensed constant-price series for China's fixed capital formation or
government consumption was found. The UN's national accounts database and the IMF's are
not open; the Penn World Table 11.0 (CC BY 4.0, to 2023) gives shares and real GDP, not
real components. So task 4 takes the World Bank's shares of GDP (`NE.GDI.FTOT.ZS`,
`NE.CON.PRVT.ZS`, `NE.CON.GOVT.ZS`) times real GDP, as the task already assumed.

- *What the shares say.* China's investment share went from 43.5% of GDP in 2011 to
  39.7% in 2024; the household share from 35.2% to 40.0%. **That is a fall of about a
  tenth in thirteen years.** It will remove some of the 3.5 Gt excess in East Asian
  industry and cannot remove most of it. The rest is what investment buys (less
  construction, cement and steel per unit of investment), which is task 9's ground. R6
  sizes this.
- *A caution.* A share in current prices applied to real GDP assumes investment goods
  changed price in line with everything else. Which way that errs for China was not
  confirmed from any source.

**R6 · Where the investment share goes (task 4). Done; a rule, and a correction to what
task 4 can do.**

- *The pattern.* The share of GDP spent on investment rises while a country
  industrialises, peaks at 35 to 45%, and falls to 20 to 25% once it is built. Japan,
  Taiwan and Germany each lost about ten points within ten to fifteen years of their
  peak (Penn World Table 11.0, CC BY 4.0). China peaked at 44.1% in 2013 and has fallen
  far more slowly; the IMF projects it roughly flat to 2029.
- *The rule, one form for every region.* A fast-growing economy invests to add to its
  buildings and machines and to replace what wears out; when growth slows only the
  replacement is left. So: share(t) = share(2023) × (g(t) + δ) / (g_ref + δ), where g is
  the region's growth over the previous ten years on the walk's own GDP path, g_ref the
  same for 2014–2024, and δ = 5% a year of wear. It slows by itself and needs no switch
  at 2050. Households take up the difference; government and net exports hold their 2023
  shares.
- *What it gives.* Mainland East Asia: 39.6% in 2023, about 26% in 2050, about 21% in
  2100 (22 to 31% in 2050 across the low and high variants). South Asia holds to about
  2035 and then falls; Africa and Middle East rises first. The other regions barely
  move. The growth rates used were illustrative and are to be replaced by the walk's own.
- *Size.* About −1.5 Gt in 2050 (−0.8 to −2.5), order of magnitude. It rests on the
  fraction of industry's CO₂ that investment drives, assumed at 0.6; the 2011 table
  gives that exactly by solving with the investment column alone.
- **The correction.** Over 2011–2023 the change in the share explains about 0.15 Gt of
  the 3.5 Gt excess in East Asian industry. Task 4 does not close the hindcast. The
  excess is in what a unit of investment buys (less cement and steel per yuan), which
  is task 9, and in the first milestone it is the crude step of task 5 that absorbs it.
- *Sources.* World Bank shares (CC BY 4.0); Penn World Table 11.0 (CC BY 4.0); the
  OECD's capital stock path (licence unread, R1); the IMF's country report and Dollar's
  work on China's rebalancing, cited.

**R17 · Other frozen-policy pathways to 2100 (task 5). Done; the fallback rule is
refined.**
All of these are cite-only; none can be committed.

| Pathway | Fossil CO₂, 2100 ÷ 2050 | CO₂ per unit of GDP, % a year, before 2050 | after 2050 | Warming in 2100 |
|---|---|---|---|---|
| Medium, marker run | 1.01 | −3.1 | −1.6 | 2.8–2.9 °C |
| NGFS phase V, current policies, three models | 1.05 (0.90 to 1.12) | −2.4 | −1.6 (−1.4 to −1.8) | about 2.75–3.0 °C |
| IPCC AR6, implemented policies, 45 runs, median | 1.06 | −2.0 | −1.6 | 3.2 °C (2.2 to 3.5) |
| Climate Action Tracker, policies and action, all gases | 0.54 to 0.71 | | | 2.6 °C (2.1 to 3.3) |

- *Flat after 2050: supported* by every pathway that comes from a model. The Climate
  Action Tracker falls instead because it extends country trends rather than running a
  model.
- *"Half the rate": only for Medium.* The other sets slow to 0.6–0.9 of their earlier
  pace. How much a pathway slows depends on how fast it started, and Medium starts
  fastest. **What they agree on is the pace after 2050: CO₂ per unit of GDP falls about
  1.6% a year** (GDP grows about 1.7%, which is why CO₂ is flat).
- *So the test for the walk after 2050* is that band, −1.4 to −1.85% a year for the
  world, reached by rules that slow by themselves. The halving stays as the fallback for
  a lever with no mechanism. After 2050 each 0.2 of a point on that rate moves 2100 CO₂
  by about 10%, or 3.5 Gt.
- *Why it slows, in the models.* The clean-up of electricity is nearly spent by 2050;
  what is left is industry, freight, aviation and shipping; growth moves to India and
  Africa, where the buildings and plants are still being added; population flattens.
- *A caution.* Models have under-projected solar and wind before (Way et al. 2022: the
  mean projected fall in solar cost for 2010–2020 was 2.6% a year, far under what
  happened). The older AR6 set puts "current policies" at about 46 Gt in 2050; the
  newer sets put it at 34 to 38 Gt. Some of the slowdown may be habit. The spread in
  2100 across credible frozen-policy runs is about 25 to 52 Gt.
- *Rules proposed per kind of lever* (the note's section 3c): energy per unit of output
  glides to a floor; the solar and wind share follows an S-curve to a ceiling (75%,
  range 60 to 90%); electricity's share of energy use likewise (about 60%); activity per
  head saturates; aviation's income elasticity declines.

**R12 · Road fuel, electric vehicle data, vehicle lifetimes (task 11). Partial.**

- *The IEA's 2025 electric vehicle data file* is CC BY 4.0 on its page and needs a free
  IEA login to download, so it was not read. The 2025 report's text gives stated-policies
  figures to 2030 only; the Current Policies case appears in the 2026 edition, whose
  text is CC BY 4.0 and whose data file is not open.
- *Road fuel by country exists in the open.* A US EIA file of energy use by sector,
  sub-sector, fuel and country (159 countries and blocks, 2010–2023) has a road
  sub-sector. If its provenance holds it also answers "open energy use by sector and
  country", listed above as close to blocked (R26, running). The EIA's international
  bulk file (24 MB, no key) gives gasoline and diesel use by country to 2024, but diesel
  is not all road: over 40% of China's goes elsewhere.
- *Enough for the first pass:* road CO₂ by country from CEDS (R4), travel growth and
  fuel per unit of travel from the IEA's scenario. Fuel by product is not needed yet.
- *Lifetimes, cars.* United States about 17 years (Greene and Leard 2024, cited);
  western Europe 18, eastern Europe 28 (Held et al. 2021, CC BY 4.0); China 12.9 in 2016
  (cited). Nothing sourced for Japan or for developing regions.
- *The turnover rule.* Each year a fraction 1/L of the fleet retires; sales replace it
  and add the fleet's growth; the electric fleet is last year's less its retirements,
  plus this year's sales times the electric share of sales.
- *The named assumption.* A central table of the electric share of car sales by region
  to 2100 is drafted in the note, built to land on the IEA's world figures (about 25%
  in 2025, 40% in 2035, slightly lower in 2050; China about 90%), with a high and a low
  case. **Most of its regional figures are the research agent's estimates, not sourced.**
  They are a starting point for the designer, not a ledger row (Q24).

**R14 · Data centres after 2035, and cooling (task 15; named assumption). Done; a
run-on proposed.**

- *The anchors hold.* The IEA's *Energy and AI* (CC BY 4.0): 415 TWh in 2024, about 945
  in 2030, about 1,200 in 2035 in its base case; in 2035 its other cases give about 700
  (headwinds), about 970 (high efficiency) and over 1,700 (lift-off). The IEA's *Key
  Questions on Energy and AI* (April 2026, CC BY 4.0) gives 485 TWh for 2025 and 950 for
  2030 and keeps the same central path.
- *Why a run-on cannot extrapolate.* From 2010 to 2018 the work done in data centres
  grew several-fold and their electricity barely moved, because efficiency kept pace
  (Masanet et al. 2020). Then AI servers arrived and US use roughly tripled from 2014.
  Both have happened, so the rule is a share that saturates, not a growth rate.
- *The rule.* Data-centre electricity as a share of world electricity (1.5% in 2024,
  about 3% in 2035) follows an S-curve to a ceiling. **The ceilings are the research
  agent's proposal and are the named assumption itself:**

  | Ceiling, share of world electricity | 2050 | 2100 | The story |
  |---|---|---|---|
  | Low, 2.5% | 1,170 TWh | 2,570 TWh | Efficiency wins again; the panic was wrong |
  | Central, 7% | 2,260 TWh | 6,730 TWh | A big new load, and a bounded one |
  | High, 12% | 3,730 TWh | 11,900 TWh | AI becomes a utility like refrigeration |

  BloombergNEF's published figure for 2050 is about 3,700 TWh (cited), which is the high
  case here. The central path is about 1 Gt of CO₂ in 2050 on today's grid and 0.5 Gt on
  a grid at 30% fossil.
- *What matters.* The ceiling, not the 2035 figure: the IEA's cases differ by 1,000 TWh
  in 2035, and the ceilings by 9,000 TWh in 2100.
- *Cooling is larger.* About 2,100 TWh in 2035 against 1,200 for data centres; the
  frozen-policy scenario adds almost 1,500 TWh by 2035, four-fifths of it in emerging
  economies. Proposed rule: the share of households with an air conditioner rises with
  income toward a ceiling set by climate. Whether cooling is named as an assumption is
  part of Q17.
- *Not confirmed.* The Lawrence Berkeley report was read from search results only, and
  the world electricity figures between 2050 and 2100 are interpolated.

**R15 · Fusion and small reactors (task 15; named assumption). Done; figures corrected,
a path proposed.**
The IAEA's *World Fusion Outlook 2025* and the MIT study it draws on are in copyright:
cited, not copied.

- *Under frozen policy the published expectation is none by 2050.* The IEA's technology
  card for fusion shows no generation in any of its scenarios (*ETP 2026*, CC BY 4.0).
- *The MIT figures are for a policy we do not assume.* Its 375 TWh in 2050 and about
  25,000 TWh in 2100 (27% of electricity) are under a 1.5 °C carbon limit. With no
  carbon policy the study says fusion has to cost under about $4,000 a kilowatt to be
  built; its base case is $8,000 in 2050 and $4,300 in 2100. (The $4,300 quoted
  earlier as a 2050 cost is the 2100 one.)
- *Dated claims.* ITER's 2024 schedule: research operation 2034, full fusion fuel 2039,
  where the 2016 plan had first plasma in 2025. The UK's programme targets 2040. The US
  National Academies (2021) asked for a pilot plant in 2035–2040. Commonwealth Fusion
  Systems targets net energy gain in 2027 and a 400 MW plant in the early 2030s; Helion
  has a contract to deliver 50 MW by 2028. The IEA puts a 500 MW demonstration "around
  2050 at the earliest". Stated time-to-fusion has stayed about twenty to thirty years
  away for decades (Takeda et al. 2023).
- *How fast anything has scaled.* Fission went from its first grid reactors in the
  mid-1950s to about 100 GW twenty years on and 300 GW after thirty (rough figures,
  not confirmed in a primary source).
- *The proposed assumption, ours and not published.*

  | | First commercial power | 2075 | 2100 | Share of electricity in 2100 |
  |---|---|---|---|---|
  | Low | None this century | 0 | 0 | 0 |
  | Central | 2045, then at about half fission's pace | 150 GW | 1,000 GW | 7% |
  | High | 2033, at fission's pace | | | 21% |

  The start year matters more than the build rate. The central case removes about
  2 Gt a year by 2100 on the note's assumed grid, and almost nothing before 2070.
- *A catch in the central case.* It assumes fusion gets cheap enough to be built with no
  carbon price. If it does not, the frozen-policy answer is the low case. Under Q18's
  default the baseline's central value would be the published one, which is zero.
- *Small reactors* have no line of their own in the IEA's scenarios; total nuclear is
  560 GW in 2035 and 720 GW in 2050 in the frozen-policy case. Treat them as background
  inside nuclear.

**R13 · Floor area, and what warming does to heating (task 12). Partial.**

- *Warming cuts heating.* The EU's heating degree days (a count of how cold the year
  was) fell 16.5% between 1979–88 and 2015–24 (Eurostat series `nrg_chdd_a`), about 10%
  for each degree the region warmed. On Medium's temperature path that is 8 to 9% less
  heating by 2050 and 16 to 19% less by 2100 in Europe, North America and East Asia. The
  regional warming factors behind those figures are the agent's assumption.
- *Floor area.* The literature models area per head as an S-curve in income (Deetman et
  al. 2020, cited). Read so far: service buildings level off at about 26 m² a head; US
  homes are 69 m² a head (EIA surveys, public domain). **Not found: the levels homes
  settle at by region, and figures for the EU, Japan, India and Africa.**
- *The rule.* Direct CO₂ = floor area per head × population × heat needed per m² × the
  share of it met by burning fuel on site × CO₂ per unit of that fuel, each with a
  central rate and a range (in the note). It gives the IEA's −10% by 2050 on 45% more
  floor area, **but two of its terms were set to make it do so, so that is a
  calibration and not a check.**
- *After 2050 it matters which rule.* Letting boilers be replaced by electric heating
  as they wear out gives about 0.9 Gt in 2100 (0.4 to 1.7). Halving the earlier rate
  gives about 2.3 Gt. The IEA's frozen-policy path holds heat-pump sales flat to 2050,
  so this is a choice about what continues after it (Q28).
- *A trap.* Much of the world's fall in CO₂ per m² is a shift in where the floor area
  is: new building is in warm regions that burn little heating fuel. Run by region, the
  per-m² terms should be weaker than the world figures suggest.
- *A licence to re-read.* The agent read Eurostat's notice as requiring acknowledgement
  of the source without naming CC BY 4.0, which the source register records. Check
  before a Eurostat table is committed.

**R27 · The pace of clean electricity, from the paper the cost curves rest on (tasks 6,
10, 15). Done; a rule, and the reason the sources differ.**
Way et al. 2022 (Joule, CC BY).

- *What the paper is.* Three deployment paths the authors chose (no, slow and fast
  transition) and then costed with forecasting methods tested against history. They are
  not predictions and not policy scenarios. Its fast path has about an 80% chance of
  being cheaper than no transition.
- *Why the sources differ.* The IEA's frozen-policy case holds the number of panels
  installed each year about level (540 GW of solar a year to 2035), so growth slows from
  17% a year toward 5%. Way's paths let the number installed keep growing by a
  percentage each year, as it has for thirty years, until an S-curve bends. The US EIA
  and Medium use cost-optimising models with limits on how much the grid can absorb.

  | World | Solar and wind, 2035 | 2050 | Fossil, 2050 |
  |---|---|---|---|
  | IEA, Current Policies | about 39% | about 55% | 30% |
  | US EIA, Reference | | | 42% |
  | Medium, marker | about 30% | 54% | 30% |
  | Way, no transition | about 26% | about 54% | about 30% |
  | Way, slow transition | about 35% | about 81% | about 20% |
  | Way, fast transition | about 75% | 90% | about 0 |
  | The 2011–2025 trend continued, ceiling 75% | 44% | 70% | |

- *What has happened since.* Solar additions rose every year from 131 GW in 2020 to
  490 GW in 2025. Solar and wind output together grew 17.6% a year in 2015–2020 and
  again in 2020–2025 (Ember, committed). Solar has followed Way's fast path and wind
  its slow one.
- *The rule.* Each region's solar and wind share of generation follows an S-curve from
  its observed 2025 share, with a rate and a ceiling. World values:

  | | Ceiling | Solar and wind in 2035 / 2050 / 2100 | Power-sector CO₂ in 2050 | Sits beside |
  |---|---|---|---|---|
  | Low | 60% | 31 / 50 / 60% | about 13.6 Gt | The IEA's scenario, Medium, Way's no transition |
  | Central | 75% | 37 / 64 / 75% | about 7.7 Gt | The IEA in 2035; between Medium and Way's slow path in 2050 |
  | High | 90% | 48 / 83 / 90% | about 0 | The trend of 2011–2025 kept up |

  Medium has 11 Gt from power in 2050. **The ceiling cannot be fitted**: the record is
  still in the early, near-exponential part of the curve, so 60, 75 and 90% fit it
  equally. It is a judgement about storage and firm power, and it sets 2100: about 23,
  11 and 0 Gt.
- *What the central path does to the baseline.* About 3 Gt less than Medium's marker in
  2050, which is inside the seven models' range and below the frozen-policy ones (Q29).
- **A discrepancy found in the engine.** The learning exponents in use for forward cost
  are fitted on two IRENA points: 0.53 for solar and 0.44 for wind. Way's are 0.32 and
  0.19, fitted on forty years. The design doc quotes Way's. Cost should fall with
  deployment at Way's rate for any year after 2025, with the IRENA points kept as the
  observed anchors. To check in `engine/technology.py` and `technology_costs.csv`
  before task 6. The paper also gives two values for batteries (0.42 in its parameter
  box, 0.34 in its text); the repo holds the first.

**R28 · A conservative baseline for fusion and carbon removal (task 15). Partial; the
amounts proposed, for the decision of 2026-11-14.**

- *Capture at plants.* Central: the IEA's frozen-policy figure in 2050 and slow growth
  after. The room above it is bounded by Kazlou, Cherp and Jewell 2024 (Nature Climate
  Change, CC BY): 88% of planned capture capacity has historically not been built, and
  the fastest growth with any precedent captures under 600 Gt in total by 2100.
- *Removal from the air.* Central: almost none in 2050, rising to 0.4 Gt a year by 2100,
  about 4% of what the IPCC's 2 °C pathways use by then. Direct air capture costs $100
  to $300 a tonne (AR6; the IEA).

  | Gt of CO₂ a year | 2050 | 2075 | 2100 | Total, 2050–2100 |
  |---|---|---|---|---|
  | Capture, central | 0.27 | 0.37 | 0.47 | 19 Gt |
  | Capture, low / high | 0.12 / 3 | 0.12 / 8 | 0.12 / 10 | 6 / about 360 Gt |
  | Removal, central | 0.01 | 0.15 | 0.40 | 9 Gt |
  | Removal, low / high | 0.01 / 0.5 | 0.01 / 3 | 0.01 / 5 | 0.5 / about 145 Gt |

  The yearly shape of the high paths is the research agent's; only the 600 Gt ceiling is
  from the paper. Against a baseline of about 1,650 Gt over those fifty years the
  central paths remove under 2% and the high paths about 30%: that is the room a tape
  has.
- *Fusion, re-timed.* First commercial power in 2060: the IEA's demonstration "around
  2050 at the earliest" and ten years to a first commercial plant. At half of fission's
  early pace that is 10 GW in 2075 and 175 GW, 1.3% of electricity, in 2100; at
  fission's pace, 2.5%. Proposed central: 5 GW in 2075 and 100 GW, 0.7%, in 2100.
- *The honest caveat on fusion.* On the MIT study's costs, fusion built with no carbon
  price is almost none by 2100. A baseline with about 1% therefore states an assumption
  about cost, in the same way the solar ceiling does. Fission's build-out figures behind
  the pace were not confirmed in a primary source.
- *Not found.* What the IPCC's and the NGFS's current-policy pathways carry for
  removals; Medium's own removal series.

**R21 · Food's fossil CO₂, and diet (task 22). Partial; food is small for the
baseline's CO₂.**

- *Size.* The food chain's fossil and industrial CO₂ is about 4 to 5 Gt a year, 10 to
  13% of the world's: the agent's arithmetic on Tubiello et al. 2022 (3.9 Gt of CO₂
  before and after the farm gate, 2019) and Crippa et al. 2021 (about 3.8 Gt, 2015).
  About 1.3 Gt of it is cooking and refrigeration at home, which is household energy
  and not in food's supply chain, so a change in food spending cannot reach it. About
  3 Gt can be reached.
- *What a diet path could move.* About ±0.3 Gt in 2050, at most 0.7 Gt: under 2% of
  fossil CO₂. Food matters for methane, for land and for the story.
- *So no separate diet row is needed for the baseline's CO₂.* The spending step already
  moves food's share with income. What is needed is a stated baseline diet for a diet
  tape to be measured against. Bodirsky et al. 2020 (Scientific Reports, CC BY) has
  animal products at 18% of calories in 2010 and 24% in 2050 on what is probably the
  middle-of-the-road path.
- *Not done.* The split between fertiliser, processing, packaging and transport. The
  licences of EDGAR-FOOD and of the Bodirsky data record.

**R23 · Cap et al. 2024, step by step (task 19). Partial; productivity is their largest
step and their least described.**
The article is CC BY 4.0 (the publisher's record). No code or data is published with it;
the supplement is a document of tables.

- *Productivity.* They call it total factor productivity and take it from the SSP
  growth model (Leimbach et al. 2017). Their Table 1 gives a world value of 0.038 in
  2015 and 0.054 in 2050, with no unit, no equation and no statement of which cells of
  the table it scales. It is a scenario's input, not something measured.
- *It matters most.* In their leave-one-step-out test, dropping productivity nearly
  doubled household emissions in 2050. Dropping population or GDP lowered them. The
  figures per step are in their Figure 5 only.
- *De Koning et al. 2016* did the same job by extending measured sector trends: 0.02 to
  0.9% a year.
- *They ran no hindcast*, started from 2015, and fed most steps from one scenario's
  model output. Our walk starts in 2011, is checked against the record, and has to
  state its own rule wherever a scenario's data cannot be copied. The note's table sets
  their twelve steps beside our thirteen, with the open source found for each.
- *For task 19.* Measure the fall in inputs other than energy per unit of output from
  EXIOBASE's own tables, and use the growth model's figure as a cross-check once its
  units are known. Given what their test shows, task 19 may rank higher than its place
  in the list; task 8's leave-one-out will say.

**R22 · Trade: how much sourcing moves the world total (task 20). Partial; small for the
world, large for a region.**

- *Size.* Changes in who buys from whom added about 0.6 Gt over 1995–2008, while
  emissions grew by 8.9 Gt (Arto and Dietzenbacher 2014). Hoekstra et al. 2016 put
  sourcing at 18% of CO₂ growth over 1995–2007. Under half a percent of world CO₂ a
  year in the fastest years of offshoring. Moving the same production from a cleaner
  producer to a dirtier one raises CO₂ by the difference in their rates times the volume
  moved, and the effect shrinks as rates converge.
- *So "held at the last observed shares" is a sound baseline row*: under 1% of world CO₂
  on a rough reckoning. What it leaves out moves CO₂ between regions: manufacturing
  shifting from China to India and South East Asia, reshoring, trade among developing
  countries.
- *If trade is ever to change,* Beaufils and Wenz 2022 give the method: it needs a base
  table, regional GDP and trade constraints, and rebalances.
- *Measuring 2011 against 2019.* CEPII's BACI trade data is under Etalab 2.0, which
  allows redistribution and adaptation with attribution; it is not one of the four
  named licences, so it is fetched (tier 2). The simplest route is BACI for the flows
  and EXIOBASE for the totals they are shares of. UN Comtrade and the WTO's data are
  cite-only. The OECD's inter-country tables could not be read (its page refused).

**R29 · Published support for the ceiling on solar and wind (tasks 6, 15). Done; 75% is
supported, and no source states it as a maximum.**

- *The IEA's most ambitious mix.* The Net Zero Roadmap's 2023 update has solar and wind
  at 58% of world generation in 2035 and 71% in 2050, with all renewables at 89%, and
  the share still rising. *ETP 2026* (p. 151) has variable renewables at 60% of
  generation in 2035 under net zero against 40% under stated policies.
- *Studies of high-renewable systems.* The US National Renewable Energy Laboratory's
  2022 study has wind and solar at 60 to 80% of US generation in 2035. Tong et al. 2021
  (Nature Communications) find solar and wind alone could meet demand in 72 to 91% of
  hours in most large countries, and 83 to 94% with twelve hours of storage. That is
  hours met, not a share of energy.
- *What limits it.* Rare stretches of little wind and little sun, which need power that
  can be called on. Sepulveda et al. 2018 find that having such firm low-carbon power
  cuts the cost of a clean grid by 10 to 62%. That is why the last part is the hard part.
- *The bounds, each tied to a source.* Low 60%: the frozen-policy mix carried on.
  Central 75%: just above the IEA's net-zero mix for 2050. High 90%: the literature on
  fully renewable systems.
- *Regions.* One ceiling for all seven is adequate for now. The regional evidence is by
  country and in hours met. A lower ceiling for Latin America, where hydro already
  fills much of the grid, is a judgement and is left out.
- *Weak spots.* The years on the IEA table and several of the citations were not
  confirmed on the page; the generation share derived from the capacity cards is rough.

**R30 · What Medium itself carries for capture, removal and fusion (task 15). Done;
almost nothing.**
A handful of world figures from the scenario database, cited.

- *The marker run.* No carbon capture until 2090, and 0.014 Gt a year in 2100. No direct
  air capture. Removal to geological storage 0.007 Gt a year in 2100. Over 2050–2100
  that is about 0.1 Gt in all. Its "carbon removal" line of about 2 Gt a year is mostly
  carbon held in long-lived materials and in new forest, which is a different thing.
- *Fusion.* The database has no variable for it.
- *Across the seven models.* Capture to geological storage: 0 to 0.7 Gt a year in 2050
  and 0 to 1.8 in 2100. Novel removal: 0 to 0.3 Gt in 2050 and 0 to 0.8 in 2100.
- *Against R28's proposal.* The proposed central path (capture 0.27 Gt a year in 2050
  and 0.47 in 2100; removal almost none in 2050 and 0.40 in 2100; fusion 0.7% of
  electricity in 2100) is above Medium's marker and inside the range of its models.
  That fits the steer of 2026-11-15: something above zero, and small. "None by 2050"
  applies to fusion and to removal from the air; capture at gas processing plants
  already runs at about 50 Mt a year, and the 0.27 Gt is the IEA's frozen-policy figure
  for that existing technology.
- *Not found.* What the older SSP2 baseline assumed.

**R16 · Income elasticities at high income (task 16). Done; the feared fault is not
there, a different one is.**

- *The step cannot run away.* `engine/spending.py` applies `1 + elasticity × income
  change` once, on the change in income since 2011, and rescales the basket to its
  total (checked in the code). That is not a constant elasticity compounding. Each extra
  dollar is split in fixed proportions, so shares drift toward those proportions and
  stop, and the effective elasticity tends to one by itself. Run to 2100, with South
  Asia's income sixteen times its 2011 level, no product group passes 40% of spending
  and food never falls below 3%. Task 16's finish line is already met.
- *The fault runs the other way.* The proportions in which an extra dollar is split stay
  at each region's 2011 values, so fast-growing regions stop changing too early. South
  Asia would still spend 30% of its budget on food in 2100, about what it spends now.
- *A rule if that matters.* Let each region's split of an extra dollar move from its own
  2011 values toward the rich regions' (the mean of Europe's and North America's, both
  in the committed table) as its income per head approaches a reference level of
  $35,000 (range $25,000 to $50,000). It adds up, uses only committed data and needs one
  new number. South Asia's food share then goes from 39% to 26% in 2050 and 17% in 2100.
  The form follows the AIDADS demand system (Rimmer and Powell 1996).
- *Size.* About 0.1 to 0.4 Gt in 2050 and 0.5 to 1 Gt in 2100, order of magnitude.
- *So.* Keep the present form for the first milestone and say in the design doc that it
  is the saturation rule. The convergence rule can wait, as the task list has it; its
  interest is the story of a region developing more than its CO₂.

**R18 · What error comparable studies report (Q2, the pass mark). Partial; no clean
comparator exists.**

- *Nobody reports our test.* No study was found that walks a table forward on observed
  drivers for ten to fifteen years and reports the error in CO₂ by sector and region.
  Projected input-output tables are judged by whether they beat leaving the table
  unchanged (Beaufils and Wenz 2022), not by a percentage. Wiebe et al. 2018 say their
  results are to be read against each other, not in absolute terms.
- *The nearest figures.* The US EIA's review of its own outlooks: about 7% mean error
  on total energy and 8.5% on energy CO₂, all horizons pooled, with forecast drivers
  (read from a summary, not the page). The IPCC's baseline scenarios over-projected CO₂,
  mostly through too much GDP growth and too much coal (Burgess et al. 2021).
- *The record itself disagrees.* World fossil CO₂ datasets agree to about 5% (Andrew
  2020; the Global Carbon Project gives ±5%). For China, nine inventories differed by
  up to a third in 2012 (second-hand). A pass mark tighter than that means nothing.
- *A proposed pass mark, a judgement.* World total within 10% (10 to 15%: look again;
  beyond 15%: fail). Sector groups at world level within 15%, industry 20%, fuel supply
  30%. Large regions within 25%; small ones reported, not gated. The present test, that
  the residual is smaller than one tape's effect of about 1 Gt, kept beside it.
- *Where the walk stands.* 22% over at world level fails every version. It is a fault
  to find, which R11 has now located in steel and cement, and not noise.

**R9 · The fossil plant stock (task 10). Partial; an open summary exists, the unit
data is behind a form.**

- *The licence.* Global Energy Monitor's download form states CC BY 4.0. The tracker
  pages themselves show "© 2026 Global Energy Monitor All Rights Reserved" and a
  citation line. The unit-level download asks for a name, email, organisation and a
  tick against the licence, so it was not downloaded. The licence is to be read on the
  form by a person before anything is committed.
- *What the unit data holds.* Every unit with its start year, retirement year, MW,
  status, technology, fuel and country: coal from 30 MW up, and in the integrated
  tracker oil and gas, nuclear, hydro, wind, solar, bioenergy and geothermal.
- *What is readable without a form.* Summary sheets with net capacity additions by
  country and year from 2000 to 2026, for coal and for gas. Nothing by vintage before
  2000, so the older stock has to be spread by a stated rule.
- *Operating coal, July 2026.* World 2,226 GW; China 1,263; India 254; the USA 184.
  Under construction: 260 GW.
- *Plant life.* Coal 45 years (35 to 55); gas 35 years (25 to 45), with no source read
  for gas. Frozen policy implies no early retirement.
- *A correction.* `electricity_capacity.csv` in this repo holds wind and solar only, so
  it cannot stand in for the fossil stock.

**R25 · Carbon capture, storage and removals (task 15; candidate named assumption).
Partial; small under frozen policy.**

- *Today.* About 50 Mt of CO₂ a year is captured and stored, over 60% of it at gas
  processing plants (the IEA). The Global CCS Institute, cited, counts 68 Mt operating
  and 56 Mt under construction at July 2026.
- *The frozen-policy path.* The IEA's Current Policies Scenario has about 150 Mt
  captured in 2035 and about 270 Mt in 2050, with removals from the air at about 10 Mt
  (*A*). Its net-zero case has about 6,000 Mt in 2050.
- *So it avoids about 0.26 Gt in 2050: under 1% of a 34 Gt baseline.*
- *A proposed range for 2050–2100.* Low: flat at 0.12 Gt a year, about 6 Gt over the
  fifty years. Central: 0.27 rising to 0.47 Gt a year, about 19 Gt. High: 1.0 rising to
  2.0 Gt a year, about 75 Gt. **The high case's growth path was made up by the research
  agent and has no source.** The published work on how fast capture can plausibly scale
  (Kazlou, Cherp and Jewell 2024) could not be read.
- *Medium.* Its capture and removal series are not in the local extracts. Not to be
  confused with land-use CO₂, which Medium has falling from 3.8 to 1.5 Gt.
- *What it suggests.* As a baseline row this is small and can be one background row.
  Its interest for the game is as something a player does, not as an assumption about
  the world they inherit (part of Q17).

**R26 · Energy use by sector and country from the US EIA (tasks 11, 12, 18). Done;
complete, and not clean enough to commit.**

- *What it is.* The EIA's end-use dataset, announced on 24 March 2026 and served as one
  15 MB file: energy by sector, sub-sector, fuel and country, 2010–2023, for 159
  countries and blocks, all 44 of EXIOBASE's named countries among them. World final use
  is 476 EJ in 2023 and road transport 97 EJ, so it is complete. Industry splits into 19
  sub-sectors, though "other industry" is 30% of the total.
- *Why it is not committed.* Country totals by fuel are the EIA's own. The split by
  sector uses "shares estimated from the International Energy Agency's extended World
  Energy Balances", which are not open. The EIA's reuse page puts its publications in
  the public domain and excepts third-party content. Nothing read says the shares are
  cleared. This wording was read through a page summary and needs reading on the page.
- *Default.* Treat it as EDGAR's CO₂ is treated: read locally as a check and as a guide
  to the fuel mix, nothing derived from it committed (Q26). "Open energy use by sector
  and country" stays close to blocked, with a usable local stand-in.
- *Gaps and a warning.* No district heat, no output data. US industrial oil falls from
  4.6 to 1.6 EJ between 2011 and 2023, which looks like a break in the series.

**R11 · Steel and cement tonnes by country, 2011–2023 (task 9). Done; assembled, can be
committed.**
The US Geological Survey's Minerals Yearbook is public domain. Three editions of each
commodity's world table were joined into one table of 3,284 rows (cement for 164
countries, steel for 97), kept locally with the script that built it.

- *What it shows.* Thousand tonnes:

  | | Cement 2011 | 2014 | 2023 | Steel 2011 | 2023 |
  |---|---|---|---|---|---|
  | China | 2,099 | 2,492 | 2,023 | 702 | 1,019 |
  | India | 240 | 280 | 420 | 73 | 141 |
  | World | 3,632 | 4,188 | 4,085 | 1,538 | 1,885 |

  From 2011 to 2023 China's economy more than doubled, its cement output fell 4% and
  its steel rose 45%. **This, not the investment share, is the 3.5 Gt.** A walk that
  grows cement and steel with GDP roughly doubles them.
- *Coverage.* EXIOBASE's 44 named countries hold 78% of 2023 cement tonnes and 93% of
  steel; the rest-of-Asia block holds another 9% of cement. The countries with no row
  (Malta for cement; six small European countries for steel) produce none.
- *Traps.* The 2015 steel edition is a PDF only, so the 2011 steel values (84 rows) were
  read from it and need a check by eye before they are committed. India's 2015 cement
  was revised down 13% between editions. The US cement series includes Puerto Rico
  before 2015.
- *Cement's CO₂.* The yearbook gives tonnes of cement, not of clinker (the burnt
  limestone that releases the CO₂), outside the US. Andrew's dataset (Zenodo 20397304,
  CC BY 4.0) gives process CO₂ by country to 2025. So tonnes drive the path and Andrew's
  figures set CO₂ per tonne by country.

**R10 · A rule for steel and cement to 2100 (task 9). Done; a rule, a size, and a real
disagreement with the published paths.**

- *What the literature says.* Use per head stops growing once a country's buildings,
  roads and machines are built. The stock of steel in use levels off at about 13 tonnes
  a head (Pauliuk et al. 2013) and of cement at 13 to 35 tonnes (Cao et al. 2020). After
  that a country makes what it needs to replace what wears out: about 300 kg of steel
  and 350 to 450 kg of cement a head each year, which is what the USA, Germany and Japan
  make now. China made 1,434 kg of cement and 722 kg of steel a head in 2023.
- *The rule.* Production per head moves a fixed fraction of the way each year toward a
  mature level for the region, and is multiplied by population. It needs no GDP, slows
  by itself, and is the stock model reduced to its result. For Mainland East Asia:
  cement 1,425 kg a head toward 450, closing 6% of the gap a year; steel 756 toward 400
  at 5%. Low and high variants per region are in the note. **Only East Asia's speed has
  a fit behind it** (Japan after 1990); the other regions' speeds are stated guesses.
- *The check, world, million tonnes.*

  | | 2023 | 2050 | 2100 |
  |---|---|---|---|
  | Steel: the rule (low to high) | 1,885 | 1,949 (1,585 to 2,361) | 1,923 (1,490 to 2,472) |
  | Steel: the IEA's scenario / Medium | | about 2,400 / 2,478 | — / 3,033 |
  | Cement: the rule (low to high) | 4,085 | 3,932 (3,355 to 4,677) | 4,199 (3,459 to 5,103) |
  | Cement: the IEA's scenario / Medium | | about 4,400 / 4,586 | — / 4,885 |

  The central rule sits about half a billion tonnes of each below both published paths
  in 2050, and a billion tonnes of steel below Medium in 2100. Part is speed (China
  falling faster and India building slower than the IEA has them). Part is a difference
  of view: Medium ties steel to GDP with little saturation, and the rule says the stock
  fills (Q27). It was not tuned.
- *Size.* About −4.8 Gt of CO₂ in 2050 against tonnes growing with GDP (−3.8 to −5.7),
  −3.6 Gt of it in Mainland East Asia. This is larger than the inventory's rows for
  steel and cement (−2.5 and −2.1), because those were measured against the IEA's path
  and this against the rule's lower one. **It includes R6's 1.5 Gt and replaces it**:
  steel and cement follow tonnes, not the investment column, or the effect is counted
  twice.
- *Trade.* The data is production, and the table drives production from demand. Cement
  barely trades, so the two agree. For steel the rule is put on production with each
  exporter's margin inside its mature level, and applied by scaling the steel and
  cement inputs to construction and machinery so the re-solved output matches. A stated
  limitation: about 10% for China.
- *Kept apart.* The share of steel made from scrap and the clinker in cement stay in
  the recipes and emission rates, so "less cement" and "less CO₂ per tonne of cement"
  remain separate levers.
- *Not done.* The rule was not run from 2011 as a hindcast. China's cement rose to 2014
  and then fell, which this form cannot follow, so 2011–2023 uses the observed tonnes
  and the rule starts from the last observed year.

**R19 · Licences still unread (task 7). Two of six settled; three need a browser.**

| Source | Verdict | Read where |
|---|---|---|
| Chen et al. 2022, urban share by country and SSP | Committable: CC0 | The Figshare data record, 10.6084/m9.figshare.17113307.v1 |
| US EPA non-CO₂ projections, data annex (June 2025) | Committable, on a judgement: EPA's standard open data licence says "all data produced by the U.S EPA is by default in the public domain". The non-commercial line is on EPA's disclaimers page and is about "documents"; the annex's own readme carries no licence text. The report's text stays cite-only | EPA's data licence page and disclaimers page |
| UN *World Population Prospects 2024* | Reported as CC BY 3.0 IGO, from a secondary source; the UN's page could not be read. With R2 done it is needed only as a check | To read in a browser |
| AR6 scenarios database | Cite-only: the record "restricts redistribution of substantial parts of the data" | Its Zenodo record |
| IPCC emission factor database | Not checked: no terms found | To read in a browser |
| Energy Institute, *Statistical Review* | Not checked: the site refused automated reading | To read in a browser |

**R4 · An open record of CO₂ by sector and country (task 5). Done; can be committed.**
CEDS, release v_2025_03_18 (Zenodo record 15059443, the only version; CC BY 4.0 on the
record's licence field).

- *The file.* `CO2_CEDS_estimates_by_country_sector_v_2025_03_18.csv`, 14.5 MB, inside
  the 63 MB aggregate archive. Thousand tonnes of CO₂ for 62 sectors and 220 countries,
  with international aviation and shipping in a `global` row, yearly to **2023** (the
  check reads 2024 from EDGAR today, so it moves back a year).
- *Totals.* 34.8 Gt in 2011, 37.4 in 2019, 38.7 in 2023. The 2019 figure is 0.9% above
  the Global Carbon Project's; cement is included.
- *By the check's groups, world, Gt (2011 → 2023).* Power and heat 13.0 → 14.7.
  Industry, combustion and process together, 8.5 → 8.7. Transport 6.9 → 8.0. Buildings
  2.8 → 2.9. **Industry's CO₂ was flat across twelve years in which world GDP grew by
  about 45%.** That gap is what the crude step of task 5 has to measure.
- *The mapping* is in the note, sector by sector. One sector is ambiguous and large:
  "other transformation" (refineries, coke ovens, other fuel making), 1.7 to 2.3 Gt,
  which belongs with fuel supply in EXIOBASE and may sit with power in EDGAR. Its China
  row jumps from 0.35 Gt in 2019 to 0.91 Gt in 2023; check that before fitting on it.
- *Coverage.* 207 of our 210 countries; Nauru and Palestine are absent and Kosovo is
  listed under Serbia.
- *The committed table.* By country, group and year it is about 16,000 rows; by game
  region, about 550. Keep process CO₂ (cement and the like, about 2.7 Gt) as its own
  group so cement's rate can be fitted apart from fuel use.

**R7 · An open regional electricity outlook (tasks 6 and 10). Done; usable for shape,
not for level.**
The US Energy Information Administration's *International Energy Outlook 2023* is still
its newest edition (11 October 2023) and is in the public domain: "U.S. government
publications are in the public domain and are not subject to copyright protection."

- *The tables.* Free Excel files, no key needed: generation and capacity by source for
  16 regions, yearly to 2050, in a Reference case and in low and high cost cases for
  zero-carbon technology. The base year is 2022, and its 2025 solar is already about 20%
  under Ember's record.
- *It disagrees with the IEA on the level.* World fossil share of generation:

  | | 2025 | 2035 | 2050 |
  |---|---|---|---|
  | US EIA, Reference | 57% | 48% | 42% |
  | US EIA, low-cost zero-carbon | | | 33% |
  | US EIA, high-cost zero-carbon | | | 46% |
  | IEA, Current Policies | about 60% (2024) | about 40% | 30% |
  | Ember, observed | 58% | | |

  Two official outlooks, both holding laws as they stand, are twelve points apart in
  2050. The EIA's is three years older and missed the solar surge of 2023–2025. This is
  the largest single lever in the walk (about 15 Gt), so the spread is worth showing in
  the sensitivity report rather than hiding in a choice of source (Q22).
- *How to use it.* Take each region's *change* in fossil share from the EIA, start it
  from Ember's observed 2025, and scale all regions by one factor so the world matches
  the IEA's printed anchors. The same for total generation.
- *Regions.* Clean for USA and Canada, Africa and Middle East, and Europe and Central
  Asia. "Other Asia-Pacific" bundles Pakistan and Bangladesh with Indonesia, Vietnam and
  Taiwan, which is the same grouping EXIOBASE forces on us (Q20), so it fits our South
  East Asia and Pacific better than it would a true South Asia. Mexico, Japan and South
  Korea each have their own table and can be placed as the concordance places them.

**R31 · A published form for the ceiling on air conditioner ownership (tasks 7, 12, 15).
Partial; a form exists, read at second hand.**
*Sixth session, 2026-11-15; done by the main session, with no research agent.*

- *The form.* The literature models ownership in two parts: a ceiling set by climate,
  times a term that rises with income toward it. The ceiling read here is
  0.994 − 1.17 × exp(−0.00298 × CDD), where CDD is the region's cooling degree days (a
  count of how hot the year was). It is printed in the technical appendix to CLASP's
  appliance model, which cites McNeil and Letschert 2010 (Energy and Buildings) on the
  same page. The original paper was not read, and CLASP's document carries no licence
  line, so this is a cited equation and nothing more.
- *What it gives.* About 13% of households at 100 cooling degree days, 35% at 200, 73%
  at 500, 93% at 1,000 and 99% from 2,000 (this session's arithmetic).
- *So the ceiling matters only where it is cool.* In South Asia, South East Asia, Africa
  and the Middle East and most of Latin America the ceiling is close to every
  household. Davis and Gertler 2015 (PNAS), on household data from Mexico, find
  "near-universal saturation of air conditioning in all warm areas within just a few
  decades", with income explaining most of it.
- *The uncertain part is the pace.* Andrijevic et al. 2021 (Environmental Research
  Letters, CC BY 4.0) use the same two parts and add urbanisation and inequality. Under
  SSP2 they have about 60% of South Asia and 40% of Sub-Saharan Africa with air
  conditioning in 2100, far below the ceiling. (Those two figures came through a summary
  of the page and were not read in the text.)
- *For the tasks.* Task 7 can state the row in this form, as a `placeholder`. Task 12
  needs a figure for cooling degree days per region and a bounded income term. Task 15's
  range for cooling is a range on pace, not on the ceiling.
- *Not done.* The original constants and the base temperature of the degree days; a
  population-weighted figure per region and the licence of the degree-day database;
  Andrijevic et al.'s coefficients, their 2050 values and the licence of their data; how
  ownership becomes electricity (units per household, hours, efficiency).

**R32 · The rest-of-world blocks, measured (task 1, for task 27; Q20). Done.**
*Seventh session, 2026-11-15, by the agent that built task 1.* World Bank figures for
2025; the note is `data/research/notes/R32-rest-of-world-block-measure.md`.

- *Rest of Asia and Pacific (`WA`):* 1,099 million people and 4.66 trillion dollars
  (constant 2015). By where its members belong:

  | Would go to | People, million | Share of the block's GDP |
  |---|---|---|
  | South Asia (Pakistan, Bangladesh and their neighbours) | 527 | 20% |
  | Europe and Central Asia (the Caucasus and the Central Asian republics) | 101 | 14% |
  | Mainland East Asia (Hong Kong, Macao, Mongolia, North Korea) | 38 | 9% |
  | Stays in South East Asia and Pacific | 433 | 57% |

  Moving the first group makes our South Asia, which is India alone today, 36% larger in
  people and 25% larger in GDP.
- *The other four blocks* fit the game region each is assigned to. Greenland is the one
  exception in the Americas block and is negligible.
- *One judgement to make in task 27:* Iran (92 million, 17% of the Middle East block's
  GDP) is "Southern Asia" in the UN's regions. Proposed: it stays in Africa and Middle
  East.
- *The rule used:* the lists named in Q20 for South Asia and for the Caucasus and Central
  Asia; UN subregions for the rest.

**R34 · Need per person against income, and urban against rural (task 29). Partial.**
*Eighth session, 2026-11-16.* Note: `data/research/notes/R34-demand-saturation-and-urban-rural.md`.

- *Saturation against income is the standard form.* A Gompertz curve for cars (Dargay,
  Gately and Sommer 2007, whose ceiling falls with density and urbanisation), a stock
  ceiling for steel (Pauliuk et al. 2013: 13 ± 2 t a head †), income regressions for food
  (Bodirsky et al. 2015).
- *The low side.* Grubler et al. 2018: homes converge on 30 m² a head and food on 3,130
  kcal a day by 2050 [read]. Decent-living thresholds not retrieved.
- *Urban and rural.* China 2012: about 2.4 t of household CO₂ a head in cities against
  0.9 in the countryside (Wiedenhofer et al. 2017 †), mostly income. India: 2.7 against
  2.2 t (Bogra et al. 2025 †). EU: 3 to 7% (Ottelin et al. 2019).
- *For the walk.* Second order for the 2050 total. Urban form matters as a dial on the
  ceiling for cars and floor area. Keep the household split as an optional extension.
- † read at abstract or summary level; to confirm.

**R33 · One curve, three dials: the diffusion literature (task 29). Partial.**
*Eighth session, 2026-11-16.* Note: `data/research/notes/R33-diffusion-curve-framework-supply.md`.

- *The shape is standard.* Cherp et al. 2021, Kazlou et al. 2024, Odenweller et al. 2022
  and Bento and Wilson 2016 fit logistic or Gompertz curves with a start, a rate and an
  asymptote. MESSAGE limits growth from one period to the next; IMAGE shares technologies
  by cost with a logit. REMIND, the IEA and BloombergNEF were not read at the source.
- *Numbers.* National median maximum growth: wind 0.8 and solar 0.6 points of
  generation share a year, no faster in late adopters (Cherp et al. 2021 †). The fastest
  global scale-up on record, 1.45% a year, was nuclear in 1984 (Kazlou et al. 2024). 88%
  of carbon capture projects planned 1972–2017 were not built; 76% adjusted to today's
  sectors (Kazlou et al. 2024). Formative phases average about 22 years (Bento and Wilson
  2016 †).
- *What it adds to the framework.* A speed check against the record; a delivery discount
  for technologies that wait on policy; decline rates for fossil use (Vinichenko et al.
  2021, numbers not retrieved).
- *Set against Ember's record* (the main session's test): wind and solar together have
  added 3 to 6 points of share a year in the leading countries and 1.6 for the world in
  2025, faster than the older medians. Whether Kazlou's 1.45% is in the same units is
  not checked.
- † read at abstract or summary level; to confirm.


## How data is held: four tiers (proposed)

*Proposed 2026-11-14 (fifth session), from Nathan's steer the same evening: commit what is
open, fetch what is permissive, and build the walk so a step's data can be replaced. Tier
2 is decided. Tier 3 is a judgement and waits for his word. Once settled this belongs in
`AGENTS.md` § Sources and the design doc's licence test, not here.*

| Tier | What | Where it lives | The test |
|---|---|---|---|
| 1 · Committed | A small table derived from openly licensed data, with the job that rebuilds it | `data/baseline/`, `data/concordances/` | Public domain, CC0, CC BY or CC BY-SA. Unchanged |
| 2 · Fetched | Data anyone may download and use but that we do not redistribute: open files too large for git (EXIOBASE, the KC population file, CEDS), and data under permissive terms that are not a Creative Commons licence (the OECD, IRENA) | Gitignored under `data/<source>/`. `data/README.md` gives the URL, the file, the date fetched and the publisher's citation form. A `prepare` job builds the local table | The publisher lets anyone download it without payment, and its terms allow the use |
| 3 · Calibrated | A few numbers we computed from data we may read but not pass on (a rate of fall per sector group and region; a fuel share per region) | Committed as ledger rows, each with its source, its method and the word "calibrated" | Three questions. Could anyone rebuild a meaningful part of the source from what we commit? Would our table spare anyone the need to get the source? Is it thousands of figures, or dozens? All three must be no. An open source for the same number is used instead where one exists, as CEDS now replaces EDGAR's CO₂ |
| 4 · Read off | A handful of figures from a published report, chart or summary, restated with a citation, and multipliers built from them | Committed as ledger rows or in a concordance, each cited to the page | It is a citation: a few figures, attributed, in our own table. Already the practice for IRENA's costs and the IEA's annex |

Comparison data (Medium's figures) sits outside the tiers: it is never an input.

**The emphasis, restated** (Nathan, 2026-11-15). Care over what is redistributed stays.
The main aim is different: **it should be easy to plug in another source of data and
reproduce our result, or improve on it.** In his words, small open data goes in when the
licence is clear and the file is small; otherwise the repo gives instructions and a link
where that is safe; where the source is behind a paywall, such as a paper's supplement,
the repo gives the citation. Read that way the tiers are three ways a source reaches a
step, and the fourth thing the repo ships is the converter:

| A source is | The repo holds | A user does |
|---|---|---|
| Small and clearly open | The table, and the converter that built it | Nothing: it runs |
| Open or permissive, but large or not under a named licence | The converter, the link, the citation form | Downloads the file, runs the converter |
| Paywalled or not redistributable | The converter if we wrote one, and the citation | Supplies their own copy, or leaves the step on its open fallback |

**This changes the default for tier 3.** For a source we can read and not pass on, ship
the converter and the citation, not numbers computed from it. Someone with access gets
the better input by running one job; everyone else gets the open fallback, and the
walk's stamp says which was used. Committing a few calibrated regional figures remains
possible under the three-question test, and is now the exception to argue for.

**What makes plugging in easy**, as work for the tasks that build the ledger (task 7
first):

- One documented table shape per step, checked on load, with a clear error when a
  column or a region is missing.
- One converter per source in `jobs/` (the `prepare_*` jobs already are), each a short
  script from the publisher's file to that shape. A new source is a new converter and
  no change to the engine.
- A page in the docs, "Using your own data for a step": the table shape, a worked
  converter, and how to point the walk at the result. Written so that a person with an
  AI coding assistant can follow it without reading the engine.
- A stamp on every result listing each step's source, its date and its tier, so two
  people can tell whether they ran the same walk.

**The hard case in tier 3** is a licence that forbids derivatives (EDGAR's CO₂ is
non-commercial, no-derivatives). A fitted rate is a finding about the world, not a copy of
the data, and that is how every paper uses such a source. It is still the case to avoid
where an open record exists, and the one to keep to a few rounded regional figures where
it does not.

**What follows for how the walk is built.**

- **The table's columns are the contract, not the source.** Each step reads a ledger
  table with fixed columns (step, region or country, year, variable, value, unit,
  status, source, licence). Anyone can replace a step's data with their own, better or
  lighter, by supplying a table of the same shape. Each step's page in the design doc
  should say what the step needs (the variable, its unit, its detail) before it says
  which source we used.
- **A fresh clone still walks.** A step that depends on fetched data needs a committed
  fallback or an explicit "held" row, so that tests and a first run need no download.
  GDP is the worked example: the OECD's file when fetched, the IEA's printed regional
  rates (committed, tier 4) when not.
- **A `tier` column in the ledger**, beside `status` and `kind`, so the walk's stamp can
  say what a result rests on.
- **A lighter table.** EXIOBASE 3.8.2 is CC BY-SA 4.0, the licence of this repo. A
  seven-region aggregate of it, or the cached baseline world itself, may therefore be
  published for download (a release file or a Zenodo record; at about 117 MB it does not
  belong in git), and the engine would then run without the 1.9 GB download. The licence
  of the capital matrix (Zenodo 7073276) has to be read first, since the cached world
  contains it.
- **Other tables.** Code that is specific to EXIOBASE is already marked. The ledger's
  inputs are by country, so a different table needs only its own country concordance.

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
