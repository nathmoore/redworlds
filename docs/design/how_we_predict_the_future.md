# How we predict the future

This page has two halves. The first explains, in plain terms, how Red Worlds predicts the
world's emissions if nobody intervenes: the scenario it follows, the world that gives in
2050, the factors that drive it, what the curve looks like so far, and how tonnes become
degrees. The second half, from [The picture](#the-picture) on, is the reference: every
input the walk reads and every assumption it makes, with the direction each one is likely
to push the answer.

The method and the plan for the steps not yet built are in
[`baseline_walk.md`](baseline_walk.md); the argument behind each simplification is in
[`assumptions.md`](assumptions.md).

**Keeping this current.** This page is updated in the same commit as any change to a step,
an input table or a default. A step that exists in code and not in the tables below is a
bug in this page.

**Status, 2026-12-24.** Seven of thirteen steps are built, each at least in a simple version: economy size, spending mix,
electricity, road transport, buildings, industry, and aviation and shipping. Data centres are inside electricity. Every use of
fuel follows the record to 2023 or is checked against it, and then a rule with a driver. The walk runs to
2100 (see [The walk to 2100](#the-walk-to-2100-three-runs)): 33.3 Gt in 2050 and 29.3 in 2100. Under a tenth of its fall from
growth alone rests on the placeholder, the crude intensity step. The steps not yet built, and the named
assumptions, are each stated in a ledger row (see
[The steps stated, not built](#the-steps-stated-not-built)). The game's tapes
are solved on the walked worlds of the year it opens in and of later years (see [assumptions](assumptions.md)).

## How we predict the future

**We do not forecast. We write down a story and work out what it emits.** The model starts
from a detailed picture of the world economy in 2011. Each real-world trend that changes
emissions is written down as a number with a source, and applied one at a time. After each
one the economy is re-solved and the emissions are read off. We call this the *walk*. A
trend that is not written down does not happen: in that respect the world stays as it was
in 2011.

**The walk runs over the past first.** From 2011 to 2025 every trend is set to what was
observed, and the result is compared with measured emissions. Only a walk that can
reproduce the years we have records for is trusted with the years we do not.

**For the future, the story is "what we are doing now, carried forward".** The next section
says where that story comes from.

### The scenario: current policies, carried forward

The world's climate modelling centres agree a shared set of futures to simulate. The
current set, for the round called CMIP7, has seven
([Van Vuuren et al. 2026](https://doi.org/10.5194/gmd-19-2627-2026)), named for how their
emissions move: from *High*, through *Medium*, to *Very Low*. The walk follows **Medium**.

Medium answers one question: what happens if the world keeps doing what it is doing now? It
has two layers.

**People and the economy follow "middle of the road".** This is the second of five
storylines researchers share for how society might develop, the Shared Socioeconomic
Pathways ([O'Neill et al. 2017](https://doi.org/10.1016/j.gloenvcha.2015.01.004);
[Riahi et al. 2017](https://doi.org/10.1016/j.gloenvcha.2016.05.009)). In our words, SSP2
says:

> The world carries on much as it has. Social, economic and technological trends do not
> break sharply from their historical patterns. Incomes grow, unevenly: some countries
> make good progress and others fall short. Population growth is moderate and levels off
> in the second half of the century. Economies slowly use less energy and fewer resources
> per unit of output, and fossil fuel dependence eases without ending. Institutions work
> toward sustainability goals and make slow progress. Inequality improves only slowly.

Its numbers were updated in 2024 and 2025. World population peaks at about 10.1 billion
around 2080 and is about 9.9 billion in 2100
([KC et al. 2024](https://doi.org/10.5281/zenodo.7767425)), close to the United Nations' own
projection of a peak near 10.3 billion in the mid-2080s (*World Population Prospects
2024*).

**Climate policy stays where it was in 2025.** Only policies actually being implemented
count. Pledges and net-zero announcements that no law or budget yet backs are left out.
Those policies stay in place for the century and no new ones are added. Technology is still
allowed to improve on its own trend, so solar panels and batteries keep getting cheaper
(Van Vuuren et al. 2026, §3.3).

Three things make this the right world to measure an intervention against:

- **It contains no intervention.** Fossil and industrial emissions level off and drift
  down, from about 40 Gt of CO₂ a year today to about 33 Gt in 2100. They never turn
  toward net zero. Any turn is
  something a tape does.
- **It gives credit for what has happened.** The older scenario sets included worlds with
  no climate policy at all and a very high emissions case. CMIP7 dropped both, because
  cheap renewables, existing policy and recent emission trends have made them implausible.
- **It is neither the best case nor the worst.** Its authors say it should not be read as
  the most likely future either. It is a benchmark: the consequences of the present
  course.

What Medium leads to, from a simple climate model run across the range of how the climate
might respond (Carbon Brief's
[explainer](https://www.carbonbrief.org/explainer-the-cmip7-emissions-scenarios-and-how-they-explore-future-climate-change),
2026, using the published scenario data):

| | Medium |
|---|---|
| CO₂ emitted, 2024 to 2100 | about 2,800 Gt, of which about 2,650 Gt fossil and industrial and the rest from land use |
| Warming passes 2 °C | around 2050 |
| Warming in 2100 | 2.9 °C, with a range of 2.2 to 3.9 |
| After 2100 | still rising; settles near 4 °C if emissions reach net zero during the 2100s (Van Vuuren et al. 2026, §4) |

**Medium is a description we follow, not a dataset we copy.** Each factor in the walk is
set on its own evidence, in the spirit of the two layers above. For clean technology that
means the International Energy Agency's Current Policies Scenario, which uses the same
rule as Medium: only what is already in law. The published Medium pathway is then what the
walk's result is compared with. See
[Reference scenarios](baseline_walk.md#reference-scenarios).

*Until November 2026 this page named the storyline as SSP2 alone and compared it with
SSP2-4.5, the nearest scenario in the previous set. Medium keeps SSP2's people and economy.
What changed is that the policy layer is now stated, and the comparison is with the
current scenario set.*

### The world of 2050

Tapes are played in the walk's 2050, so it helps to say what kind of world that is. None of
this is modelled as an event; it is what the assumptions add up to.

- **Larger and richer, unevenly.** More people than today and higher incomes, with most of
  the growth outside today's rich regions.
- **Cleaner for its size, and not clean.** Each unit of output carries less CO₂ than it
  does now. Total emissions are close to today's.
- **About 2 °C warmer than before industry.**
- **It has been trying.** The policies of 2025 were kept. Nothing was rolled back, and
  nothing on the scale of an emergency programme was attempted. People care about the
  environment and expect steady progress to be enough.

That last point is why 2050 is a point of decision. On its present course this world does
not reach net zero. The trade-offs it faces are the ones the tapes are built from:

- **Net zero or not, and how fast.** Medium has a sibling scenario, *Medium-to-Low*, which
  is the same world turning toward net zero from 2040. The walk's 2050 is the world that
  has not turned.
- **Long-lived things are being repriced.** Sea level keeps rising for centuries after
  temperature stops, so coastal land and buildings, and the insurance that covers them,
  depend on where warming ends up and not only on where it stands.
- **Thresholds lie ahead.** Medium's path beyond 2100 passes the central estimates for the
  dieback of part of the Amazon (about 3.5 °C) and for collapse of the Atlantic overturning
  circulation (about 4 °C), both with wide ranges
  ([Armstrong McKay et al. 2022](https://doi.org/10.1126/science.abn7950)).
- **Carbon removal is a promise, not yet a capacity.** Every lower scenario in the set that
  brings temperature back down relies on removing CO₂ from the air on a scale that has not
  been built (Van Vuuren et al. 2026, §4). Investing in it competes with everything else.
- **Building, swapping, or using less.** Scenario sets like this one mostly describe
  cleaner supply for the same services. Using less is the alternative they say least
  about, and it is one of the game's three kinds of tape (BUILD, SWAP, REDUCE).

The engine does not model sea level, tipping points or politics. It supplies tonnes. What a
game makes of them is the game's business.

### The factors

The walk's thirteen steps, grouped by what they do to emissions. Bold steps are built.

| What changes | Steps | Direction |
|---|---|---|
| **How much is bought** | **1 Economy size**: more people, higher incomes | Up, strongly. The engine of the whole curve |
| **What is bought** | **2 Spending mix**; 3 Food and diet | Small on the world total; shifts which products and regions |
| **How things are made** | 4 General productivity; **8 Industry energy**; 12 Capital | Down. The largest brake in Cap et al. 2024's test of leaving each step out |
| **Where energy comes from** | **5 Electricity mix**; **6 Road transport**; **7 Buildings** | Down. Clean power, then moving cars and heat onto it |
| **Smaller sources** | **9 Aviation and shipping**; 10 Methane and nitrous oxide; 11 Data centres | Mixed |
| **Where things are made** | 13 Trade | Moves emissions between regions more than it changes the total |

The whole baseline is a contest between the first row and the rest: growth pushes
emissions up, and cleaner, leaner production pulls them down. General productivity
(step 4) has no step of its own: what it does to CO₂ is inside each use of fuel's yearly fall.

### What the curve looks like so far

The model reports fossil and industrial CO₂ here, which is what the observed record
measures best. Other gases (CO₂e) are carried in the table and join the comparison when
step 10 is built; until then the tapes hold them at their 2011 rate per unit of output.

| Year | Growth only | With electricity | Every step | Observed |
|---|---|---|---|---|
| 2011 | 32.5 Gt | 32.5 Gt | 32.5 Gt | 34.5 Gt |
| 2015 | 37.6 | 36.4 | 34.0 | 35.5 |
| 2019 | 43.4 | 41.0 | 35.9 | 37.1 |
| 2025 | 51.8 | 47.4 | 37.0 | 39.0 |

"With electricity" is economy size, spending and the two electricity steps. The last column adds
steel and cement by tonnes and every use of fuel. Most of those are set to the record to 2023, so only power, steel and cement, and fuel supply
are tested by it. What stands out (the bullets describe the first
four steps unless they say otherwise):

- **If the world had only grown, emissions would be up 60% since 2011. They are up 13%.**
  The world economy grew 48% and population 16%. The gap between 60% and 13% is the work
  done by everything other than growth, and it is the thing the walk has to explain.
- **Growth happened in the carbon-heavy places.** Emissions under growth alone rise faster
  than the world economy (60% against 48%) because Mainland East Asia and South Asia more
  than doubled their economies, and the growth fell where each unit of output emitted more
  than the world average in 2011.
- **Each unit of world output now carries about a quarter less CO₂ than in 2011.** That
  is what "cleaner, leaner production" has amounted to in fourteen years.
- **Changing tastes barely move the total.** As people get richer they spend relatively
  less on food and more on travel and eating out. That is worth 0.07 Gt in 2025.
- **Cleaner electricity explains about a third of the gap** (4.3 Gt). Wind, solar and
  the retreat of coal in some regions are visible in the result.
- **Electricity use moved in opposite directions.** In Europe and North America each
  unit of output needs about a fifth less electricity than in 2011. In Mainland East
  Asia and in Africa and the Middle East it needs 8% more: those economies electrified
  faster than they grew. The two nearly cancel in the world total (0.15 Gt).
- **Power is now close; the rest is fuel burnt outside power stations.** Set beside a
  sector inventory, the model's power sector follows the record within a few points in six
  of seven regions. Everything else — industry, transport, buildings — grows with the
  economy in the model and barely grew in the record. About 5 Gt of the gap is industry,
  3.5 Gt of it in Mainland East Asia, where industrial CO₂ was flat while the economy more
  than doubled. About 3 Gt is transport, buildings and households' own fuel.
- **The remaining 8.5 Gt is the later steps:** productivity, industry, and
  electrification of transport and heat. Steel and cement by tonnes explains about 3 Gt of it, and
  road transport 1.2 Gt.
  Buildings are worth 1.5 Gt, aircraft and ships 0.5, and other fuel 3.2, most of that Mainland East Asia's and Europe's. With every step the
  walk is 37.0 Gt in 2025, 5% under the record.
- **Three regions hold most of the overshoot.** In 2025 the walk is 5.1 Gt high in
  Mainland East Asia, 2.3 Gt in Europe and Central Asia and 1.1 Gt in USA and Canada:
  about 90% of the regional total. These are the regions where the economy changed most
  in ways the walk does not yet describe. East Asia's economy more than doubled while its
  emissions rose 26%. Europe's and North America's economies grew while their emissions
  fell, by 16% and 8%.
- **Where little but growth happened, growth alone nearly fits.** Africa and Middle East
  lands within 1% of its observed figure, and South Asia is 10% high.
- **The model starts 6% low.** The 2011 table holds 32.5 Gt against 34.5 observed, so the
  two curves cross between 2011 and 2015.

What published work leads us to expect once the walk runs forward: under Medium, CO₂
fossil and industrial emissions fall slowly to about 34 Gt a year in 2050 and then stay
near 33 Gt to 2100, without approaching net zero (Van Vuuren et al. 2026;
Carbon Brief 2026).

The comparison table (`data/baseline/comparison.csv`) holds a small set of published
headline figures that the walk is printed beside: world figures from the CMIP7 Medium
marker run (harmonised or native, as each row says), the IEA's Current Policies Scenario,
and the 1.4 to 1.85% a year band for CO₂ per unit of GDP after 2050. It is hand-entered,
never read as an input to the walk, and never used to adjust it. Boundaries differ (Medium
reports fossil and industrial CO₂, the IEA energy-related CO₂) and are labelled, not
reconciled. `just scoreboard` prints the walk beside it.

### The walk to 2100: three runs

After 2025 GDP and population follow their paths to 2100 and the household basket follows
income per head. Electricity is worked out from need and supply
([step 5](#5-electricity-mix) and [electricity use](#electricity-use)),
and each use of fuel follows its own rule (steps 6 to 9).
The walk is built every fifth year; between snapshots the curve is a straight line.

`just walk-baseline` makes three runs. Run `walk` takes GDP after 2025 from the OECD's
long-term path where that file has been fetched. Run `walk_fallback_gdp` is the same walk on
the committed fallback (the IEA's regional rates to 2050, then 1.6% a year of income per
head), which is what a fresh clone of this repository walks. Run `growth_only` is the frame
every later step is measured against: economy size and spending mix on the OECD path, both
electricity steps held at 2025, and no intensity step. Fossil and industrial CO₂, world, in
Gt:

| Year | `walk` (OECD GDP, fetched) | `walk_fallback_gdp` (committed fallback GDP) | `growth_only` (OECD GDP) | Medium, marker run |
|---|---|---|---|---|
| 2025 | 37.0 | 37.0 | 47.4 | |
| 2030 | 36.8 | 37.2 | 54.9 | 39.1 |
| 2040 | 35.1 | 36.1 | 70.2 | |
| 2050 | 33.3 | 34.7 | 83.9 | 33.9 |
| 2100 | 29.3 | 28.5 | 155.2 | 32.9 |
| Total 2024–2100 | 2,550 | 2,570 | 7,680 | 2,646 |

Run 2026-12-24 with `just walk-baseline` (stamps `f0b8d63131bb`, `7c376e9c9cca` and
`20535452056e`). The same command makes ten more runs, each with
one step left out, and `just scoreboard` prints the walk against the record of 2023, by region
against Medium, each step's weight and the physical check below. Medium's figures are harmonised to
2023 (`data/baseline/comparison.csv`).

- **The walk is level to 2030 and falls slowly after it.** 33.3 Gt in 2050 and 29.3 in 2100 are inside the range of the seven models that ran
  Medium in both years (29 to 38, and 26 to 44), and within 4 Gt of its marker run. The total to 2100 is 2,550 Gt against Medium's 2,646. Nothing
  was tuned to land there, and two paths can agree in total for different reasons: the regions below differ more than the world does.
- **Fossil plants make 24% of electricity in 2050,** where the IEA and Medium have about 30% if policy stays as it is. What sets it is how fast and how far solar
  and wind go, the largest single choice in the walk ([below](#electricity-forward-the-three-ceilings)). If every region slowed to one low speed the share would be 32% and
  the world 35.8 Gt: which of the two is the baseline is an open question ([plan 04](../plans/04-power-pathways.md)).
- **CO₂ per unit of GDP falls 1.49% a year from 2050 to 2100**, at the slow end of the 1.4 to 1.85% a
  year of published frozen-policy pathways. No rule was set to reach it.
- **By region, on run `walk`**, in Gt for 2025, 2050 and 2100: Mainland East Asia 12.9,
  7.2 and 3.4; Europe and Central Asia 5.9, 4.8 and 3.5; USA and Canada 5.5, 4.2 and
  2.7; Africa and Middle East 3.7, 5.1 and 8.5; South Asia 3.8, 6.7 and 7.0; South East
  Asia and Pacific Ocean 3.4, 3.2 and 2.6; Latin America and the Caribbean 1.7, 2.0 and 1.6.
- **The fallback GDP path gives more CO₂ to 2050 and less by 2100,** with much the same total: 34.7 Gt in 2050 and 28.5 in 2100.
- **Growth alone** gives 84 Gt in 2050 and 155 in 2100, and CO₂ per unit of GDP that does
  not fall after 2050. The distance between it and run `walk` is what the steps add up to.
- **8% of the fall from growth alone rests on the placeholder, in 2050 and in 2100.** Left out one at a
  time, the electricity mix is worth 19 Gt in 2050 and 33 in 2100, other fuel 12 and 29, buildings 6 and 18, road transport 6 and 21, the crude intensity
  step 4 and 11, steel and cement 3 and 5, and aviation and shipping 1.5 and 3.6, of a fall of 51 and 126 Gt.
- **Against the record of 2023** the walk is 5% under for the world (36.9 Gt against 38.7), every large region passes its mark, and so do
  all the large sector groups. Three small ones fail: *shipping* is 27% under
  and *rail and pipelines* 16% over (0.05 Gt), both of them there in the 2011 table; *waste* is far over but tiny
  (0.1 Gt). By region, Africa and Middle East (11% under) and Europe and Central Asia (10% under)
  are the furthest out, and both were as far under in 2011, in the table itself.
- **By region against Medium**, the richest regions are higher and South Asia is lower. In 2050 USA and Canada has 4.2 Gt against 2.6 and
  Europe and Central Asia 4.8 against 3.8; in 2100 South Asia has 7.0 against 9.6.

- **Capture and removal are outside the table and not in the figures above.** Taken off, the walk is 33.3 Gt in 2050, 28.5 in 2100 and
  2,525 Gt in total: 12 Gt captured at plants and 10 removed from the air.

**Known weaknesses of this curve.** Each is stated in its step below; together:

1. **The central pace of solar and wind is a choice.** It is halfway between one shared speed and each region's own. That predicts the last few years best, and puts 2035 at the
   IEA's Current Policies level and 2050 nearer its Stated Policies.
2. **Storage sets how far solar and wind go, and nothing yet sets the firm power behind them.** They may reach what the year's
   batteries allow (72% of what other clean supply leaves in 2035, 74% in 2050, 79% in 2100), and the rest stays fossil. Fossil power in 2050 comes out under the IEA's and Medium's (24% against about 30%), so the walk may
   lean low by two or three gigatonnes. What should replace it is [plan 04](../plans/04-power-pathways.md).
3. **Four uses of fuel follow income on curves that lost to "nothing changes" on years held back:** industry, flying, buildings and, by a little,
   heat. They win over longer spans. All were fitted on the past, so a break with the past is not in them.
4. **Most sectors are set to the record to 2023, so matching it there proves little.** What is still tested is power, steel and cement, fuel supply,
   and the size of each group in the 2011 table.
5. **Only the CO₂ row's emission rates move in the walk.** Loading a world for a tape rebuilds CO₂-equivalent as the
   walked CO₂ plus the other gases at their 2011 rates. Those grow with the economy: 12 Gt in 2011, 28 in 2050, 54 in 2100 (leans high).
6. **The fitted rates depend on the other steps,** and must be re-fitted (`just
   fit-intensity`) when another step or its inputs change before 2019.
7. **What people need follows income, not what the walked economy buys.** Electricity, driving, heating, flying and industry's fuel
   read income directly. So a run with the economy-size step left out barely differs in CO₂, and CO₂ per unit of what is bought carries the difference.
8. **Industry leans low beside the IEA,** by about 1.7 Gt in 2050, and flying by 0.4. Fuel supply leans low by 0.9.
9. **Heating barely moves to electricity before 2051,** by choice: the IEA's Current Policies holds
   heat-pump sales flat. If they climb, the walk leans high on buildings and low on electricity.
10. **Money is still spent on fuel that is not burnt.** The fuel steps change what is emitted and not what people buy.
   Refineries emit less for it, and the freed money buys nothing else (leans low).

### Electricity forward: the three ceilings

Run 2026-12-24 with `just forward-electricity` on the default GDP path, every other step as
in run `walk`. World, shares of generation as the walk's table ends up (the rule's own
shares are within three points); generation at the record's scale; power-and-heat CO₂ with
heat plants inside it. Each case moves how much battery there is, the most that is built and the speed:

| Case | Year | Solar and wind | Fossil | Generation, TWh | Power and heat CO₂, Gt | of which heat |
|---|---|---|---|---|---|---|
| Low: storage stops at 2035's level, building at 60% | 2035 | 28% | 46% | 40,600 | 14.9 | 1.5 |
| | 2050 | 39% | 36% | 52,000 | 14.7 | 1.5 |
| | 2100 | 50% | 31% | 80,800 | 17.2 | 1.3 |
| Central: 1.8 hours of battery in 2050, 4 in 2100 | 2035 | 35% | 39% | 40,600 | 12.8 | 1.5 |
| | 2050 | 52% | 23% | 52,000 | 10.2 | 1.5 |
| | 2100 | 65% | 16% | 80,800 | 10.0 | 1.3 |
| High: 4 hours in 2050, 12 in 2100, and faster | 2035 | 38% | 36% | 40,600 | 12.1 | 1.5 |
| | 2050 | 57% | 18% | 52,000 | 8.7 | 1.5 |
| | 2100 | 74% | 8% | 80,800 | 5.6 | 1.3 |

In 2025 power and heat is 13.8 Gt, of which heat 1.5 (2011: 11.3 and 1.4).

**What the ceiling is a share of.** Solar and wind may reach that share of what hydro, nuclear and other clean supply *leave*. The rest of that room is fossil: it
stands in for the firm power that runs when sun and wind do not. Applied to all generation it would
leave Europe and Central Asia and Latin America with almost no fossil power in 2050, with no new policy, because hydro and nuclear already make a large part
of the electricity there.

Beside the published figures, which are a comparison and not a target: the IEA's Current
Policies Scenario has electricity demand of 39,000 TWh in 2035 (ours is 40,600 of generation,
which is larger than demand by the losses, so ours is a little lower), and solar and wind at 35%
in 2035 (ours: 35%). In 2050 it has 31% fossil by the rule's own measure (ours: 24%). Its Stated Policies, where announced plans happen, has 23%. Medium's
marker run has 11.1 Gt from electricity supply in 2050 and a fossil share of 30% in 2050 and 19% in 2100 (ours: 24% and 17%). So the central case is
cleaner to 2050 than a frozen policy, and `just power-pathways` sets a slower one beside it
([plan 04](../plans/04-power-pathways.md)). How far storage goes is still the largest single choice in the walk: 12 Gt between the cases in 2100.

By region in the central case, the fossil share of generation in 2050 and 2100, by the rule: Africa and
Middle East 32% and 19%; South Asia 30% and 21%; South East Asia and Pacific Ocean 29% and 19%;
Mainland East Asia 22% and 13%; USA and Canada 20% and 15%; Latin America and the Caribbean 19% and 17%;
Europe and Central Asia 17% and 14%. In the walked table Europe shows 10% and 7%, because the table books its heat-and-power plants under heat.

**The factor on electricity bought**, against 2011: what a unit of output needs, once each
region has bought what its people need.

| Region | 2025 | 2050 | 2100 |
|---|---|---|---|
| Europe and Central Asia | 0.80 | 0.74 | 0.53 |
| USA and Canada | 0.79 | 0.62 | 0.45 |
| South East Asia and Pacific Ocean | 0.98 | 0.98 | 0.69 |
| Mainland East Asia | 1.15 | 0.94 | 0.54 |
| Latin America and the Caribbean | 1.04 | 1.09 | 0.88 |
| South Asia | 1.00 | 1.35 | 1.02 |
| Africa and Middle East | 1.08 | 1.35 | 1.63 |

Poor regions electrify faster than they grow, and rich ones grow without needing much more
electricity. Europe's fall from 2025 to 2050 is 0.3% a year, under a fifth of its pace since 2011.

### What each named assumption is worth

Each assumption moved to its low or its high case, one at a time, with every other left at its central one.
World CO₂, Gt a year, against the central walk (35.1 in 2040, 33.3 in 2050, 29.3 in 2100):

| Assumption | 2040, low / high | 2050, low / high | 2100, low / high |
|---|---|---|---|
| **Solar and wind**, storage, ceiling and speed together | +3.2 / −1.1 | +4.7 / −1.5 | +7.5 / −4.5 |
| how far storage lets them go | +1.4 / −0.4 | +3.0 / −1.0 | +7.5 / −4.5 |
| the speed alone (low is the *Frozen policy* pathway) | +2.3 / −0.6 | +2.6 / −0.5 | +0.1 / 0.0 |
| **Electric cars and trucks**, extra power from fossil plants | −0.1 / −0.5 | −0.2 / −1.5 | +1.2 / −2.3 |
| on a grid planned for them | 0.0 / −0.9 | −0.3 / −2.9 | +2.4 / −5.5 |
| **Data centres**, extra power from fossil plants | −0.4 / +0.4 | −0.6 / +0.8 | −1.6 / +2.4 |
| on a grid planned for them | −0.1 / +0.2 | −0.2 / +0.3 | −0.4 / +0.5 |
| **Capture at plants** | 0 | 0 | +0.5 / −1.3 |
| **Removal from the air** | 0 | 0 | +0.4 / −0.4 |
| **Heating off fuel**, on a grid planned for it | 0 | 0 | +0.4 / −0.4 |
| **Fusion** | 0 | 0 | +0.1 / −0.2 |
| **How fast solar and wind get cheaper** | 0 | 0 | 0 |

Run 2026-12-24 with `just sensitivity` (walk `f0b8d63131bb`). Regions are in the file it writes.

- **One assumption outweighs the rest.** How far solar and wind go moves 2050 by 6 Gt from end to end and 2100 by 12. It leans one way: far more could
  be lost than gained by 2050, since the central pace is already close to the record's. To 2050 the speed counts about as much as storage; by 2100 only storage does. Most of it is in Mainland East Asia and South Asia.
- **What a new use of electricity does depends on whether the grid saw it coming.** If nobody plans for them, high data centres add 2.4 Gt in 2100. On
  a grid planned for them they add 0.5. Electric cars save more than twice as much on a planned grid. The truth is between the two.
- **Fusion, capture and removal do nothing before 2050 and little by 2100.** All start in 2050 or later, by choice, and grow slowly.
- **Low is not always more CO₂.** The low case for electric cars climbs quickly to 40% of sales and stops, so it is ahead of the central one until after 2050.
- **Cost moves nothing, because the walk does not let it.** How fast solar and wind spread is set by hand and does not respond to their price. That is a gap in
  the model and not a finding about cost.
- **Cooling has no row.** It is inside the curve of electricity against income and cannot be moved alone.

**The outside view: is each path faster than anything on record?** The most electricity added in one year, TWh, world:

| | On record, 2011–2025 | Low, to 2050 | Central, to 2050 | High, to 2050 |
|---|---|---|---|---|
| Solar and wind | 837 | 616 | 967 | 1,096 |
| Nuclear | 112 | 132 | 132 | 132 |

The central path asks for a best year 15% above the best so far for solar and wind, and the high path for 1.3 times it. Nuclear's central path is a little above its best
year since 2011. For capture, history is a warning: 88% of the capacity once planned was never built (Kazlou et al. 2024). This check informs, and caps nothing.

### From tonnes to temperature

The model returns tonnes of CO₂. Temperature comes from one line of arithmetic:

```
warming added  =  0.45 °C  ×  cumulative CO₂ emitted, in thousands of Gt
```

This works because of a well-tested regularity of the climate system: global warming is
close to proportional to the *total* CO₂ ever emitted, whenever and however fast it was
emitted. Two slow processes roughly cancel. The ocean keeps absorbing heat, which delays
warming, and land and ocean keep absorbing CO₂, which lowers its concentration. The ratio
is called the transient climate response to cumulative emissions (TCRE). Its best estimate
is 0.45 °C per 1000 Gt CO₂, with a likely range of 0.27 to 0.63
([IPCC 2021](https://www.ipcc.ch/report/ar6/wg1/);
[Allen et al. 2022](https://doi.org/10.1146/annurev-environ-112320-105050)).

Three things follow:

- **Temperature tracks the area under the emissions curve, not its height.** At today's
  39 Gt a year the world adds about 0.018 °C a year, or 0.18 °C a decade, from CO₂ alone.
  From 2011 to 2025 it emitted about 550 Gt: a quarter of a degree.
- **Warming stops, near enough, when net emissions reach zero.** It does not reverse. This
  is why the game scores cumulative tonnes abated: a tonne not emitted is a fixed sliver of
  warming avoided, wherever and whenever it happens.
- **An error in the baseline becomes an error in degrees.** An overshoot of 8.5 Gt a year,
  the size of the hindcast's gap before the crude intensity step, would overstate warming by
  about 0.3 °C if it were carried unchanged to 2100. This is the reason the hindcast gap must
  be closed, by steps that explain it, before the forward walk is trusted.

**A check this line will face.** Medium emits about 2,800 Gt of CO₂ from 2024 to 2100,
land use included. The line turns that into about 1.3 °C of further warming, where the published figure for
Medium in 2100 implies rather more. Most of the difference is the other gases, described
next. So the scoreboard compares the walk's temperature with Medium's on a CO₂-only
basis, both from 1.27 °C in 2023 plus this line.

What the line leaves out: it covers CO₂ only. Methane, nitrous oxide and the cooling effect
of air pollution add their own warming, which follows different rules (methane's depends on
the rate of emission more than the total). And 0.45 is a best estimate, so any temperature
carries the same ±40% as the ratio. The model itself stops at tonnes; the conversion is
done by whoever uses the result. For how the game uses it, see
[`red_carbon_contract.md`](red_carbon_contract.md).

## The picture

The model holds the world economy of 2011 as a table of who buys what from whom
(EXIOBASE 3.8.2, 200 products, aggregated to seven regions). Emissions come out of four
things multiplied together:

```
emissions  =  emission rates  ×  recipes  ×  what final consumers buy   +  fuel households burn
                   S               A → L              Y                          F_Y
```

- **What final consumers buy (`Y`)** is households, government and investment. Its total is
  GDP.
- **Recipes (`A`)** say what each industry buys to make one unit of output. Solving the
  table turns them into the full supply chain behind each purchase.
- **Emission rates (`S`)** say what each industry emits per unit of output.
- **Fuel households burn themselves (`F_Y`)**: petrol in cars, gas in boilers.

The walk changes those four things, one named real-world trend at a time, and re-solves.
Nothing is forecast by the model itself. A trend that is not written down as a step does
not happen: the world stays as it was in 2011 in that respect.

## What the walk believes throughout

These hold for every step, built or not.

| Belief | What it means | Where it pushes the answer |
|---|---|---|
| Constant 2011 prices | A euro buys the same physical amount in every year. Solar that became four times cheaper still costs its 2011 price | Understates how far cheap technologies spread on their own |
| No price response | Nobody buys more of something because it got cheaper, or less because it got dearer | Misses direct rebound, and substitution away from costly fuels |
| Linear recipes | Twice the output needs twice of every input. No economies of scale, no capacity limits | Small over the hindcast; grows with the horizon |
| Each buyer keeps its 2011 suppliers | A region whose demand grows pulls production from where it did in 2011 | Misses the shift of manufacturing between regions since 2011 |
| The size of each economy is set, not predicted | GDP is an input. A step that changes what is bought never changes how much is earned | By design; REDUCE tapes are the exception and state their GDP effect |
| One household per region | A region's households are one average buyer | Hides the spread between rich and poor, urban and rural |
| Annual totals | No hours, seasons, storage or dispatch | Cannot show how hard a wind-and-solar grid is to balance |
| Fossil and industrial CO₂ only in the check | Land-use emissions are outside the table | Diet and land steps will read lower than in the food literature |

Source for the method: the change-ratio approach of De Koning et al. 2016, Wiebe et al. 2018
and Cap et al. 2024.

## The steps that exist

Applied in this order. "Lands in" is the one part of the table the step is allowed to change.

### 1. Economy size

| | |
|---|---|
| **Says** | Each region's economy is as large as its real GDP says it was |
| **Lands in** | `Y`: every final-demand column of the region, by one factor |
| **Input** | Real GDP and population by country and year, summed to regions on load: `data/baseline/economy.csv`. Yearly to 2025, five-yearly from 2030 to 2100 |
| **Source** | To 2025: World Bank World Development Indicators, NY.GDP.MKTP.KD and SP.POP.TOTL (CC BY 4.0). After 2025, population: KC 2026, SSP2 (CC BY 4.0). After 2025, GDP: the OECD's long-term scenarios, case `BAU1`, where that file has been fetched (`data/oecd/economy_gdp.csv`, not committed); otherwise IEA WEO 2026 Table 2.1 to 2050 (`data/baseline/gdp_growth_outlook.csv`, CC BY 4.0) and a stated rate after |
| **Code** | `engine/economy.py`, `jobs/prepare_economy.py` (`load_economy` names the GDP path used) |
| **Assumes** | Households, government and investment all grow at the GDP rate. Growth at market exchange rates. Taiwan follows the rest of Mainland East Asia. After 2025 each country keeps the World Bank's 2025 level and follows its source's growth from there. A country an outlook does not show follows its region less the countries shown. On the fallback, income per head grows 1.6% a year in every country after 2050 |
| **Bias** | Run alone it overshoots, because nothing else has changed: 52 Gt for 2025 against 39 observed. After 2025 see below |

**What GDP after 2025 rests on, and which way it leans.**

- *The OECD path carries climate damage* (its median damage curve). Its own world GDP,
  weighted at purchasing power parity, grows by a factor of 1.80 from 2025 to 2050 and 3.60
  to 2100: 5.5% and 18% under Medium's 1.91 and 4.39. It leans low against Medium, by
  design of the source.
- *Summed at market exchange rates, as the table is, growth is slower.* The same paths,
  weighted by each country's 2025 GDP in constant dollars, give the world a factor of 1.68
  to 2050 (fallback: 1.82), because slow-growing rich economies weigh more at market rates.
  This is the factor the walk applies.
- *Mainland East Asia is flat after 2050 on the OECD path* (−0.1% a year): China's GDP in
  2100 is 3% under its 2050 level, while the region's population falls by almost two-fifths. The fallback gives
  the region +0.6% a year.
- *The fallback's single rate after 2050 leans high for slow economies and low for fast
  ones.* 1.6% a year of income per head is Medium's world rate; applied to every country it
  lifts Europe and North America above their rate before 2050 (Europe and Central Asia
  1.4% a year to 2050, 1.5% after) and cuts India's. Its rows are marked `placeholder`.
- *The 2025 seam keeps the record.* Population follows KC's growth from the World Bank's
  2025 level, which is 0.8% above KC's own 2025 for the world. World population is 9.67
  billion in 2050 and 10.0 in 2100 (KC as published: 9.59 and 9.89).

| Path | World GDP, 2025 → 2050 | Annual rate, to 2050 | after 2050 | World population 2050, 2100 |
|---|---|---|---|---|
| OECD `BAU1` (fetched) | × 1.68 | 2.1% | 1.3% | 9.67, 10.0 billion |
| IEA rates, then 1.6% per head (fallback) | × 1.82 | 2.4% | 1.4% | same |

Market-rate sums of the country rows in `economy.csv`. Regional figures are printed by
`just prepare-economy`.

### 2. Spending mix

| | |
|---|---|
| **Says** | As income per head rises, households spend a smaller share on food and a larger share on travel, eating out and communication |
| **Lands in** | `Y`: the household column only, total unchanged |
| **Inputs** | Income elasticity by region and consumption category, and the product-to-category map: `data/baseline/income_elasticities.csv`, `data/concordances/exiobase_to_consumption_category.csv`. Income per head: real GDP over population, from `economy.csv` |
| **Source** | Bjelle et al. 2021, supplement (CC BY 4.0): elasticities estimated on EXIOBASE itself for its 49 regions and fifteen categories, 1995–2011. Formula: Cap et al. 2024, Eq. 1 |
| **Code** | `engine/spending.py`, `jobs/prepare_spending.py` |
| **Formula** | spending on a product × (1 + elasticity × change in income per head), then the basket is rescaled to its old total |

What it assumes, and which way each assumption leans:

- **Elasticities stay at their 2011 values.** In reality they drift as a region gets richer:
  food's falls further, and luxuries become ordinary. Over fourteen years this is minor.
  Over ninety it is not, and the step needs a saturation rule before it is used past 2050.
- **Fifteen categories, not 200 products.** Every product in a category moves together. One
  category, *Housing, real estate, water, gas, electricity and other fuels*, holds 97 of the
  200 products, including every fuel and every kind of electricity, with an elasticity
  close to one everywhere. So this step barely moves household energy use, which is where
  most household emissions are. Diesel is filed there too, as a heating fuel; petrol is
  under transport.
- **A game region's elasticity is an average of its members'**, weighted by what each
  spends on the category. Exact if members' incomes grow at the same rate.
- **Income per head is GDP per head.** The share of GDP that reaches households is held
  fixed.
- **Fuel burned by households follows their total spending**, which this step leaves alone,
  and not the share of it spent on fuel. Transport fuel has an elasticity of 1.2 to 1.6, so
  household direct emissions are slightly understated where incomes grew fast.
- **Government and investment keep their 2011 mix.**
- **Odd values are kept as published.** USA and Canada has 2.3 for fresh produce and 0.1
  for meat and dairy; the paper notes the United States as an outlier. They are not
  smoothed, because a smoothed figure would no longer be the cited one.

A check on the input: a household's budget shares times their elasticities must sum to one
(an extra euro is spent somewhere). The committed table gives 0.98 to 1.03 by region.

### 5. Electricity mix

| | |
|---|---|
| **Says** | Each source of a region's electricity has grown or shrunk as it was observed to |
| **Lands in** | `A` and `Y`: which electricity products every buyer in the region takes its kWh from. For wind and solar also `A` and `S` of the product itself: what it buys and emits |
| **Inputs** | Observed generation by region, year and source: `data/baseline/electricity_generation.csv`. Installed wind and solar capacity from 2000: `electricity_capacity.csv`. Cost and performance of wind and solar: `technology_costs.csv`. After 2025: `electricity_forward.csv`, and fossil plant by year built, `fossil_capacity.csv` |
| **Source** | Ember yearly electricity data (CC BY 4.0). IRENA, *Renewable power generation costs in 2024* (a few cited figures). Wiebe et al. 2018, SI Table SI1 (CC BY 4.0). Way et al. 2022 (CC BY 4.0). IEA, *World Energy Outlook 2026* (CC BY 4.0) |
| **Code** | `engine/electricity.py`, `engine/plant_stock.py`, `engine/technology.py`, `jobs/prepare_electricity.py`, `jobs/technology_recipes.py`, `jobs/electricity_forward.py` |
| **Formula** | For a source the table holds: its 2011 TWh in the table × observed TWh in the year ÷ observed TWh in 2011. For a new source, and for wind and solar: observed TWh × the share of 2011 generation the table shows. Shares of the total are then applied to every buyer's kWh |

What it assumes, and which way each assumption leans:

- **Kilowatt-hours are conserved, not money.** A buyer keeps its kWh and changes its sources.
- **Change is taken from the record; the starting point from the table.** The table shows
  only two-thirds of Europe and Central Asia's 2011 generation, because heat-and-power
  plants are booked under steam. Each source moves by its observed ratio from whatever the
  table holds. So the hidden plants are not double-counted, and they are not walked
  either: their emissions follow GDP. Leans high for Europe.
- **Coal, gas, nuclear and hydro are as the 2011 table describes them.** No efficiency
  gain within a technology.
- **Wind and solar follow a fleet recipe.** No direct emissions. Purchases per kWh are one
  twenty-fifth a year of what each unit in the fleet cost to build, plus running costs,
  spent on the products Wiebe et al. 2018 name. One world cost per build year: IRENA's
  2010 and 2024 averages joined by an experience curve on world capacity (31% cheaper
  per doubling for solar, 26% for wind, to 2024; after 2024, 20% and 13%, the rates of
  Way et al. 2022). Regional cost differences are averaged away;
  offshore wind and rooftop solar are costed as onshore and utility-scale. Leans low on
  their supply-chain emissions where plant was dearer than average.
- **The few technologies still without a usable column** (bioenergy and geothermal in some
  regions) are represented by a stand-in of the same class: under 2% of generation.
- **After 2025, clean supply is given and fossil plants make the rest**
  (`jobs/electricity_forward.py`, numbers in `data/baseline/electricity_forward.csv`). How
  much electricity a region needs is the [electricity use](#electricity-use) step's business.
  To meet it:
  - *Solar and wind* take a share of what the other clean sources leave. It follows an S-curve from the region's 2025
    share, at a rate halfway between one shared by all (0.12 a year) and the region's own since 2015 (0.13 in Europe to
    0.24 in Latin America), toward what they can supply with that year's batteries: 0.9 hours of average use in 2035, 1.8 in 2050
    and 4 in 2100, which allow about 72, 74 and 79%. Each region has its own figures, 72 to 77% in 2050. The rest stays fossil: firm power for when
    sun and wind stop. They keep their 2025 split, although solar has
    grown about twice as fast as wind since 2015.
  - *Nuclear* follows the IEA's Current Policies for the world (48% above 2025 by 2035, twice
    2025 by 2050, level after). Half of what is added goes where nuclear plants already are, and half
    where the need for electricity grows most by 2050.
  - *Hydro, bioenergy and geothermal* each keep growing at their region's own pace of the last ten years, and
    add a little less each year: the yearly addition halves every 25 years. Where one has shrunk it stays level.
  - *Fusion* starts in 2060 and reaches 100 GW in 2100 (1% of electricity). It is a
    named assumption. The table has no fusion plant, so it is booked as nuclear.
  - *Coal, gas and oil* make what is left.
- **More need means more fossil, and nothing else.** Clean supply is planned for the
  walk's own need. Anything added on top (a tape, a higher data-centre case) is met by
  burning more. Leans high for a change that grid planners would see coming.
- **Fossil plants run until they are old, then are replaced by what the region has been
  building.** Plants standing today make what they made in 2025, and retire at 45 years
  (coal) or 35 (gas and oil). If the need is lower than they can make, all run less. If it
  is higher, new plants are built, split like the region's additions since 2015. The plant lives
  are not from a source we have read. Hours, storage and fuel prices are left out.
- **The hours of battery are a judgement after 2035, and they set 2100.** What each hour buys comes from Ember's model of ten years
  of hourly weather at 4,465 places. Each place stands alone and its load is flat (leans low for solar and wind), and takes its best mix whatever it costs
  (leans high). 2025 and 2035 are the IEA's counts of batteries under Current Policies; 2050 and 2100 are our own. Low: storage stops at its 2035 level and
  building stops at 60%. High: 4 hours in 2050 and 12 in 2100. The record cannot choose: a ceiling of 60, 75 or 90% fits 2011–2025 equally well. Each case has
  its own rate (0.10, 0.12, 0.155). The highest rate is the pace fitted on
  2011–2025; the central one is slower than that pace and was chosen to sit near the IEA's
  Current Policies level in 2035. Leans low for CO₂ against the IEA's and Medium's
  frozen-policy paths after 2035: they hold yearly additions level, and the record since
  2010 has not.
- **No carbon capture before 2050, and none here at any time.** Capture is a named
  assumption with no step yet.
- **Heat plants are not here.** Combined heat-and-power and heat plants (the steam and hot water
  product) follow the record and then the number of people ([step 8](#8-the-rest-of-industry-and-other-fuel)): 1.5 Gt in 2025 and 2050, 1.3 in 2100.
- **Wind and solar get cheaper after 2024 at Way et al. 2022's rates** (20% per doubling
  of world capacity for solar, 13% for wind), from IRENA's 2024 cost, on the world
  capacity the rule implies at each region's 2025 capacity factor. The steeper rates the
  2010 and 2024 costs imply are kept for the years between them. Running costs are held
  at 2024. Cost moves what buyers pay and the supply chain behind a kWh, not the mix: in
  this crude step the mix does not respond to cost.

The world's solar fleet comes out at about 175 EUR per MWh in 2011 and 39 in 2025; wind at
48 and 33 (2011 euros). `just technology-recipes` prints them by region.

### 8. Industry: steel and cement

The first part of step 8. The rest is [further down](#8-the-rest-of-industry-and-other-fuel).

| | |
|---|---|
| **Says** | Each region makes as many tonnes of steel and cement as it was observed to, and after 2023 as many as building its stock up, and then replacing it, takes |
| **Lands in** | `A` and `Y`: every purchase of the region's steel, and of its cement, by one factor each. `S` for the CO₂ that cement's chemistry gives off |
| **Inputs** | Tonnes, population and income per head since 1900: `data/baseline/material_history.csv`. The rule's numbers: `data/baseline/materials.csv` |
| **Source** | Andrew 2026, cement (CC BY 4.0). US Geological Survey, steel (public domain). CEDS, steel before 2011 (CC BY 4.0). Maddison Project 2023, income (CC BY 4.0). Pauliuk, Wang and Müller 2013, steel's ceiling (a cited figure) |
| **Code** | `engine/materials.py`, `jobs/materials.py`; fitted by `jobs/fit_materials.py`; the record by `jobs/prepare_materials.py` |
| **Formula** | wanted stock per head = ceiling ÷ (1 + (half income ÷ income)^2.5). Made in a year = stock ÷ lifetime + build speed × (wanted − stock) |

| | Ceiling, a head | Half way at | Lasts | Slowest and fastest region, share of the gap built a year |
|---|---|---|---|---|
| Cement | 35 t | $8,000 a head | 80 years | USA and Canada 0.5%; Mainland East Asia 13% |
| Steel | 13 t | $8,000 a head | 40 years | Africa and Middle East 0.4%; Mainland East Asia 11% |

- **Income says how much, build speed says how fast.** A fast builder peaks early and falls. A
  slow one climbs to a plateau. South Asia's own speed for cement (2.1%) falls between the Latin
  American pattern (1.0%) and the East Asian (4.7%).
- **Income and population are the only drivers.** Cities, investment and age are left out for
  now, and the build speed is one flat number per region. Each part can be replaced without
  touching the rest ([Start simple, leave a socket](baseline_walk.md#start-simple-leave-a-socket)).
- **It is good over a lifetime and poor over a decade.** Tested on years it had not seen
  (2001–2019), it did a little worse than "no change" for cement and clearly worse for steel.
  Trust the shape to 2100, not the figure for 2030.
- **Steel is counted where it is made.** A region that buys its steel abroad looks like a slow
  builder. Leans low for Africa and the Middle East, and so for the world after 2050.
- **Mainland East Asia falls to very little** by 2100, because its stock is finished early and its
  population shrinks. Leans low.
- **Clean steel and cement plants are left out** (under 2% of either to 2050; a ledger row).

| Made, Mt a year | 2011 | 2023 | 2030 | 2050 | 2100 | Medium, 2050 and 2100 |
|---|---|---|---|---|---|---|
| Cement | 3,625 | 4,057 | 3,502 | 3,973 | 4,283 | 4,586 and 4,885 |
| Steel | 1,538 | 1,885 | 1,634 | 1,717 | 1,938 | 2,478 and 3,033 |

The rule lands under Medium, and under the IEA's roughly 4,400 and 2,400 Mt for 2050. Nothing is
adjusted to close that. `just fit-materials` prints every region.

### Electricity use

| | |
|---|---|
| **Says** | To 2025 each region generates as much electricity as was observed. After it, as much as its people need at their income, plus its data centres |
| **Lands in** | `A` and `Y`: every purchase of the region's electricity, by one factor |
| **Input** | The observed generation table, summed over sources. After 2025: `data/baseline/electricity_demand.csv` (the curve) and `electricity_forward.csv` (data centres) |
| **Source** | Ember, World Bank and Maddison Project 2023 (CC BY 4.0); IEA, *World Energy Outlook 2026* and *Energy and AI* for data centres |
| **Code** | `engine/need.py`, `jobs/electricity_demand.py`, `jobs/electricity_use.py`; the curve is fitted by `jobs/fit_electricity_demand.py` |
| **Formula** | need per head = 8,000 kWh ÷ (1 + ($20,000 ÷ income)^1.75), times the region's own distance from that curve in 2025, which fades by 1% a year. Factor = (table's 2011 TWh × change in need) ÷ TWh the walk gives before this step |

- **The need is a sum of named parts.** *Data centres* are one; *everything else* follows
  the income curve; *electric vehicles* come from [step 6](#6-road-transport) and *heating that moves off fuel* from
  [step 7](#7-buildings). Another part can be added without changing the rest ([Start simple, leave a socket](baseline_walk.md#start-simple-leave-a-socket)).
- **People stop wanting more.** Electricity per person climbs steeply between about $5,000 and
  $30,000 a head and then flattens. This is what stops Mainland East Asia, which had run to
  101 kWh a person a day in 2100 on the old rule, and now levels off at 35, electric cars and heating included.
- **Regions keep their habits.** USA and Canada use far more than the curve says, Europe
  less. Each keeps its own distance from the curve, and most of it is still there in 2100.
- **Tested on years it had not seen,** 2011 to 2022, the curve missed by 31% for a typical
  country and 13% weighted by size. "No change" missed by 60 and 40%, and growing with income
  by 39 and 13%. So the curve wins for small countries and ties for large ones.
- **Heat pumps before 2051** are in it only as far as countries had them in the years it was fitted on.
- **Data centres double by 2030** (485 to 950 TWh), then take a share of the world's electricity
  that starts at 3.1% in 2035 and heads for 7%. North America has 46% of them, East Asia 29% and
  Europe 12%, for good.
- **One factor for every buyer in a region.** It cannot say whose use changed. The factor is a
  result: how much more or less electricity a unit of output takes than in 2011. In 2025 it
  is 0.80 in Europe and Central Asia and 1.15 in Mainland East Asia; the years after are
  [above](#electricity-forward-the-three-ceilings).

### 6. Road transport

| | |
|---|---|
| **Says** | To 2023 each region's road CO₂ changes as the record's did. After it, people drive more as they earn more, each kilometre takes a little less fuel, and electric vehicles take over as old ones wear out |
| **Lands in** | `S` and `F_Y`: the CO₂ of road fuel, in every industry and in households, by one factor per region. What the electric vehicles draw joins the need for electricity |
| **Input** | `data/baseline/road_transport.csv` (sales shares, vehicle lives, the electric-car assumption), `road_need.csv` (the curve), `sector_co2.csv` (the record) |
| **Source** | CEDS v_2025_03_18, Maddison Project 2023 and Our World in Data (CC BY 4.0); the text of the IEA's *Global EV Outlook* 2024 to 2026 (CC BY 4.0) |
| **Code** | `engine/fleet.py`, `engine/need.py`, `jobs/road_transport.py`; the curve is fitted by `jobs/fit_road_transport.py` |
| **Formula** | road CO₂ = need per head × population × 0.9975^years × (1 − electric share of driving). Need per head = 4,000 kg ÷ (1 + $40,000 ÷ income), times the region's own distance from the curve, fading 1% a year |

| Road CO₂, Mt | 2011 | 2023 | 2035 | 2050 | 2100 | Electric cars on the road, 2035, 2050, 2100 |
|---|---|---|---|---|---|---|
| Mainland East Asia | 660 | 1,030 | 760 | 360 | 70 | 57%, 85%, 95% |
| Europe and Central Asia | 1,170 | 1,250 | 1,120 | 860 | 390 | 33%, 71%, 94% |
| USA and Canada | 1,520 | 1,560 | 1,550 | 1,450 | 670 | 8%, 19%, 74% |
| South East Asia and Pacific Ocean | 560 | 640 | 750 | 790 | 470 | 10%, 34%, 90% |
| Latin America and the Caribbean | 530 | 590 | 700 | 820 | 540 | 6%, 14%, 66% |
| South Asia | 240 | 400 | 750 | 1,200 | 1,330 | 4%, 10%, 58% |
| Africa and Middle East | 630 | 810 | 1,120 | 1,690 | 2,640 | 3%, 7%, 54% |
| World | 5,320 | 6,280 | 6,760 | 7,170 | 6,110 | |

- **Road CO₂ keeps growing until about 2070** (7.6 Gt), because driving in South Asia and Africa
  grows faster than electric cars spread there. In East Asia it has already peaked.
- **Three regions head for the IEA's figure for 2035.** Its *Global EV Outlook 2026*, on current policies, has electric
  cars at over 90% of sales in China and in the European Union and up to three times today's share in Southeast
  Asia; ours are 90%, 80% (the region includes Russia and Central Asia) and 25%. Trucks in
  Mainland East Asia head for 60%. The others climb at one pace, 0.06 a year. Together that is about half of the world's car sales in
  2035 (by rough market sizes), where the IEA has around 50%.
- **It is a stock, so it is slow.** Half of all cars sold in East Asia are electric today, and it takes until the
  early 2030s for half the cars on its roads to be.
- **Electric vehicles draw 2,700 TWh more than today in 2050 and 9,000 in 2100**, a tenth of the
  world's electricity by then.
- **Beside the IEA's Current Policies**, to 2035: the world up 6% here and 2% there; Mainland East Asia
  down 25% here, China down by over a third there.
- **The low case is not low before about 2080.** It is one pace for all, quick to a 40% ceiling, and then it stops. In 2050 it
  gives 6.9 Gt, a little under the central 7.2, and in 2100 8.7 against 6.1. The high case gives 3.9 and 0.2.
- **Left out**: the money no longer spent on fuel goes nowhere else, one factor serves every buyer in a
  region, and cars and trucks are split 60 to 40 everywhere. Which way each leans is in
  [`assumptions.md`](assumptions.md).

### 7. Buildings

| | |
|---|---|
| **Says** | To 2023 the CO₂ of fuel burnt in each region's homes and services changes as the record's did. After it, each region keeps its own level, which rises with income where people are poor and falls a little every year for the same comfort. From 2051 heating moves off fuel as boilers wear out |
| **Lands in** | `S` and `F_Y`: the CO₂ of the fuel that services and households burn, apart from road fuel, by one factor per region. What electric heating draws joins the need for electricity |
| **Input** | `data/baseline/buildings_need.csv` (income and the yearly fall), `buildings.csv` (heating off fuel), `sector_co2.csv` (the record) |
| **Source** | CEDS v_2025_03_18 and the Maddison Project 2023 (CC BY 4.0); the pace after 2050 is our own ([R13](../plans/03-research.md)) |
| **Code** | `jobs/buildings.py`, `engine/need.py`; fitted by `jobs/fit_buildings.py` |
| **Formula** | CO₂ = the region's 2023 CO₂ × change in population × change in 1 ÷ (1 + $8,000 ÷ income) × 0.9875^years × 0.992^(years after 2050) |

| Buildings' CO₂, Mt | 2011 | 2023 | 2035 | 2050 | 2100 |
|---|---|---|---|---|---|
| Europe and Central Asia | 960 | 880 | 790 | 690 | 250 |
| USA and Canada | 650 | 680 | 640 | 570 | 230 |
| Mainland East Asia | 510 | 540 | 510 | 410 | 100 |
| Africa and Middle East | 250 | 310 | 360 | 430 | 290 |
| South Asia | 130 | 190 | 230 | 250 | 100 |
| South East Asia and Pacific Ocean | 190 | 170 | 170 | 150 | 60 |
| Latin America and the Caribbean | 110 | 120 | 120 | 110 | 40 |
| World | 2,800 | 2,900 | 2,820 | 2,600 | 1,060 |

- **Climate decides, so each region keeps its own level.** Iran and Kazakhstan burn about 2,000 kg of CO₂ a head
  in buildings and Saudi Arabia 160, whatever their incomes. Nobody in this walk grows into Russia's heating.
- **Income matters while people are poor.** A doubling from $5,000 a head raises fuel by 44%, and one from $40,000 by 9%. So Africa and
  South Asia rise to 2050, and everyone else falls.
- **A weak fit, said plainly.** On years it had not seen (2011 to 2019) it missed by 15%, weighted by size, and "nothing
  changes per head" missed by 14%. Over windows of twenty years and more it does better than no change.
- **Down 10% from 2023 to 2050.** The IEA's Current Policies has buildings' direct CO₂ down 5% from 2025 (its 2026 edition; 10% in the 2025 one).
  The rule was fitted on 1980 to 2022 and not on the IEA's path.
- **After 2050 is our choice.** Of what still burns fuel, 0.8% moves off it each year: a third of heating by 2100. The
  range is 1.4 Gt left in 2100 (0.3% a year) to 0.7 (1.5% a year), around our 1.1.
- **Electric heating draws 780 TWh in 2100,** about 1% of the world's electricity, taking heat pumps at three units of heat
  for one of electricity.
- **Cooling is already in the curve of electricity against income.** That curve was fitted on hot countries too, and they
  have not outgrown it: from 2011 to 2022 the middle one came out 3% above it, and from 2000 to 2022 27% below.
- **Left out:** floor area, the mix of fuels, and warmer winters, which would cut heating by 8 to 9% by 2050 in cold regions
  (leans high). Heat networks are
  in step 8, not here.

### 9. Aviation and shipping

| | |
|---|---|
| **Says** | To 2023 the CO₂ of each region's aircraft and ships changes as the record's did. After it, flying rises with each region's income and levels off, freight grows with the world's economy, and both take a little less fuel each year for the same trip |
| **Lands in** | `S`: the CO₂ of air transport, and of sea and inland water transport, by one factor per region for each |
| **Input** | `data/baseline/aviation_shipping_need.csv` (income, freight, each region's share of international trips), `aviation_shipping.csv` (the yearly fall in fuel), `sector_co2.csv` (the record) |
| **Source** | CEDS v_2025_03_18 and the Maddison Project 2023 (CC BY 4.0); aircraft fuel from the IEA's *World Energy Outlook 2025* (CC BY 4.0) |
| **Code** | `jobs/aviation_shipping.py`, `engine/need.py`; fitted by `jobs/fit_aviation_shipping.py` |
| **Formula** | Aircraft: the region's 2023 CO₂ × change in population × change in 1 ÷ (1 + ($20,000 ÷ income)²) × 0.991^years. Ships: the region's 2023 CO₂ × change in world GDP × 0.985^years. After 2050 both rates halve |

| CO₂ at the record's scale, Mt | 2011 | 2019 | 2023 | 2035 | 2050 | 2100 |
|---|---|---|---|---|---|---|
| **Aircraft, world** | 770 | 1,030 | 950 | 1,080 | 1,190 | 1,530 |
| Europe and Central Asia | 220 | 270 | 250 | 250 | 230 | 200 |
| USA and Canada | 240 | 300 | 280 | 280 | 260 | 230 |
| Mainland East Asia | 110 | 180 | 170 | 210 | 190 | 100 |
| South East Asia and Pacific Ocean | 80 | 110 | 100 | 120 | 130 | 130 |
| Africa and Middle East | 70 | 90 | 90 | 120 | 190 | 640 |
| South Asia | 20 | 30 | 30 | 80 | 130 | 170 |
| Latin America and the Caribbean | 30 | 40 | 30 | 40 | 50 | 50 |
| **Ships, world** | 1,020 | 1,030 | 1,010 | 1,190 | 1,290 | 1,780 |

The 2011 table holds less for both, so the walk's own figures are lower: 0.91 Gt for aircraft in 2023, 1.14 in 2050 and 1.47 in 2100, and 0.74, 0.95 and 1.30 for ships.

- **International trips are counted on both sides now.** The record gives them for the world only. Each region takes a fixed
  share: what its airlines and ships emit in the 2011 table, less its domestic trips. So China's share of the world's
  international flights stays at its 2011 size to 2023, which leans low.
- **Below the published paths for aircraft, and near them for ships.** From 2023 to 2050 aircraft rise 26% and ships 28%. The IEA's Current Policies (2026) has
  53% and 22% from 2025. *Medium* has 1.9 Gt for international trips alone in 2050 and 3.8 in 2100; ours is 2.5 and 3.3 with domestic trips
  in. Nothing here was set to match either.
- **Aircraft lean low, for two reasons.** Flights in 2023 had not fully come back from the pandemic, and the walk starts from there: the IEA has
  1.06 Gt in 2025 where this rule has 0.97.
  And the curve levels off with income, where people in rich countries have so far gone on flying more.
- **The curve for flying did worse than simpler rules on years it had not seen.** On 2011 to 2019 it missed domestic flights by 32%, "nothing
  changes" by 23%, and "flying grows as fast as income" by 10%. It is the best of the curves tried over 1980 to 2019, and it puts the world's
  flights of 1990, 2000 and 2019 at 0.99, 0.88 and 0.87 of what they were. It was kept because growth in step with income for
  eighty years has nothing to stop it. Leans low.
- **Aircraft save 0.9% of their fuel a year,** the IEA's figure in 2025 (its 2026 edition works out at 1.0%), and not the 1.5% the past fits. Part of the past saving
  came from filling seats, which can be done once.
- **Freight and ships' fuel are one fitted pair:** freight in step with world GDP, 1.5% less fuel a year (error 6%). The record cannot tell
  that from slower freight and a slower fall, so neither half should be quoted alone.
- **No new fuels.** Neither the shipping net-zero framework nor a requirement for sustainable aviation fuel beyond
  today's is counted, so nothing displaces jet fuel or fuel oil. Leans high if either takes hold.
- **Left out:** the warming from contrails, trade routes that change with coal and oil use (leans high), and high-speed rail in place of flights.

### 8. The rest of industry, and other fuel

| | |
|---|---|
| **Says** | To 2023 the CO₂ of each region's other industry, heat plants, farms, railways and waste changes as the record's did. After it, industry's fuel rises with income where people are poor, and the same goods take less fuel each year. The other four stay at what each region burns a head |
| **Lands in** | `S`: the CO₂ of each product concerned, by one factor per region for each use. Road fuel is left out; the road step has it |
| **Input** | `data/baseline/other_fuel_need.csv` (industry against income, and the yearly fall), `sector_co2.csv` (the record), `material_history.csv` (steel's and cement's share of it) |
| **Source** | CEDS v_2025_03_18 and the Maddison Project 2023 (CC BY 4.0) |
| **Code** | `jobs/other_fuel.py`, `engine/need.py`; fitted by `jobs/fit_other_fuel.py` |
| **Formula** | Industry other than steel and cement: the region's 2023 CO₂ × change in population × change in 1 ÷ (1 + $40,000 ÷ income) × 0.98^years, 0.99 after 2050. The rest: the region's 2023 CO₂ × change in population |

| CO₂ at the record's scale, Mt | 2011 | 2023 | 2035 | 2050 | 2100 |
|---|---|---|---|---|---|
| **Industry other than steel and cement** | 4,500 | 4,540 | 4,570 | 4,150 | 3,630 |
| Mainland East Asia | 1,810 | 1,740 | 1,730 | 1,370 | 620 |
| Africa and Middle East | 560 | 670 | 730 | 840 | 1,400 |
| South Asia | 260 | 360 | 500 | 560 | 540 |
| Europe and Central Asia | 690 | 600 | 520 | 430 | 310 |
| USA and Canada | 520 | 540 | 480 | 400 | 300 |
| South East Asia and Pacific Ocean | 400 | 390 | 370 | 340 | 280 |
| Latin America and the Caribbean | 260 | 240 | 240 | 220 | 180 |
| **Heat plants** | 3,660 | 4,510 | 4,490 | 4,320 | 3,200 |
| **Farms, railways and pipelines, waste** | 750 | 800 | 840 | 870 | 840 |

The 2011 table holds 4.15 Gt for the first and only 1.39 for heat plants, since it books most plants that make both under electricity. Power and heat are
therefore checked together.

- **Industry's CO₂ did not follow the economy.** From 2011 to 2023 it rose 1% while world GDP rose by two fifths. This step
  replaces the walk's largest unexplained rate, Mainland East Asia's −9.1% a year, with that region's own record and a curve
  that serves every region.
- **The fit is a pair.** Fuel that rises with income to a high level, and 2% less of it a year. $20,000 with 1.5% fits nearly as well (33.0% error against
  32.6%) and gives 4.4 Gt in 2050, not 4.2. The fall holds better machines, coal giving way to gas and power, and work moving to
  services.
- **On held-back years it did worse than no change.** For 2011 to 2019 it missed by 34%, "nothing changes" by 18%, "grows with
  income" by 54%. Over windows of ten to thirty-two years it does best: 33%, against 56% and 80%.
- **Below the IEA.** Its Current Policies has the same industry up 27% from 2025 to 2050, and ours falls 9%. Leans low if the
  IEA is right, by about 1.7 Gt in 2050.
- **After 2050 the fall halves,** the plan's rule for a rate with no mechanism behind it. If it carried on, 2100 would be 1.4 Gt lower.
- **Heat follows people because climate and pipes decide it.** On countries' histories no change per head missed by 26% on 2011 to 2019, and a fitted curve by
  24%. Until now the walk let heat grow with the economy, to 5.1 Gt in 2100. The IEA has heat sold up by about a tenth to 2050; ours is level.
- **Farms, railways and waste follow people too.** They are 2% of the world's CO₂, and no curve did clearly better.
- **Left out:** the mix of fuels, plastics and other goods by tonnes, near-zero steel and cement, and where goods are made: a
  region's industry follows its own income, not its customers'.

### Crude intensity: steel, cement and fuel supply

| | |
|---|---|
| **Says** | Steel and cement take a little less fuel per tonne each year. Refineries, mines and gas networks make the fuel that is still burnt, and no more |
| **Lands in** | `S`, the CO₂ row only. Never recipes or demand. Applied last, on the calculated world |
| **Input** | `data/baseline/intensity_rates.csv`: a rate by region, group and period. Products are put in groups by `data/concordances/exiobase_to_emission_sector.csv` |
| **Source** | Fitted on CEDS v_2025_03_18 (`data/baseline/sector_co2.csv`, CC BY 4.0); IEA, *World Energy Outlook 2026*, chapter 3, p. 148 (CC BY 4.0) |
| **Code** | `jobs/fuel_supply.py`, `engine/fuel_chain.py`, `engine/emission_rates.py`; fitted by `jobs/fit_intensity.py` |
| **Formula** | Steel, and cement's fuel: −1.5% and −2.9% a year per tonne to 2025 (the world's, measured), −1.2% to 2050, −0.6% after. Fuel supply: CO₂ per unit × the share of the fuel still needed × a rate fitted on 2011–2019, carried to 2025 and zero after |

It began as one rate a year for everything the walk had no step for. Each step since has taken its share, and these three are left.

- **Fuel supply follows the fuel burnt.** The other steps change what a buyer emits, not what it buys. This one reads each buyer's
  CO₂ per unit of output against 2011, takes it as the fuel it still needs, and follows that up the chain: less petrol, less
  crude oil. In USA and Canada refining a dollar's worth of petrol emits half as much in 2050 as in 2011, and 15% as much in 2100.
- **It explained most of what the fitted rates were for.** Fuel supply used to need −2% a year. Now six regions need between −1.5% and
  +1%. South Asia needs +3.7%, and nothing here explains it.
- **World fuel supply falls slowly,** from 3.5 Gt in 2025 to 3.4 in 2050 and 2.5 in 2100. The IEA has it up 21% by 2050.
- **Fuel that nobody burns moves with the fuel that is.** The table books gas wells as investment and puts some fuel into stock.
  Until 2026-12-23 that part grew with the economy, worth 0.3 Gt in 2050 and 1.0 in 2100.
- **All of a buyer's fuels are read as one,** so a factory that moves from coal to gas looks like one that burns less of both. Naphtha
  and bitumen, bought and not burnt, fall with the rest (leans low).
- **Money still flows as before.** Households go on paying for the petrol they no longer burn; only the CO₂ of making it
  goes. A tape that needs the freed money must move it itself.
- **Steel and cement per tonne** fall 1.2% a year: the IEA's figure for industry's energy per tonne or unit of value to 2035, carried
  to 2050 and halved after. The CO₂ from cement's chemistry is left alone.
- **The fitted rates depend on the other steps,** and are re-fitted when one of them, or an input before 2019, changes.
- **Only the CO₂ row moves.** The GHG total and other rows keep their 2011 rates. A saved world's
  CO₂-equivalent therefore disagrees with its CO₂ until a tape loads it (`engine/emission_rates.py`, `rebuild_co2_equivalent`).

## The steps stated, not built

Steps 3, 4 and 10 to 13 are designed in [`baseline_walk.md`](baseline_walk.md#the-steps)
and not built. Each still has a row in `data/baseline/ledger.csv` saying what the walk
assumes about it today, so every one of the thirteen is written down somewhere. A row
marked `stated` is read by no step: it describes the walk, or the step to come. `just
ledger` checks every input table's shape and prints the thirteen steps with their rows.

| Step | What the walk assumes today | Where it leans | Built by |
|---|---|---|---|
| 2 Spending mix: age, household size, urban share | No effect: the basket moves with income alone | Small for the world; hides urban form | Bench tasks 23, 30 |
| 3 Food and diet | Diet moves only through the food elasticities of step 2; the CO₂ of fuel burnt on farms follows people ([step 8](#8-the-rest-of-industry-and-other-fuel)). A reference diet is stated for tapes (animal products 18% of calories in 2010, 24% in 2050; Bodirsky et al. 2020) | About ±0.3 Gt in 2050 | Bench task 22 |
| 4 General productivity | Inputs per unit of output other than electricity stay at 2011. Fuel per unit falls, use by use, so its effect on CO₂ is in the walk; its effect on materials and services bought is not | Right for CO₂, high for how much of everything else is made | Bench |
| 8 Near-zero steel and cement | Under 2% of either to 2050, and not in the table | Small to 2050 | Bench |
| 10 Methane and nitrous oxide | Their rates per unit of output stay at 2011 | No effect on CO₂ | Bench task 21 |
| 11 Data centres | A part of the need for electricity (see [electricity use](#electricity-use)). The electricity is bought by every buyer in the region, not by computer services alone | Right for CO₂, wrong for whose footprint it is | No task yet; task 15 varies it |
| 12 Capital | Capital per unit of output stays at the 2011 capital matrix's, except the wind and solar recipes | Small | Bench task 24 |
| 13 Trade | Each buyer's split between suppliers stays at 2011 | Under 1% of world CO₂; moves CO₂ between regions | Bench task 20 |

### The named assumptions

Our own values for the technologies nobody can be sure of, from
[How the walk models technology change](technology_change.md). Each curve has three dials
(start, speed, ceiling), each with a central value, which the baseline uses, and a low and
high value, the bounds the sensitivity report shows and the room a tape has. Solar and
wind, electric cars, heating, data centres and fusion are in the walk; the others are stated and wait for the step
that reads them.

| Named assumption | Start | Speed | Ceiling | In the walk |
|---|---|---|---|---|
| Solar and wind, share of what other clean supply leaves | Each region's 2025 share | Halfway between 0.12 a year (0.10 to 0.155) and the region's own | What batteries allow: 74% in 2050, 79% in 2100 (60% throughout, to 89% in 2100) | Yes, step 5 |
| Electric cars, share of sales (trucks take the same curve) | Each region's 2025 share: 53% in Mainland East Asia, 26% in Europe and Central Asia, 10% or under elsewhere | To the IEA's 2035 share where it gives one: 90% in Mainland East Asia, 80% in Europe and Central Asia, 25% in South East Asia and Pacific Ocean. Elsewhere 0.06 a year. Low: 0.25 to a 40% level; high: 0.25 | 95% (40 to 100%) | Yes, step 6 |
| Heating off fuel | 2051 | 0.8% a year of what still burns fuel (0.3 to 1.5) | All heating (not reached by 2100) | Yes, step 7 |
| Cooling | – | – | – | Inside the curve of electricity against income; no dials of its own ([step 7](#7-buildings)) |
| Data centres, share of world electricity | 3.1% in 2035, the IEA's base case (2.1 to 4.4%) | 0.045 a year (to 0.06) | 7% (2.5 to 12%) | Yes, electricity use |
| Fusion | First power in 2060 (low: none this century) | 100 GW in 2100, 1% of the walk's electricity (0 to 350 GW) | 2.5% of electricity in 2100: fission's early pace | Yes, step 5 |
| Capture at plants | 2050 (low: 2090, as in Medium) | 0.47 Gt a year in 2100 (0.014 to 1.8) | Under 600 Gt in total by 2100 (Kazlou et al. 2024) | Outside the table: taken off the walk's CO₂ (`jobs/capture_removal.py`) |
| Removal from the air | 2050 | 0.40 Gt a year in 2100 (0.007 to 0.8) | Not set | Outside the table: as above |

The pace and cost of solar, wind and batteries (Way et al. 2022's learning rates) are the
eighth, in `data/baseline/technology_costs.csv`.

## Inputs at a glance

| File | What it holds | Derived from | Licence | Rebuilt by |
|---|---|---|---|---|
| `data/baseline/economy.csv` | Real GDP and population by country, 2011–2100 | World Bank WDI to 2025; KC 2026 SSP2 population; GDP from the next row, then 1.6% a year per head | CC BY 4.0 | `just prepare-economy` |
| `data/baseline/gdp_growth_outlook.csv` | Real GDP growth by region, 2025–2035 and 2035–2050: the GDP fallback | IEA, *World Energy Outlook 2026*, Table 2.1 | CC BY 4.0 | by hand |
| `data/concordances/country_to_outlook_region.csv` | Country → IEA and OECD outlook region | Written here | CC BY-SA 4.0 | by hand |
| `data/oecd/economy_gdp.csv` (not committed) | Real GDP by country after 2025, replacing the fallback where present | OECD Economic Outlook 117 long-term scenarios, `BAU1` | the OECD's terms: not redistributed | `just prepare-economy`, from a fetched file |
| `data/baseline/income_elasticities.csv` | Income elasticity and 2011 budget share, by region and category | Bjelle et al. 2021 supplement; EXIOBASE 3.8.2 for the shares | CC BY 4.0; CC BY-SA 4.0 | `just prepare-spending` |
| `data/concordances/exiobase_to_consumption_category.csv` | EXIOBASE product → consumption category | Bjelle et al. 2021 supplement | CC BY 4.0 | `just prepare-spending` |
| `data/baseline/electricity_generation.csv` | Observed TWh by source | Ember | CC BY 4.0 | `just prepare-electricity` |
| `data/baseline/electricity_observed.csv` | Observed power-sector totals, the check | Ember | CC BY 4.0 | `just prepare-electricity` |
| `data/baseline/electricity_capacity.csv` | Installed wind and solar GW from 2000 | Ember | CC BY 4.0 | `just prepare-electricity` |
| `data/baseline/technology_costs.csv` | Installed cost, running cost, life, cost of capital, spending split and learning rate after 2024 for wind and solar | IRENA 2025; Wiebe et al. 2018; Way et al. 2022 | IRENA's terms (free use with attribution), a few figures; CC BY 4.0 | by hand |
| `data/baseline/electricity_forward.csv` | Electricity supply after 2025: the ceiling on solar and wind and its rate, fusion and data centres (three cases each), nuclear's multipliers, how long fossil plants last | Written here, resting on Ember, Way et al. 2022 and the IEA's *World Energy Outlook 2026* and *Energy Technology Perspectives 2026* | CC BY-SA 4.0 | by hand |
| `data/baseline/electricity_demand.csv` | Electricity per person against income: the curve's ceiling, half way point, steepness and how fast a region's own gap fades | Fitted on Ember, the World Bank and the Maddison Project 2023 | CC BY 4.0 | `just fit-electricity-demand` |
| `data/baseline/road_need.csv` | Road fuel per person against income, and the yearly fall in fuel for the same driving | Fitted on CEDS v_2025_03_18, the Maddison Project 2023 and UN population | CC BY 4.0; CC BY 3.0 IGO | `just fit-road-transport` |
| `data/baseline/road_transport.csv` | Electric shares of sales by region and the curve they climb, vehicle lives, electricity per kilogram of fuel CO₂ replaced | Written here, resting on the text of the IEA's *Global EV Outlook* 2024 to 2026, Our World in Data and the papers in R12 | CC BY-SA 4.0 | by hand |
| `data/baseline/buildings_need.csv` | How fuel burnt in homes and services moves with income, and its yearly fall | Fitted on CEDS v_2025_03_18, the Maddison Project 2023 and UN population | CC BY 4.0; CC BY 3.0 IGO | `just fit-buildings` |
| `data/baseline/buildings.csv` | Heating that moves off fuel after 2050 in three cases, and the electricity it draws | Written here, resting on plan 03's R13 and the IEA's *Is cooling the future of heating?* | CC BY-SA 4.0 | by hand |
| `data/baseline/aviation_shipping_need.csv` | How flying and freight move with income, and each region's share of international trips | Fitted on CEDS v_2025_03_18, the Maddison Project 2023 and UN population; shares from EXIOBASE 3.8.2 | CC BY 4.0; CC BY 3.0 IGO; shares CC BY-SA 4.0 | `just fit-aviation-shipping` |
| `data/baseline/aviation_shipping.csv` | The yearly fall in fuel for the same flying and freight, to 2050 and after | Written here, resting on the IEA's *World Energy Outlook 2025* and the fit above | CC BY-SA 4.0 | by hand |
| `data/baseline/other_fuel_need.csv` | How the CO₂ of industry other than steel and cement moves with income, and its yearly fall | Fitted on CEDS v_2025_03_18, the Maddison Project 2023 and UN population | CC BY 4.0; CC BY 3.0 IGO | `just fit-other-fuel` |
| `data/baseline/fossil_capacity.csv` | Installed coal, gas and oil GW from 2000 | Ember | CC BY 4.0 | `just prepare-electricity` |
| `data/baseline/power_pathways.csv` | Five named pathways for electricity supply and the published path each sits beside | Our own | CC BY-SA 4.0 | By hand; `just power-pathways` compares them |
| `data/baseline/clean_firm_capacity.csv` | Installed hydro, nuclear, bioenergy and geothermal GW from 2000, for the report on plants kept | Ember | CC BY 4.0 | `just prepare-electricity` |
| `data/baseline/technology_cards.csv` | Market status and deployment in three IEA scenarios, eighteen technologies. Not yet read by any step | IEA, *Energy Technology Perspectives 2026*, chapter 3 | CC BY 4.0 | by hand |
| `data/baseline/held_steps.csv` | Steps held at a past year from a stated year; a held row wins over a forward rule. Empty at present | Written here | CC BY-SA 4.0 | by hand |
| `data/baseline/ledger.csv` | A row for every step not yet built, and the named assumptions no built step reads yet, each curve as start, speed and ceiling in three cases. Read by no step; in the walk's stamp | Written here, from [`technology_change.md`](technology_change.md) and plan 03's research | CC BY-SA 4.0; a few CC BY 4.0 figures | by hand |
| `data/baseline/material_history.csv` | Steel and cement made since 1900, with the CO₂ of each, population and income per head, by region | Andrew 2026; US Geological Survey; CEDS v_2025_03_18; Maddison Project 2023; Gapminder and the UN | CC BY 4.0, public domain, CC BY 3.0 IGO | `just prepare-materials` |
| `data/baseline/steel_2011.csv` | Steel made in 2011 by country | US Geological Survey, *Minerals Yearbook 2015*, Table 10 | public domain | by hand |
| `data/baseline/materials.csv` | The steel and cement rule: stock curves, lifetimes and build speeds | Fitted on the two rows above; one published ceiling | CC BY 4.0 | `just fit-materials` |
| `data/baseline/intensity_rates.csv` | The crude intensity step's rates by region, group and period | Fitted on `sector_co2.csv` with the walk, and on `material_history.csv`; IEA, *World Energy Outlook 2026*, chapter 3 | CC BY 4.0 | `just fit-intensity` |
| `data/baseline/comparison.csv` | Published headline figures the walk is printed beside. A comparison, never an input | Van Vuuren et al. 2026; IEA, *World Energy Outlook 2026* (one figure from 2025's); the post-2050 band from cited pathways | IIASA's terms (parts quoted, cited); CC BY 4.0 | by hand |
| `data/concordances/exiobase_to_emission_sector.csv` | EXIOBASE product → emitting sector, for the sector check and the crude intensity step | Written here | CC BY-SA 4.0 | by hand |
| `data/baseline/sector_co2.csv` | Fossil and industrial CO₂ by region, sector group and year, 2011–2023: the sector check and the fit | CEDS v_2025_03_18 | CC BY 4.0 | `just prepare-sector-co2` |
| `data/concordances/ceds_to_emission_sector.csv` | CEDS sector → sector group | Written here | CC BY-SA 4.0 | by hand |
| `data/concordances/ember_to_exiobase.csv`, `country_to_exiobase.csv` | Source and country maps | Written here | CC BY-SA 4.0 | by hand |
| Observed CO₂ (not committed) | The world and regional check | Global Carbon Budget via Our World in Data | to verify | downloaded |

## Rebound: where re-spent money goes

A SWAP that saves a household money leaves it with money to spend, and what it buys has a
footprint. A BUILD paid for by households leaves them with less. Both need an answer to one
question: **which spending moves when a household's budget moves?**

Two answers are built (`engine/balancing.py`, one argument):

- **Flat proportional.** A little more, or less, of everything, in proportion to the
  existing basket. This was the placeholder.
- **Income elasticity.** The money goes where an extra euro of income goes. A product's
  share of the re-spend is its budget share times its elasticity. The same table as step 2
  supplies the elasticities.

**Is that the right data for the job?** It is the best open source available, and it is not
a perfect fit. For:

- It is estimated on the same table the model runs on, for the same 49 regions, so no
  mapping between classifications is needed.
- Treating a saving as extra income is the standard first treatment of indirect rebound.
  Vita et al. 2019 and Wood et al. 2018 re-spend savings by existing expenditure patterns,
  which is the flat rule; elasticities are one step more faithful than that.
- It is CC BY 4.0, so the derived table can be committed.

Against:

- **It measures how spending follows national income over years, not what a household does
  with a windfall.** The two can differ: a saving on a fuel bill may be treated as fuel
  money and spent on more warmth or more driving.
- **That last effect, direct rebound, is not modelled at all.** A heat pump that makes
  warmth cheaper invites a warmer house. The same supplement publishes own-price
  elasticities by region and category, which is the data that effect would need.
- **Fifteen categories** cannot say whether freed money goes on flights or on train
  tickets; both sit in one category.
- **Elasticities describe households.** They say nothing about which investment is
  displaced when a BUILD crowds out other capital spending, so that case stays flat.

How it is wired today: SWAP tapes use elasticity weighting when the export job supplies the
table, and a record can keep the flat rule with `respend_weighting = "flat"`. BUILD remains
an injection by default (the game's rule). A BUILD record with `reallocate = true` and
`reallocate_from = "households"` is paid for out of household spending, weighted the same
way; no tape uses that yet.

## A physical cross-check

The table is in money, and money can drift from the physical world without anything
failing. MacKay's method in *Sustainable Energy — Without the Hot Air* is the check: state
each quantity per person per day and ask whether it is believable.

| Electricity generated, kWh per person per day | 2011 | 2025 | 2050 | 2100 |
|---|---|---|---|---|
| USA and Canada | 37 | 37 | 41 | 50 |
| Europe and Central Asia | 16 | 16 | 21 | 27 |
| Mainland East Asia | 11 | 21 | 30 | 35 |
| Latin America and the Caribbean | 7 | 8 | 13 | 21 |
| South East Asia and Pacific Ocean | 8 | 9 | 14 | 23 |
| Africa and Middle East | 3 | 4 | 6 | 17 |
| South Asia | 2 | 3 | 10 | 20 |
| World | 8.5 | 10.6 | 14.7 | 22.2 |

Up to 2025 from the committed Ember and World Bank tables; after 2025 the need the walk works out
(run `walk`, printed by `just scoreboard`). Poor regions climb and rich ones level off. South Asia
in 2100 is about where Britain was in MacKay's book: 18 kWh per person per day, inside a total energy use
of 125. His plans for a Britain that has electrified transport and heating need 48. Europe's 27 in
2100 is a little over half of that: cars are now on electricity, and two thirds of heating still burns
fuel in 2100 by choice (step 7). A walk or a tape that electrifies transport and all heat without roughly
doubling electricity per person has lost energy somewhere.

## What the hindcast says so far

World CO₂ in Gt, each column adding one step. Observed is the Global Carbon Budget's fossil
and industrial series.

| Year | Economy size | + spending mix | + electricity mix | + steel and cement | + electricity use | + road transport | + buildings | + aviation and shipping | + other fuel | + crude intensity | Observed | Over observed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2011 (table as it stands) | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 32.5 | 34.5 | −6% |
| 2015 | 37.59 | 37.58 | 36.9 | 36.2 | 35.9 | 35.8 | 35.4 | 35.3 | 34.3 | 34.0 | 35.5 | −4% |
| 2019 | 43.38 | 43.34 | 41.5 | 40.4 | 40.1 | 39.6 | 38.9 | 38.7 | 36.7 | 35.9 | 37.1 | −3% |
| 2025 | 51.79 | 51.72 | 47.5 | 44.3 | 44.6 | 43.4 | 41.9 | 41.4 | 38.3 | 37.0 | 39.0 | −5% |

Run 2026-12-23 with `just hindcast-walk`. "Over observed" is for the last column of the
walk. Fuel supply's rate is fitted on 2011–2019, and the uses of fuel follow the record to 2023. Steel and cement by tonnes is worth 3.2 Gt in 2025, nearly all of it in Mainland East
Asia (2.9 Gt). Road transport is worth 1.2 Gt, half of it in USA and Canada, where the
economy grew and road CO₂ barely did. Buildings are worth 1.5 Gt, most of it in Mainland East Asia and Europe. Aviation and shipping are worth 0.5 Gt, spread over every region. Other fuel is worth 3.2 Gt: 1.5 in Mainland East Asia, 0.8 in Europe and Central Asia. The other bullets below are about the steps without it and quote an older run,
before the rest-of-Asia block was split; world figures moved by under 0.2 Gt.

- **Growth alone overshoots by a third.** That is the size of what the other steps must
  explain.
- **The spending mix is worth 0.07 Gt in 2025**, a seventh of one per cent. Measured on
  households' own supply-chain footprint it is larger and uneven: −1.4% in South Asia,
  −0.5% in USA and Canada, −0.2% in Mainland East Asia and Europe, close to nothing
  elsewhere. Bjelle et al. 2021 found the same: a small effect on the world total, larger
  by region and product. The step matters for *what* is bought in 2050 more than for the
  total.
- **The electricity mix is worth 4.3 Gt**, a third of the gap. The first version of this
  step gave 3.4 Gt; the difference is Europe, where it no longer adds heat-and-power
  plants twice.
- **Electricity use is worth 0.15 Gt net**: −0.4 Gt in USA and Canada and −0.2 Gt in
  Europe, +0.5 Gt in Mainland East Asia.
- **8.5 Gt remains** after four steps, for the steps not built.

**Where the 8.5 Gt was.** Before the crude intensity step, the sector check (then against
EDGAR's 2024 figures) put about 5 Gt of it in industry, 3.5 Gt of that in Mainland East
Asia, about 3 Gt in transport, buildings and households' own fuel, 1 Gt in fuel supply and
0.6 Gt in power and heat. The points below describe that four-step walk.

- **Power and heat fits in six regions.** The model's change is within four points of the
  record everywhere except South Asia (17 points high) and Europe and Central Asia, where
  it falls 8% against a third in the record. That is the unwalked steam product.
- **Industry is half the gap, and Mainland East Asia is most of that** (3.5 Gt). Its
  industrial CO₂ was flat over thirteen years in which the model, scaling everything by
  GDP, nearly doubles it. The economy-size step grows investment, and the steel and cement
  behind it, as fast as everything else. That is the assumption to replace first.
- **Transport and buildings barely grew in rich regions** (close to zero in Europe and in
  USA and Canada) while the model adds a quarter to a third.
- **Levels are not compared.** The table and an inventory draw sector boundaries
  differently, so only each side's change against its own 2011 is read.

**With every step on.**
The sector record is now CEDS (`data/baseline/sector_co2.csv`), which ends in 2023. The
world comes out at 36.9 Gt in 2023 against the record's 38.7: up 13.4% since 2011 where the
record is up 11.4%. With the crude step off it is 38.0 Gt, up 17%. `just hindcast-sectors`, every
built step, run 2026-12-23:

| Group, 2011 → 2023 (*set*: to the record's change, by region) | Walk | Record | Walk above the record's change |
|---|---|---|---|
| Power and heat (heat plants set to the record; power is a test) | +21% | +13% | 0.4 Gt |
| Road transport (set) | +17% | +18% | 0.0 Gt |
| Industry (steel and cement by tonnes are a test; the rest is set) | +3% | +2% | 0.0 Gt |
| Fuel supply (fitted to 2019, so 2023 is a test) | +20% | +36% | −0.4 Gt |
| Buildings (set) | +4% | +4% | 0.0 Gt |
| Aviation (set) | +22% | +22% | 0.0 Gt |
| Shipping (set) | −1% | −1% | 0.0 Gt |
| Rail and pipelines (set) | +9% | +10% | 0.0 Gt |
| Agriculture (set) | +5% | +3% | 0.0 Gt |
| Waste (set) | +19% | +24% | 0.0 Gt |

By region the largest miss is Mainland East Asia (walk +29%, record +31%: 0.4 Gt under). It is one thing in the record: CEDS's "other
transformation" in China rose from 0.35 Gt in 2019 to 0.91 Gt in 2023 (see [`assumptions.md`](assumptions.md)), which leaves fuel supply
0.6 Gt under. Europe and Central Asia, 0.6 Gt over before this step, is now 0.1 over: its heat plants and industry fell, and the
walk had them growing.

In 2025 the built steps give 37.0 Gt against the Global Carbon Budget's 39.0 (5% under).
By region: South Asia 7% over, Europe and Central Asia level, and the other five 2 to 8% under. The budget's regional
figures leave out international flights and ships, which the walk's have, so a region reads a little high.

On the tapes, switching the re-spend from flat to income elasticity changes the two
consumer SWAP tapes on the 2011 table by −2.2% (electric vehicles: less abatement, because
freed money leans toward transport and eating out) and +0.2% (the household gas ban).

## Open, and what would close it

- **Growth that is not the same for every product.** The economy-size step scales
  households, government and investment by one factor. The sector check says investment
  goods and heavy materials grew far more slowly than GDP where growth was fastest.
  Steel and cement are now set by tonnes. What is left is investment in other goods, scaled by
  observed capital formation instead of GDP.
- **Steel by where it is used**, not where it is made, so that a region that imports its steel is
  not read as a slow builder.
- **Industry by what it makes:** plastics, chemicals and machinery by quantity, as steel and cement are.
- **Fuel purchases that fall with the fuel burnt**, with the freed money spent on something else. Refineries already emit for the fuel burnt alone.

- **A saturation rule for elasticities** before step 2 is used past 2050: the
  reference-region method of Chen et al. 2022 (a region takes the elasticities of regions
  that have already reached its income), or the full demand system in Bjelle et al. 2021.
- **Household fuel following fuel spending**, as Cap et al. 2024 do, in place of following
  total spending.
- **Direct rebound**, from the own-price elasticities in the same supplement.
- **Whether a BUILD is ever paid for by households** is a game decision, not a modelling
  one.
- Everything under *Waiting for you* in
  [`../plans/03-decisions.md`](../plans/03-decisions.md#waiting-for-you).
