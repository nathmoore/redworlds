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

---

## Resume here — handoff, 2026-11-14 (fifth session: the research chunks)

Research only; no code changed. This session worked through the
[research chunks](#research-chunks) left by the wide survey and wrote each answer into
[Research results](#research-results). **Start at task 1 of
[The task list](#the-task-list); what each task of the first milestone now has is in the
table below.** The questions that came out of the research are Q17 to Q29 under
[Open questions](#open-questions-with-defaults). What research is still open is rated
under [Open research, rated](#open-research-rated). The questions worth the designer's time are
listed [below](#for-the-designer) with their context. Several were decided the same
evening and are under [Decided](#decided).

### Session entry, 2026-11-14 (fifth session)

**Set out to do.** The research chunks, one at a time, on the cheapest model that could do
each, with the first milestone's chunks first.

**How it went.** One research agent per chunk, one or two running at a time, each given
the same short brief and one narrow question, and each writing its note to disk as it
went. Reading and data assembly ran on a mid-sized model; the four chunks that weigh
literature and propose a rule (R6, R10, R17, and R16 if reached) ran on a larger one. A
chunk took two to ten minutes and nineteen finished. The five-hour usage limit was
reached near the end with two running (R16, R18); because each note was being written
as it went and the plan was updated after every chunk, nothing already found was lost.
A second run the same evening resumed those two and did R21, R22, R23 and two new
chunks that Nathan's decisions called for (R27, R28). The main session read
each note's conclusions, checked what looked odd, and wrote the plan.

**Found.** In order of how much each changes the plan:

1. **The 3.5 Gt excess in East Asian industry is tonnes, not the investment share.**
   China's investment share fell by a tenth from 2011 to 2024, which explains about
   0.15 Gt. Over the same years its cement output fell 4% and its steel rose 45% while
   its economy more than doubled. The tonnes are assembled from an open source, and a
   rule to 2100 is proposed that is worth about −4.8 Gt in 2050 (R5, R6, R11, R10).
2. **After 2050 the test is a rate, not a halving.** Every frozen-policy pathway that
   comes from a model has CO₂ per unit of GDP falling about 1.6% a year from 2050 to
   2100. "Half the earlier rate" is true of Medium alone (R17).
3. **The largest lever has the widest spread.** Two official outlooks that hold laws as
   they stand put the fossil share of electricity in 2050 at 30% and at 42% (R7).
4. **The open route to GDP carries climate damage, and its licence is still unread.**
   The OECD's long-term scenarios have no case without damage to GDP; Medium's GDP has
   none (R1).
5. **Our South Asia is India alone, until the rest-of-Asia block is split.** The block
   is assigned whole to South East Asia and Pacific, which puts Pakistan, Bangladesh and
   Central Asia there. Every regional source hits this. The backlog's open item to split
   the rest-of-world blocks across regions is the fix, and belongs beside the walk
   (R3, R7, R24; Q20).
6. **An open file of energy by sector and country exists, and rests on the IEA's paid
   data.** Usable as a local check (R26).
7. **Three named assumptions now have a path and a range:** data centres (a ceiling on
   their share of electricity), fusion (a start year), electric vehicles (a sales share
   by region, drafted). Cooling is larger than data centres in 2035 (R14, R15, R12).
8. **Population after 2025 and an open sector record are settled** and can be committed
   (R2, R4).
9. **Most of the spread on clean electricity is one assumption:** the same number of
   solar panels each year, or a growing number. The record since 2010 favours growing.
   The engine's learning exponents are steeper than the paper it cites (R27).
10. **The spending step cannot run away**, so task 16's finish line is already met; its
    real weakness is that poor regions change too little (R16).
11. **Productivity was the largest step in the precedent study** and the least
    described, so task 19 may rank higher than it does (R23).
12. **Food and trade are small for the world's CO₂**: about ±0.3 Gt for diet in 2050 and
    under 1% for sourcing. Each can be one stated row (R21, R22).

**Decided by Nathan the same evening** (in full under [Decided](#decided)): Medium
supplies population and GDP, and the technology assumptions may be ours; unproven
technologies carry none by 2050 and a conservative amount after; no climate damage in
GDP; the OECD's data is fetched, not committed. A proposal for how data is held, in four
tiers, follows from the last ([How data is held](#how-data-is-held-four-tiers-proposed)).

**Changed in the plan.** A framing section,
[One trajectory to 2100](#one-trajectory-to-2100-and-the-assumptions-we-name), from
Nathan's note of the same day, and an update under the designer intent. Research results
for each finished chunk. Questions Q17 to Q27. A note on task 4. Chunks R25 and R26
added. The task order is unchanged; finding 1 is a reason to consider taking task 9
before task 4, which task 8's re-ranking or the designer can settle.

**Not verified.** Every figure in Research results was read once, by the agent that
found it. The weakest are named where they appear: the regional table of electric
vehicle sales (mostly the agent's estimates), the speeds in the steel and cement rule
outside East Asia, the fission build-out figures behind the fusion path, and the wording
on the EIA's page about the IEA's shares. Where a site refused automated reading the
entry says so.

### What each task of the first milestone now has

| Task | Ready | Still open | A first step |
|---|---|---|---|
| 1 · Population and GDP to 2100 | Population: the KC file, CC BY 4.0, fields and join worked out (R2). GDP: the OECD file in hand and described (R1); the fallback table checked against the page (R24). Block membership checked (R20) | Q20 (measure the rest-of-Asia block here) | Add population after 2025 to `prepare-economy` from the KC file, by country, spliced at the World Bank's 2025 level. GDP: the OECD file when fetched, for the shape between countries, scaled to Medium's world GDP; the IEA's Table 2.2 as the committed fallback (decided 2026-11-14) |
| 2 · The walk past 2025, all else held | Nothing needed | — | As written |
| 3 · The comparison table | Every Medium figure re-read, with variable names, and the two series told apart (R3) | Q21 (how many figures), Q20 (which regions) | Enter the 28 world figures by hand, each marked harmonised or native |
| 4 · Growth by kind of demand | The route (shares of GDP times real GDP), the measured shares by region, a forward rule (R5, R6) | Q23. The fraction of industry's CO₂ that investment drives, to be read off the 2011 table | Expect 0.15 Gt on the hindcast. Do not let steel and cement follow investment once task 9 is in |
| 5 · The crude intensity step | CEDS: the file, the mapping to the check's groups, the size of the committed table (R4). The test after 2050 (R17) | Where "other transformation" goes. China's 2023 jump in that sector | A `prepare-sector-co2` job; then fit 2011–2019 per group and region |
| 6 · Electricity forward, crude | The EIA's regional tables downloaded, the scaling method, a range from its cost cases (R7) | Q29. WEO 2026 after 19 November (R8). The engine's learning exponents against Way's | An S-curve for each region's solar and wind share from its observed 2025 value (R27), with the EIA's tables for how regions differ |
| 7 · Every other step as one row | Data centres, fusion, capture and removal as rows with ranges (R14, R15, R28). Food and trade as one stated row each (R21, R22). Two licences settled (R19) | Q17 (the amounts). Licences to read in a browser | The ledger loader, with `status` and `kind` columns |
| 8 · Milestone report | The comparison figures (R3), the band after 2050 (R17) | — | As written |

Beyond the milestone: task 9 has its tonnes and its rule (R11, R10); task 11 has
lifetimes, a turnover rule and a draft sales table (R12); task 15 has two of its three
levers (R14, R15).

### For the designer

*Rewritten the same evening, after Nathan's decisions (see [Decided](#decided)) and the
second run of chunks.*

**To read in a browser.** The OECD's terms were read on 2026-11-14 and are settled. Still
to read, a few minutes each:

1. **The IEA's electric vehicle data file** (for Q24). The
   [Global EV Outlook 2025 data page](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2025):
   CC BY 4.0, behind a free login. Download "EV data by country" and put it in
   `data/research/dl/R12/`.
2. **The EIA's end-use dataset** (for tier 3 below). The
   [announcement of 24 March 2026](https://www.eia.gov/todayinenergy/detail.php?id=67384)
   and the EIA's [reuse page](https://www.eia.gov/about/copyrights_reuse.php). Wanted:
   the sentence about shares estimated from the IEA's balances, and anything on reuse
   of data that came from someone else.
3. **The capital matrix's licence**, on its
   [Zenodo record](https://zenodo.org/records/7073276). Decides whether a cached
   baseline world can be published as a lighter download.
4. **Smaller licences.** The UN's
   [World Population Prospects](https://population.un.org/wpp/); the IPCC
   [emission factor database](https://www.ipcc-nggip.iges.or.jp/EFDB/main.php); the
   Energy Institute's
   [Statistical Review](https://www.energyinst.org/statistical-review); Global Energy
   Monitor's
   [coal plant tracker download](https://globalenergymonitor.org/projects/global-coal-plant-tracker/download-data/)
   (the licence wording on the form); Eurostat's
   [copyright notice](https://ec.europa.eu/eurostat/about-us/policies/copyright)
   (whether it names CC BY 4.0).

**Settled on 2026-11-14:** where our view goes (in the central value), steel and cement
(they level off when a country is built), climate damage (none), the OECD's data
(fetched, not committed). These were questions 1, 2 and 4 of the first list.

**Still open, most consequential first.** Each has its context here. Each can open a new
conversation: "Read plan 03, 'For the designer', question N, and the results it names."

1. **The same number of solar panels each year, or a growing number (Q29).** This one
   choice makes most of the spread between sources on the largest lever in the walk.
   The IEA's frozen-policy case has the world installing about 540 GW of solar every
   year to 2035, so growth slows. The paper our cost curves rest on (Way et al. 2022)
   has the number installed keep growing by a percentage each year until an S-curve
   bends. Since 2020 solar additions have risen every year, from 131 to 490 GW (Ember).
   "Growing, to a ceiling of 75% of generation" gives about 7.7 Gt from power in 2050
   against Medium's 11 Gt, which puts the baseline about 3 Gt under Medium and inside
   its models' range. The ceiling (60, 75 or 90%) is a judgement about storage and
   cannot be fitted from the record; it sets power's CO₂ in 2100 at about 23, 11 or
   0 Gt. *Default: growing, ceiling 75%.* Result R27.

2. **Tier 3 of the data policy: committing numbers we computed from data we cannot pass
   on.** The proposal is under [How data is held](#how-data-is-held-four-tiers-proposed).
   A fitted rate per sector and region, or a fuel share per region, is a finding and not
   a copy; the test is that nobody could rebuild a meaningful part of the source from
   it. It would unblock the fuel mix of industry and buildings (R26). The hard case is a
   licence that forbids derivatives. *Default, after Nathan's steer of 2026-11-15: ship
   the converter and the citation, not the numbers; a user with access runs it, and
   everyone else gets the open fallback. What is left to decide is whether any
   calibrated figure is ever committed.*

3. **A real South Asia (Q20).** The rest-of-Asia block is assigned whole to South East
   Asia and Pacific, so our South Asia is India alone and Central Asia is in the wrong
   region. The backlog holds the fix: split the block across regions by population or
   GDP, after measuring it. It re-bases every tape, as the walk does. *Default: measure
   during task 1 and decide then.* Result R3.

4. **How much fusion and carbon removal the baseline carries (Q17).** *Settled in
   outline on 2026-11-15: all zero until 2050, a small amount after; the figures below
   are the starting proposal for 2100.* You decided: none
   by 2050, then a moderate, conservative amount. Proposed: fusion's first commercial
   power in 2060, reaching 100 GW (0.7% of electricity) by 2100; capture and removal
   together taking about 28 Gt over 2050–2100, under 2% of the total. The most with any
   precedent is about 500 Gt (Kazlou et al. 2024), so that is the room a tape has. One
   thing to know: on published costs, fusion built with no carbon price is almost none
   by 2100, so even 1% is an assumption about cost. *Default: the proposed amounts.*
   Results R15, R25, R28.

5. **China's investment: growing fast, or building too much (Q23).** With steel and
   cement now following tonnes, this matters less: it moves what else investment buys.
   The share of GDP invested falls by itself as growth slows, from 40% today to about
   26% in 2050; if the excess the IMF describes also unwinds, about 22%. *Default:
   growth only.* Result R6.

6. **Does frozen policy freeze what people buy when the old one breaks (Q28).** After
   2050, if boilers are slowly replaced by electric heating as they wear out, buildings
   emit about 0.9 Gt in 2100; if not, about 2.3 Gt. Your steer of 2026-11-14 points to
   yes. *Default: yes, slowly.* Result R13.

7. **Electric vehicles by region (Q24).** A regional table to 2100 is drafted, mostly
   estimates. To do after the data file in the browser list is downloaded. Result R12.

8. **The pass mark for the hindcast (Q2).** No published study reports our kind of test,
   and the records themselves disagree by about 5% for the world and far more for
   China. Proposed: world total within 10%; sector groups within 15 to 20%; large
   regions within 25%. *Default: the proposed marks, beside the present test that the
   residual is smaller than one tape.* Result R18.

9. **Whether poorer regions' budgets come to look like rich ones (from R16).** Today the
   spending step leaves South Asia spending 30% on food in 2100. A simple convergence
   rule gives 17%. Under 0.5 Gt in 2050; its interest is the story. *Default: leave it
   until after the first milestone.*

Q1 to Q16 are older and are in the table under
[Open questions](#open-questions-with-defaults), each with its default.

**What is left of the research.** R8 waits for the IEA's release on 19 November. The
partial chunks each say what is missing in their result. Three small things turned up
that are not chunks: the engine's learning exponents against Way's (R27), the Eurostat
licence wording (R13), and the capital matrix's licence (above). The next session is
planning: task 1 first.

### Open research, rated

What is still not known, rated by how much it moves the 2050 or 2100 result or the story.
**Who** says how it gets settled: *with Nathan* (his decision), *flag* (a session does the
work and reports the number to him), or *session* (settle it and note it).

| # | Not yet known | Why it matters | Rating | Who |
|---|---|---|---|---|
| 1 | Where 2050 lands once solar growth, the steel and cement rule and the OECD's GDP are all in | All three push down; a rough sum is 28 to 30 Gt against Medium's range of 29 to 38 | High | Flag, from task 8 |
| 2 | The ceiling on solar and wind's share (60, 75 or 90%) | Sets power's CO₂ in 2100 at about 23, 11 or 0 Gt. 75% is supported (R29), not proven | High | Flag: run all three in the sensitivity report |
| 3 | How fast India, South East Asia and Africa build: the speeds in the steel and cement rule outside East Asia are guesses | Those regions carry the growth after 2050; the variants span about 1.9 Gt in 2050 | High | Session: fit on the 2011–2023 tonnes and hindcast (task 9), then flag |
| 4 | General productivity: nothing measured | It was the largest step in the precedent study (R23) | High | Session: measure from EXIOBASE's tables (task 19); flag if it re-ranks the list |
| 5 | Aviation and shipping after 2050 | The fastest-growing source in Medium, 1.3 Gt today to 3.8 Gt in 2100; no chunk has looked at it | Medium to high for 2100 | Session (task 17) |
| 6 | How the game states its temperature | The walk gives about 2.5 °C on CO₂ alone; the published 2.8 to 2.9 °C and the story's 3.2 to 3.3 °C include methane, lost aerosol cooling and a more sensitive climate | Medium, for the story | With Nathan |
| 7 | The size of the rest-of-Asia block and its split by GDP | Changes every regional figure and re-bases every tape; little effect on the world | Medium | Session measures in task 1; flag the number |
| 8 | The data-centre ceiling (2.5, 7 or 12% of electricity) and cooling's ceilings by climate | Up to 1 Gt in 2050; cooling is the larger of the two and its ceilings are unsourced | Medium | With Nathan for the central values |
| 9 | Electric vehicle sales by region | Road transport is a 3.6 Gt lever; the regional table is mostly estimates | Medium | Nathan downloads the IEA file; then session |
| 10 | What WEO 2026 changes (19 November) | Every IEA figure in the plan is from the 2025 edition | Medium | Session reads it (R8); flag what moved |
| 11 | Where "other transformation" sits in the sector check, and China's 2023 jump in it | A 1.7 to 2.3 Gt group that can make power or fuel supply look wrong | Medium, for the hindcast | Session, before fitting (task 5) |
| 12 | The hindcast pass mark | The numbers proposed are a judgement; they gate when the game can use the 2050 world | Medium | With Nathan, when he makes the Q10 call |
| 13 | The fossil plant stock by age | Needed for electricity built from demand and supply (task 10); the unit data is behind a form | Medium, later | Nathan reads the form's licence; else the open summary sheets |
| 14 | How fast heating electrifies after 2050 (0.3 to 1.5% a year) | Buildings at 0.9 or 2.3 Gt in 2100 | Low to medium | Flag the range |
| 15 | The engine's learning exponents against Way's | Forward costs of wind and solar; little effect on CO₂ | Low to medium | Session checks before task 6 |
| 16 | Fusion's cost and build pace; the shape of the high paths for capture and removal | Tiny in the baseline. They set how much room a tape has | Low for the baseline, medium for the tapes | Flag when the tapes are designed |
| 17 | Floor area per head by region; urban and rural spending outside the EU; a stated baseline diet; import shares in 2011 against 2019 | Each under about 0.5 Gt for the world | Low | Session, at the task that needs each |
| 18 | The 2011 steel values read from a PDF; India's revised cement figures | The base year of the tonnes | Low | Session checks by eye before committing |
| 19 | Licences not yet read (the list under *To read in a browser*), and the source register in the design doc, which predates the licences read on 14 and 15 November | No effect on results; each is needed before the commit that uses the source | Low | Nathan, a few minutes each; session updates the register |

---

## Handoff, 2026-11-14 (fourth session: the wide survey)

*Superseded as the place to resume by the fifth session's handoff above. Its findings
stand, except where Research results corrects them.*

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

**A choice inside this (Q18).** A named assumption can carry our own view in its *central*
value, or only in its *range*. If the central values stay with the published path, the
baseline can still be set beside Medium and the differences are few. If a central value is
ours (say fusion from 2060), the baseline leaves Medium from that year and the comparison
has to explain it.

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
   Needs R5, R6. *Note, 2026-11-14 (R5, R6):* expect the hindcast to move by about
   0.15 Gt, not by the 3.5 Gt excess. The task is still worth doing for the years after
   2025 (about −1.5 Gt in 2050), and the before-and-after figure will show how little of
   the excess the shares explain. The forward rule is in R6's result.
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
| R25 | Carbon capture, storage and removals: how much Medium and the IEA's scenario carry by 2050 and 2100, in which sectors, and what a central path and a range would be (added 2026-11-14) | Standard | 15 |
| R26 | The US EIA's end-use file of energy by sector, fuel and country: where it comes from, whether it can be committed, what it covers (added 2026-11-14, found while doing R12) | Standard | 11, 12, 18 |
| R27 | Way et al. 2022: what its scenarios give for solar and wind's share and the fossil share of electricity in 2050 and after, set beside the IEA's 30% and the EIA's 42%; a rule for the pace of clean electricity that agrees with the cost curves (added 2026-11-14) | Strong | 6, 10, 15 |
| R28 | A moderate, conservative baseline for fusion and carbon removal after 2050: what published current-policy pathways carry by 2100, and the feasible-growth literature (added 2026-11-14; follows R15 and R25) | Standard | 15 |
| R29 | Published support for the ceiling on solar and wind's share of electricity: the IEA's technology report and net-zero mix, and studies of high-renewable systems; whether it differs by region (added 2026-11-15) | Standard | 6, 15 |
| R30 | What Medium itself carries for carbon capture, removal and fusion: a handful of world figures from the scenario database (added 2026-11-15) | Light | 15 |

**Status, 2026-11-14 (fifth session, two runs).** Done: R2, R3, R4, R6, R7, R10, R11,
R14, R15, R16, R17, R20, R24, R26, R27, R29, R30 (the last two on 2026-11-15). Partial, with what is missing stated in its
result: R1 (the licence was then read by Nathan), R5, R9, R12, R13, R18, R19, R21, R22,
R23, R25, R28. Waiting for 19 November: R8.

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

## Open questions, with defaults

Work proceeds on the default. None of these blocks task 1. "Undo" is how hard it is to
change course later.

| # | Question | Default | If decided differently | Undo |
|---|---|---|---|---|
| Q1 | Seven regions or 49 | Seven, with inputs kept by country so 49 can be switched on | Published walks at 49: longer runs, and the reliability check must be redone at 49 | Easy while inputs stay by country |
| Q2 | The hindcast pass mark | As proposed in the design: in each major sector the residual is smaller than the effect of the tapes acting on it. For the crude step, fit on 2011–2019 and test on later years | A numeric mark (say within 10% by sector) would be simpler to check and stricter in small sectors | Easy |
| Q3 | **Decided 2026-11-14:** the OECD file is fetched, not committed, and gives the shape between countries; the world total is scaled to Medium's GDP; the IEA's printed rates are the committed fallback. GDP after 2025 | The OECD's long-term scenarios if R1 finds the licence open; otherwise WEO 2025's printed regional rates to 2050 and a stated rule after. Either is checked against Medium's citable totals | (b) population times a stated income path: more work, fully our own. (c) ask IIASA: slow, and exact SSP2. The OECD path is about 6% below Medium's world GDP in 2050 and about 18% below in 2100 | Easy: one input table |
| Q4 | **Changed 2026-11-14:** the IEA's scenario is the default source for a lever and no longer the only guide; see *Decided*. CPS and Medium differ by about 5 Gt in 2050. Which do the levers follow | CPS, lever by lever, as decided on 2026-11-12. The difference from Medium's marker is reported and explained, and the walk is not tuned | Following Medium's marker lever by lever means a few of its figures entered by hand under a cite-only licence, and a baseline about 5 Gt lower in 2050 | Moderate: every lever's forward rows |
| Q5 | A crude intensity step fitted to the record (task 5) | Accept it as a `placeholder` for the first milestone. No tape reads a world that depends on it | Without it the rough walk overshoots 2050 by tens of Gt and says little | Easy: the step can be left out |
| Q6 | **Decided 2026-11-14:** the test for committing stays strict; permissive data is fetched (tier 2). Sources that are free to use but not under one of the four named licences: IRENA, UNdata, FAOSTAT (CC BY 4.0 with added terms), CEPII's Etalab 2.0, the US EPA | Keep the test strict. US Government public-domain data passes; the rest are cited, a few figures by hand | Loosening would admit FAO food balances and UN energy statistics as committed tables | Loosening is easy. Tightening is not: the history is permanent |
| Q7 | Rounded figures derived from EDGAR's CO₂ and from WEO 2025's Annex A appear in this plan | Leave those already written as cited facts; from task 5 the sector check uses CEDS, and Annex A figures are kept to a handful, rounded | Removing them means restating the sizes from the report body only, which is coarser | Easy going forward; history stays |
| Q8 | The electricity mix moves by change ratios (built) | Keep | `base_year=None` restores the old behaviour | Easy |
| Q9 | The temporary electricity-use step | Held at its 2025 factor in the first milestone; replaced by task 10 | — | Easy |
| Q10 | **Nathan's call, to be made later (2026-11-15).** When the 2050 world may replace the two scalars | When the pass mark is met in Europe and Central Asia's sectors and world CO₂ in 2050 is inside the range of the seven Medium runs (29 to 38 Gt) | Earlier: tapes rest on a rough world. Later: tapes stay on two scalars for longer | Moderate: every tape is re-based |
| Q11 | Electricity built from demand and supply, fossil filling the gap | Yes, at task 10; a share path until then | A fixed mix cannot show what data centres or electric cars do to the fossil exit | Moderate |
| Q12 | Data centres | The IEA's base case in the baseline; its high case and a run-on to 2050 as sensitivities | — | Easy |
| Q13 | Urban and rural households | Not built until the game asks | — | Easy |
| Q14 | **To be decided when that work is planned (2026-11-15).** Tapes after 2050 | Scaled along the baseline's intensity path. Medium's flat total after 2050 suggests the scaling is mild | Re-solving at each snapshot is exact and multiplies the export job | Moderate |
| Q15 | Africa and the Middle East are one game region and very different in every source | Keep the region; keep their inputs separate, by country | — | Easy |
| Q16 | **Decided 2026-11-15:** cooling is a named assumption. Cooling is not one of the thirteen steps | Treat it inside step 7 (task 12) | A step of its own if the first milestone shows it matters | Easy |
| Q17 | **Partly decided 2026-11-15:** cooling and heating electrification are named; fusion and removal carry a small amount above zero. The amounts remain. Which assumptions are named (added 2026-11-14) | The five in [the candidates table](#one-trajectory-to-2100-and-the-assumptions-we-name): data centres, fusion, solar and wind cost, electric vehicles, carbon storage | Each one added is a ledger row with a range and a line in the sensitivity report; each one dropped becomes a background row | Easy |
| Q18 | **Decided 2026-11-14:** our view goes in the central value. Does a named assumption carry our own view in its central value, or only in its range | Only in the range: central values follow the published path, so the baseline still sits beside Medium | Our own central value moves the baseline away from Medium from the year it bites, and every tape is scored against that world | Moderate: the baseline and the tape table are rebuilt |
| Q19 | **Decided 2026-11-15, replacing 2026-11-14:** the OECD path is used as it comes, with its median damage. Does the baseline's GDP include damage from the warming it causes (added 2026-11-14, from R1) | No damage, as in Medium: if the OECD path is used, take `BAU1` and say that it carries the median damage curve, and check its world total against Medium's | The high-damage case lowers world GDP 17% by 2100, and emissions with it. A damaged baseline is a different argument for the game to make | Easy: one input table |
| Q20 | **Decided 2026-11-15:** split the rest-of-world blocks by GDP, after measuring. Our South Asia is India alone, and Pakistan, Bangladesh and Central Asia sit in South East Asia and Pacific, because the rest-of-Asia block is assigned whole to one region (added 2026-11-14, from R3) | Do the measurement the backlog asks for ("Split EXIOBASE's rest-of-world blocks") during task 1 and decide then. Until the split is done, say that South Asia is India wherever a regional figure is shown, and compare with Medium by region only for the five that line up | Splitting the block by population or GDP gives a real South Asia and puts Central Asia in Europe and Central Asia. It moves every regional result and re-bases every tape | Moderate: every tape is re-based, as the walk already requires |
| Q21 | How many of Medium's figures may be entered by hand under IIASA's licence (added 2026-11-14, from R3) | 28 world figures, each with its source; regional figures only in reports, not committed | 43 with the five clean regions. The licence allows "parts" and forbids "a substantial portion" | Easy |
| Q22 | **Leaning, 2026-11-14:** take the pace of solar and wind from Way et al. 2022, the paper the cost curves already rest on, so the two agree. R27 has done this; the choice it leaves is Q29. Two official frozen-policy outlooks put the fossil share of electricity in 2050 at 30% (IEA) and 42% (US EIA) (added 2026-11-14, from R7) | The IEA's world figures are the central path, as decided on 2026-11-12; the EIA supplies the regional shape and its cost cases the range | Treating clean electricity's pace as a sixth named assumption would put the widest spread in the walk in front of the player | Easy |
| Q23 | Is China's high investment only "growing fast", or also "building too much" (added 2026-11-14, from R6) | Growth only: the share falls because growth falls, to about 26% of GDP in 2050 | If the excess the IMF describes also unwinds, about 22% and roughly 1 Gt less CO₂ in 2050; if it is propped up, about 31% | Easy: one ledger row per region |
| Q24 | The electric share of car sales by region to 2100 (added 2026-11-14, from R12) | The IEA's frozen-policy world figures as the centre, shared out by region as drafted in R12's note, once the 2025 data file has been downloaded by hand and the regional starting values checked | The high case (the IEA's stated-policies path: Europe near 100% by 2040, the USA 50% by 2035) and the low case (the USA and Latin America flat) bracket it | Easy: ledger rows |
| Q25 | How far to trust the slowdown after 2050 (added 2026-11-14, from R17) | Keep it: rules that slow by themselves, checked against CO₂ per unit of GDP falling 1.6% a year. The ceiling on solar and wind's share (75%, range 60 to 90%) is run as a sensitivity | A higher ceiling is the single change that most lowers 2100 CO₂. Frozen policy does not mean frozen technology | Easy |
| Q26 | A public-domain US Government file whose sector split is estimated from the IEA's paid balances (added 2026-11-14, from R26) | Local check only, like EDGAR's CO₂: nothing derived from it is committed | Committing a small regional table of fuel shares would unblock the fuel mix of industry and buildings. It rests on reading the EIA's public-domain statement as covering figures it estimated from another body's data | Loosening is easy; a committed table cannot be withdrawn from the history |
| Q27 | **Decided 2026-11-14:** when it is built. Does steel and cement use stop growing when a country is built, or does it keep rising with income (added 2026-11-14, from R10) | When it is built: production per head heads for a replacement level whatever the income. The high variant is run beside it, and it brackets the IEA's and Medium's 2050 figures | An income curve puts GDP back in charge: about 1 Gt more CO₂ in 2050 and more by 2100 (Medium has 3.0 billion tonnes of steel in 2100; the rule has 1.9). The walk would then agree with Medium on industry and disagree with the stock literature | Easy: parameters in one table |

| Q28 | **Decided 2026-11-15:** yes; the electrification of heating is a named assumption. After 2050, do boilers get replaced by electric heating as they wear out, though the frozen-policy path holds heat-pump sales flat to 2050 (added 2026-11-14, from R13) | Yes, slowly: the fuel share of heating falls 0.8% a year after 2050 (0.3 to 1.5), which gives about 0.9 Gt from buildings in 2100 | Holding it gives about 2.3 Gt. The difference is whether frozen policy also freezes what people buy when the old one breaks | Easy: one rate |
| Q29 | **Decided 2026-11-15:** growing. The ceiling is to rest on a published source (R29). The same number of solar panels each year, or a number that keeps growing (added 2026-11-14, from R27) | Growing, on an S-curve to a ceiling of 75%: about the IEA's level in 2035 and faster after, in line with the paper the cost curves rest on and with the record since 2010 | Level additions (the IEA's frozen-policy case) keep the baseline beside Medium in 2050, with about 3 Gt more CO₂; the growing path then becomes the high bound. The ceiling (60, 75 or 90%) sets 2100: about 23, 11 or 0 Gt from power | Easy: a rate and a ceiling per region |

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

- **Capture, removal and fusion are all zero until 2050** (Nathan, 2026-11-15, later the
  same day). Some of each happens in the second half of the century. This includes
  capture at plants, so the baseline does not take the IEA's 0.27 Gt for 2050; each path
  starts from zero in 2050 and rises to about the 2100 values proposed in R28 (capture
  0.47 Gt a year, removal 0.40 Gt a year, fusion 0.7% of electricity). The shape between
  is set when task 7 writes the rows. The roughly 50 Mt captured today at gas processing
  plants is small enough to leave inside the sector's own emission rate.
- **Solar and wind keep growing; the ceiling rests on a published source** (Nathan,
  2026-11-15; Q29). The amount installed grows each year along an S-curve, as in Way et
  al. 2022, and does not stay level as in the IEA's frozen-policy case. The ceiling is to
  come from the IEA's technology report or a dedicated paper, not from judgement alone
  (R29).
- **The baseline is held to the story's bounds, not to Medium's marker** (Nathan,
  2026-11-15). The game's world reads 3.2 to 3.3 °C. Landing some Gt under Medium is
  acceptable while the result stays inside that picture. For scale: each 1,000 Gt of CO₂
  adds 0.45 °C, with a likely range of 0.27 to 0.63 °C (IPCC AR6, Working Group I). A
  baseline 4 Gt a year lower from 2040 is about 200 Gt less by 2100, or 0.1 °C. The
  uncertainty in how the climate responds to Medium's own emissions is about ±0.5 °C. So
  the temperature the game shows depends far more on that response than on the
  differences between our walk and Medium.
- **Fusion and carbon removal: something above zero, and small** (Nathan, 2026-11-15;
  Q17). It need not be much, the less so if Medium plans none. If Medium, or failing that
  SSP2, carries a figure, use it (R30). The purpose is a starting point above zero to
  experiment from, in the documentation here and in the game's tapes.
- **Cooling and the electrification of heating are named assumptions** (Nathan,
  2026-11-15; Q16, Q17, Q28). After 2050 boilers that wear out are replaced by electric
  heating at a stated rate. That continues what the last fifteen years show: the
  technology got cheaper and people bought it.
- **The OECD's GDP path is used as it comes, with its climate damage** (Nathan,
  2026-11-15; Q19). This replaces the entry of 2026-11-14 below: since every OECD case
  carries damage, it is left in and not scaled away. The median case (`BAU1`) is the
  path. Its world GDP is about 6% under Medium's in 2050 and 18% under in 2100, which
  the comparison table has to show. Scaling it to Medium's world total remains a
  one-line option.
- **The rest-of-world blocks are split across game regions by GDP** (Nathan, 2026-11-15;
  Q20), after the measurement the backlog asks for. Published work does the same.
- **Left for later.** When the game starts using the 2050 world (Q10) is Nathan's call,
  to be made later. Whether tapes after 2050 are scaled or re-solved (Q14) is decided
  when that work is planned.
- **Medium supplies population and GDP; the technology assumptions may be ours** (Nathan,
  2026-11-14, evening). What was wanted from Medium is its people and its economy. The
  walk does not have to match Medium's or the IEA's frozen-policy figures lever by lever.
  Where an assumption of our own is well supported it goes in the baseline, and the
  result is judged by whether it stays inside a realistic range of published pathways
  (the seven Medium models span 29 to 38 Gt in 2050 and 26 to 44 Gt in 2100), not by
  whether it reproduces the marker. This loosens the "Current Policies, lever by lever"
  rule of 2026-11-12: the IEA's scenario remains the default source for a lever, and is
  no longer the only guide. It settles Q18 (our view goes in the central value) and Q27
  (steel and cement level off when a country is built), and changes Q4's default.
- **Unproven technologies: none by 2050, then a moderate, conservative amount** (Nathan,
  2026-11-14, evening). For fusion and carbon removal the baseline carries nothing by
  2050 and then enough to be credible by 2100, no more than published expectations. The
  people in the game's 2050 do not know this. The tapes are then about raising the odds
  of more by investing. This sharpens the decision of 2026-11-12 that unproven
  technologies get a central path. The amounts are still to set (Q17); R15's proposed
  central path starts in 2045 and should move later.
- **"Central" and "range", as used in this plan.** The central value of a named
  assumption is what the baseline world uses. Its low and high values are the plausible
  bounds either side: they are what the sensitivity report shows, and they mark out the
  room a tape has to move the world in.
- *Superseded on 2026-11-15, above: the OECD path is used with its damage.* **No climate damage in the baseline's GDP** (Nathan, 2026-11-14, evening; Q19). It is
  not needed, and it is circular in a game about acting on the climate. Consequence for
  task 1: the OECD's path carries damage in every case, so it is used for the shape
  between countries and scaled to Medium's world GDP, which a few cited figures give.
- **The OECD's data is fetched, not committed** (Nathan, 2026-11-14, evening; Q3, Q6).
  Read in a browser the same day, the OECD's terms say under *Permitted Use*: "you can
  extract from, download, copy, adapt, print, distribute, share and embed Data for any
  purpose, even for commercial use. You must give appropriate credit to the OECD", and
  ask that the same acknowledgement be passed on in any sub-licence, "except where
  additional restrictions apply". That is permission in substance, like IRENA's, and it
  is not one of the four licences the test names. So the file stays out of git: the
  repo gives the download instructions and the OECD's citation form, and a job builds
  the table locally. See [How data is held](#how-data-is-held-four-tiers-proposed).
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
