# Game Design Assumptions

## Overarching principles

The engine exists to serve the game, and the game exists to be fun. That priority
order matters. The reference for all game design decisions is **The Art of Game Design:
A Book of Lenses** by Jesse Schell — when a design choice is contested, this is the
common language.

**Balance is an overriding concern.** BUILD, SWAP and REDUCE should each feel like a
genuinely viable, rewarding choice, and playtesting is what measures whether they do. It is
not the first thing this engine is for — accuracy is — but it is the concern that can
override a modelling preference when the two collide. How that is handled, and what has
actually been needed so far, is in
[Keeping the wings in line](#keeping-the-wings-in-line) below.

The specific choices below are all deliberate and dated. Where a choice came from the
game's design rather than from the modelling literature, it says so. If you think one
should be revisited, raise a GitHub issue — that's exactly what the open-source model is
for. The full record of what the game needs from this engine is in
[`red_carbon_contract.md`](red_carbon_contract.md); open questions are in
[`../backlog.md`](../backlog.md).

---

## The world being modelled

### The in-game "now" is 2050 and every intervention is scored over 2050–2100

*Game decision, 2026-04-30.* The player acts in 2050, after the 1.5°C and 2°C carbon
budgets have expired. Each intervention (a "tape") is scored as **cumulative CO₂ abated
over 2050–2100** against a do-nothing baseline. There is no narrowing window and no
per-day time block: every tape gets the full fifty years.

*Effect in the model:* the engine needs a baseline world for 2050, the baseline's emissions to 2100,
and for each tape the annual difference that a shock makes, accumulated over the window
through a deployment curve. Temperature is not modelled; the game derives it from cumulative
CO₂ (about 0.45 °C per 1000 Gt, Allen et al. 2022).

**The game opens in 2040, and the opening year is one argument** (Nathan, 2026-12-24; it was 2050 until then). A tape counts
from 2040 to 2100: 61 years, where a 2050 opening has 51. `just export-tapes` gives that table and `just export-tapes 2050` the other.
*To undo:* set `WINDOW_START` in `engine/scoring.py` back to 2050, and size the covers in `options.toml` to that year's brick.

### The baseline is CMIP7 Medium, built once from 2011 EXIOBASE data

*Decided 2026-09-16 as SSP2; named as CMIP7 Medium 2026-11-13.* EXIOBASE 3.8.2 is a 2011
table. We extrapolate it to a 2050 world and continue to 2100 under the *Medium* scenario
of the CMIP7 set (Van Vuuren et al. 2026, §3.3): population and the economy follow the
"middle of the road" SSP2 storyline, and climate policy stays where it stood in 2025,
with technology still improving.

Why Medium. A baseline has to be the world without the player's intervention, and it has
to be one a sceptical reader accepts. Medium is the research community's current
benchmark for the present course. It counts the progress already made, where the earlier
scenario sets offered no-policy worlds that are no longer plausible. It assumes no further
effort, so nothing a tape does is already in it. Its authors do not call it the most
likely future, and neither do we.

Why the name changed. The 2026-09-16 decision chose SSP2 from the SSP-RCP framework, and
the walk then added a rule that clean technology follows current policy only. CMIP7
replaced that framework during 2026, and its Medium is the same pair of choices under one
published name, with a pathway to compare against. The walk's assumptions did not change.

We follow the scenario
method of Wiebe et al. (2018) and Cap et al. (2024): exogenous population and GDP growth
drive final demand; technology change enters as coefficient changes with columns rescaled
to sum to one; stressors scale with coefficients. The baseline is a cacheable artifact
produced by `jobs/build_baseline.py`, not a per-player nightly tick. The exact
extrapolation recipe is an open backlog item.

### MVP scoring is a static comparative, one tape at a time

The first working engine is a stateless function: baseline world in, one shock applied,
one Leontief solve, annual delta multiplied through a deployment curve, a cumulative
to 2100 out. This is exactly the "what if" method of Wiebe et al. (2018), and it means
a notebook can call the engine without a server, a queue or a per-player world. Results
are meaningful *relative to the baseline*, never as absolute levels; that is a property of
the method, not a bug.

### The tapes are solved on the walked world

A tape played in 2050 meets the 2050 economy: the [baseline walk](baseline_walk.md)'s world of that year,
with its grid, its cars and its larger baskets. `jobs/opening_world.py` loads the worlds and
`jobs/export_tape_table.py` solves the tapes on them. Every table carries the stamp of the walk it was
solved on, and worlds from two walks are refused.

**Three worlds, with straight lines between.** What a tape does changes after it opens. A power
station replaces less carbon as the grid gets cleaner. A share of a shopping basket grows with the
basket. So each tape is solved in 2050, 2060 and 2100, and its effect in the years between is read off a
straight line. (From 2040: in 2040 as well.) One curve for all tapes, the baseline's own, would not serve: the walk's world
CO₂ falls 9% from 2050 to 2100, while the effect of a nuclear plant falls 32%, of the gas ban 52% and of buying
less 2%.

2060 is needed because the last coal power leaves Europe and Central Asia by then, and the grid changes slowly after.
With 2050 and 2100 alone, ten reactors come out at 0.60 Gt. With 2060 and 2075 solved as well they come out at 0.52,
and with 2060 alone at 0.52.

**CO₂-equivalent is rebuilt on loading.** The walk moves the CO₂ emitted per unit of output and leaves the
CO₂-equivalent row at its 2011 rates. The rebuilt row is the walked CO₂ plus the other gases
(methane, nitrous oxide, F-gases) at their 2011 rate per unit of output. Fuel supply is the exception:
its other gases fall with the share of its output still needed, as its CO₂ does, because a well that is
not pumped does not leak. *This leans high, and more each decade.* Farming and waste grow with the economy
and nothing makes them cleaner, so the world's other gases go from 12 Gt CO₂e in 2011 to 28 in 2050 and 54 in 2100.
It favours the tapes that cut goods: CO₂ is 55% of what Buy Less abates, and 96% of what
nuclear does. A rule for methane and nitrous oxide (step 10 of the walk) is what would settle it.

**A fuel tape acts on the fuel still burnt.** In the walked world the money spent on petrol and gas grows with incomes, and
the fuel burnt falls as cars and homes go electric. A record's fuel figures were measured in 2011, so they are restated
for each world:

- *The share of households' own emissions* that comes from petrol, or from gas, follows what the walk did to vehicles, or to
  homes.
- *The electricity that replaces the fuel* is bought for the fuel still burnt alone. In 2050 that is 37% of the petrol
  and diesel the table has Europe and Central Asia's households buying, and 39% of the gas.
- *The money for fuel nobody burns is still handed back and re-spent.* This leans low: at the full ceiling
  it adds about 70 Mt CO₂e a year, against the 396 the electric-vehicle tape abates in 2050.

**Electric cars and remote work lean high.** The walk moves all road fuel in a region by one factor, cars and
trucks together. Cars go electric sooner: 70% of them in Europe and Central Asia by 2050, while road CO₂ is still
about three-quarters of 2011's. So households burn more petrol in the walked world than their cars would.
The ceiling of 320 million cars also counts today's fleet, electric or not.

**The real-world factor is carried and not applied.** In 2023 the walk's CO₂ is 4.6% below the record. The table
gives the record over the walk, 1.048 for the world and 1.11 for Europe and Central Asia, for a reader who wants to
state a figure at the real world's level. It multiplies nothing in the table, and a tape is compared with another tape
without it. It is a CO₂ factor for total emissions; that a tape's effect is out by the same share is an
assumption.

### What comes later

Per-player persistent worlds, simultaneous tapes (whose Leontief interactions the game
treats as a feature) and the job queue are phase 2. The architecture for them is
sketched in [`architecture.md`](architecture.md).

---

## Economic model

### Where the money goes: three wings, three answers

The three action types differ in what happens to money, and that difference is a
deliberate feature of the game's design as much as a modelling choice
(*game decision, confirmed 2026-09-16*):

| Wing | What happens to the money | Rebound |
|---|---|---|
| **BUILD** | Construction capex is added to gross fixed capital formation during the build years (an *injection*; a *reallocation* flag that crowds out other investment instead is planned). After completion the electricity sector's technology mix changes. | Construction emissions are real and front-loaded: the J-curve. |
| **SWAP** | A closed-system rebalance: money not spent on the displaced product is re-spent on the replacement and the rest of the consumption basket. Total spend is preserved. | The re-spend *is* the rebound. A SWAP's benefit is partly eroded by design. |
| **REDUCE** | The reduced spend leaves the model. Total final demand falls; the economy shrinks in proportion, and the engine reports the GDP impact. | None. REDUCE gets full carbon credit and pays for it in booked GDP. |

REDUCE is the post-growth wing: genuinely consuming less, not spending the savings
elsewhere. A cut's carbon still depends on *which* demand is cut — a contraction that
falls on necessities (heating, food, fuel) removes less carbon per euro than a chosen
reduction in discretionary goods — so a REDUCE tape is defined by a basket of product
groups, not a flat percentage of everything.

The rebalancing weighting used by SWAP (and by BUILD under the reallocation flag) is a
single function with a weighting argument (`engine/balancing.py`). Two weightings exist:

- **Flat proportional**: every product keeps its share of the basket. The original
  placeholder, and still what happens when no weights are supplied.
- **Income elasticity** (2026-11-12): a product's share of the re-spend is its budget share
  times its income elasticity, which is where an extra euro of income goes. Elasticities
  are from Bjelle et al. 2021, for fifteen consumption categories, averaged into game
  regions (`data/baseline/income_elasticities.csv`). The tape export uses this for SWAP; a
  record can keep the flat rule with `respend_weighting = "flat"`.

What the elasticity rule still simplifies: a saving is treated as extra income, so
**direct rebound is absent** (cheaper warmth does not lead to a warmer house); the
elasticities describe how spending followed national income over years, which is not
quite what a household does with a windfall; and fifteen categories cannot separate
flights from trains. On the 2011 table the change from flat is −2.2% of the EV tape's
abatement and +0.2% of the gas ban's. The fuller account, including why this is judged the
best open source for the purpose, is in
[`how_we_predict_the_future.md`](how_we_predict_the_future.md#rebound-where-re-spent-money-goes).

BUILD stays an injection. Its reallocation variant withdraws from other investment, flat,
because household elasticities say nothing about which investment is displaced. A build
paid for by households (`reallocate_from = "households"` on the record) is available and
is weighted by elasticity; no tape uses it.

For the two consumer-side SWAP tapes, one third is an **energy ratio**, never a spend ratio:
COP 3 for heat-pump heat and the same order-of-magnitude energy ratio for EV travel. Removed
fuel spend is converted to TJ at each source product's EXIOBASE basic price. One third of
those TJ is then priced from the region's existing household electricity-generation mix,
with *Distribution and trade services of electricity* added separately at its baseline
margin. The budget remainder is re-spent; when electricity plus delivery costs more than
the removed fuel, balancing withdraws the difference from the rest of household demand.

This distinction changes the EV result materially. On the 2011 Region 3 table, the removed
petrol/diesel basket averages €11.59/GJ; generation averages €30.25/GJ and its delivery
margin is almost another euro per euro of generation. Even at one third of the energy, the
electricity purchase costs more than the displaced fuel. Direct road emissions are therefore
apportioned separately: EXIOBASE's `Energy Carrier Net TROA` fixes total household road
energy, its petrol/diesel purchases interpolate the fuel mix, and IPCC 2006 factors convert
that activity to CO₂ and CO₂e. The resulting shares are 54.23% of household direct CO₂ and
53.65% of household direct CO₂e. With those shares EV abates, but it remains provisional:
the 2050 electricity structure is still material to its sign and magnitude. (The figures in
this paragraph are for the 2011 table and predate elasticity-weighted re-spend. How they are restated for
2050 is in [The tapes are solved on the walked world](#the-tapes-are-solved-on-the-walked-world).)

### Home heating starts from the use

A tape about heating needs to know what keeps homes warm, and the input-output table does not say: it has a gas
product, and no word of what the gas was for. So there is one small table from use to fuel,
`data/concordances/home_energy_by_use.csv`, from Eurostat's survey of household energy (37 countries, 2017 to 2019;
`jobs/prepare_home_energy.py`). Heating rooms takes 2,334 TWh a year there: 42% gas, 22% wood, 10% heating oil, 10% district heat, 7% electricity.

- **The gas ban reads it.** What households emit beyond road fuel is what they burn at home, 482 Mt CO₂ in 2011, and gas is
  67% of it. That makes mains gas **30.4% of household direct CO₂ and 29.4% of CO₂e**. It was 27.4% of both, inferred from the tape's own per-home
  figure. The two agree: 3.1 t a home against 2.8.
- **The two rows differ, and it matters.** Gas gives off almost no methane when burnt; wood and coal do. One share for both had credited
  the gas ban with some of theirs, which grows in the walk.
- **A heat pump needs 0.30 times the energy of the gas it replaces:** a 90% boiler, over 3 units of heat for each of electricity. The walk's own heating step
  uses the same two figures. MacKay (2008, ch. 21) has 3 to 4.
- **Other heating tapes start from the same table.** Heat needed is temperature gap × how leaky the home is, and fuel is that over the heater's
  efficiency. A thermostat moves the first, insulation the second, a heat pump the third.
- **Leans.** Russia, Belarus and Central Asia are not in the survey and heat with more gas, so gas's share leans low. All of a home's gas is
  treated as heating, though 7% of it cooks (leans high for the electricity saved).

### Capital is endogenised in the baseline

*Decided 2026-09-16.* In a plain IO table, investment sits in its own final-demand column
and does not respond to changes in consumption: cut household demand for computers and
the computer factories' capital spending is untouched. We instead endogenise capital at
baseline construction using the method of Södersten, Wood & Hertwich (2018) and the
capital use matrices published for EXIOBASE 3.8.2 (Wood & Södersten, Zenodo record
7073276, product-by-product, CC-BY-4.0): the depreciation-based flow of capital goods into
each industry moves from the investment column into the technical coefficients, leaving
only net expansion as final demand.

*Why:* every SWAP and REDUCE tape then carries its capital consequences automatically
(less demand → less factory capital; more electricity → more grid and generation capital),
and renewables' in-window replacement cycles are captured without special-casing.
Construction remains a normal product; it also appears as an input of every
capital-using sector.

*Consequence for BUILD — decided for the MVP:* endogenised capital is proportional to output, and a plant under
construction produces nothing, so the J-curve still needs an explicit capex injection in
the build years. During operation the coefficients then charge the plant's capital at the
sector's average maintenance-and-replacement rate, which overcounts a long-lived new plant
a little by applying the steady-state average from its first operating year. We deliberately
do **not** net this out: the cached `A` matrix does not retain a separable capital component,
and subtracting an invented amount would treat the new plant differently from every baseline
plant. The likely bias is roughly the construction hump spread over forty years and is small
against displacement (the nuclear construction total is 1.7% of operating abatement). Revisit
only when the baseline stores capital coefficients separately or the model gains cohorts.

### BUILD: capex is spread linearly over the build period

Capital expenditure is distributed evenly across the build years. Real spending profiles
are front-loaded; the simplification trades realism for predictability. The split of
capex across EXIOBASE products (construction, machinery, electrical equipment, business
services) follows the technology-specific shares in Wood/Wiebe et al. (2018) SI Table SI1.
The carbon per euro of that spend is not an assumption: it is what the model returns for
those products in that region.

### BUILD: all units are built in parallel

The build period is the same whether one reactor is built or fifty — all units are
assumed to be constructed simultaneously by a large coordinated workforce. The game is
exploring what collective action *could* achieve, and large ambitions should not feel
mechanically punishing just because the numbers are bigger. Overrun risk is handled by
the game's variance roll, not in this engine.

### BUILD: operation replaces fossil electricity coefficients

**A TWh built replaces a TWh of fossil power** (since 2026-12-23). After construction, every Region 3 industry and
final-demand column gives up the same share of the coal, gas and oil electricity it buys, and takes the built product's in
its place. Energy is conserved, not money: each purchase is turned into TWh at the price of the fuel and region it comes from
(monetary output over the `Energy Carrier Supply: Total` satellite row), and the built power is written at its own price. This is what the walk's
electricity step does too, and MacKay's rule: compare energy kilowatt-hour for kilowatt-hour, and use an efficiency only where it changes form.
The technology's existing stressor intensity is left alone, then the Leontief inverse
is rebuilt (Wiebe et al. 2018 §3.3).

*Before*, the same money was moved, and in this table a TWh of Europe's fossil power costs about three times a TWh of nuclear. Ten
reactors making 95 TWh replaced 33. The change took them from 19 to 59 Mt CO₂e a year in 2050, 0.62 t per MWh, which is what a mix of old
coal and gas plants with their supply chains should give.

- **The money that is freed is not re-spent.** Fossil purchases fall by more euros than the new plant's cost, and buyers keep
  the difference. Leans high, by a few per cent. Much of the price gap is itself the table's: it books heat-and-power plants' generation under heat.
- **One for one is a starting value, and it leans high.** What a TWh replaces depends on when the plant runs and what is already on the grid. An
  hourly model (Ember's; `jobs/prepare_plant_worth.py`) says a plant that runs all year replaces 0.6 TWh in Europe in 2040, 0.5 in 2050 and 0.4 by 2100: the rest
  pushes out sun and wind. That would take a reactor from 0.231 Gt to 0.097. It leans low itself, having no power lines between places. `just plant-worth` prints both;
  the tape table uses one for one until Nathan chooses ([plan 04](../plans/04-power-pathways.md), task 14).
- **The pool is the table's.** Region 3 buys 526 TWh of fossil power in the walked 2050, under the 790 or so of the walk's own electricity
  table, for the same heat-and-power reason. This caps how many covers fit (leans low) and does not change what one is worth.

Changing A is non-linear after inversion. BUILD is therefore solved at 0.25, 0.5, 0.75 and
1.0 deployment and the export carries all four values. (On the walked world the bend is
slight: half the plant does half the work to four figures.) The construction phase remains
linear because it changes Y only.

The EXIOBASE 2011 coefficient diagnostic requested before trusting the BUILD result gives
Region 3 lifecycle intensities of about **44 g CO₂e/kWh for nuclear, 57 for solar PV, 211
for geothermal, 669 for gas and 1,152 for coal**. Geothermal is surprisingly high, as
pymrio issue #72 warned; it is retained rather than tuned away. The table is reporting what
its geothermal sector contains. Its score is therefore exported as **provisional**, not
ready, until the coefficient can be reconciled with the technology literature.

### Smart Grid is an efficiency shock, not new generation

Smart Grid lowers technical electricity coefficients in Region 3 without changing final
demand or the generation mix. At full deployment, generation inputs to transmission and
distribution are multiplied by `(1 − 0.062) / (1 − 0.040)`: grid losses move from a 6.2%
anchor to a 4% technical floor while delivered output is held constant. A separate 2%
demand-response assumption lowers generation and delivery inputs to other industries. The
2% figure is provisional; 0% and 3% are retained as sensitivities.

The action does not add solar, change technology shares, or credit avoided curtailment.
EXIOBASE has neither dispatch nor hourly capacity constraints, so curtailment cannot be
derived from this model. On the walked world, the loss-only case is −0.047 Gt CO₂e over
2050–2100; 2% demand response makes the result −0.380 Gt, and 3% makes it −0.547 Gt. The
full grid programme is therefore usable as a provisional 2.1-brick result, with the demand-response saving as its material limitation.

### Regions are amalgamated into 7 game regions

EXIOBASE covers 49 countries and rest-of-world blocks. Red Worlds maps these into 7
amalgamated game regions:

| ID | Name |
|----|------|
| 1 | USA and Canada |
| 2 | Latin America and the Caribbean |
| 3 | Europe and Central Asia |
| 4 | Africa and Middle East |
| 5 | South Asia |
| 6 | Mainland East Asia |
| 7 | South East Asia and Pacific Ocean |

The exact mapping is in `data/concordances/region_mapping.csv`. Aggregation is
performed by `engine/regions.py` using pymrio's `aggregate()` method. Japan sits in
region 7 (the OECD-and-aspiring Pacific grouping); Taiwan sits in region 6 with China and
Korea, following the game's regions doc (settled 2026-09-17).

The rationale is legibility: the game is designed for a general audience, and
country-level granularity would make scenarios harder to relate to. Results will differ
slightly from running EXIOBASE at full country resolution.

#### The rest-of-Asia block is split

EXIOBASE names 44 countries and folds the rest into five blocks. Four of the blocks sit in
one game region each. The fifth, the rest of Asia and the Pacific (`WA`), holds countries of
four, so it is divided between them (`split_blocks` in `engine/regions.py`):

| Part | Goes to | Share |
|---|---|---|
| Pakistan, Bangladesh, Sri Lanka, Nepal, Afghanistan, Maldives, Bhutan | South Asia | 18.8% |
| The Caucasus and the five Central Asian republics | Europe and Central Asia | 12.2% |
| Hong Kong, Macao, Mongolia, North Korea | Mainland East Asia | 12.2% |
| Thailand, Malaysia, Viet Nam, the Philippines, Singapore, New Zealand and the rest | South East Asia and Pacific Ocean | 56.7% |

- **The shares are the members' real GDP in 2011** (World Bank, CC BY 4.0), the year of the
  table being split. North Korea has no GDP figure and so no weight. After 2011 each region
  grows with its own countries.
- **Every part is a scaled copy of the block.** Singapore, Kazakhstan and Pakistan are given
  the same mix of industries, the same household budget and the same emissions per euro.
  This is the main weakness: it gives too little CO₂ to the coal- and gas-heavy parts and
  too much to the rich, service-based ones. The world total is not affected. The Caucasus and
  Central Asia emitted 0.52 Gt of CO₂ in 2011 (CEDS) and get 0.20 Gt this way. In 2023 the
  shortfall is about 0.4 Gt, enough to hide half of Europe and Central Asia's excess over
  the record: that region reads 9% over, and 18% over without the added countries.
- **What the block sells to itself stays inside each part.** The table does not say how much
  of the block's internal trade is between its members. Keeping it at home overstates how
  self-contained each part is; sharing it out would have made Pakistan import most of what
  it uses.
- **Iran stays in Africa and Middle East.** The UN's regions put it in Southern Asia; the
  energy outlooks this project is compared with do not.

- **Only the baseline walk uses the split so far.** The tapes are solved on a world where the
  block is still whole, in South East Asia and Pacific Ocean, because their covers were sized
  there. They move once, together with the change to the 2050 world. `just baseline` builds
  both (`walk_base_2011_agg7` and `baseline_2011_agg7`).

Which country goes where is `game_region_id` in `data/concordances/country_to_exiobase.csv`,
and the observed series (electricity, CO₂, GDP, population) follow the same column.

---

### The baseline walk: economy size

*Provisional — part of the baseline walk, [`baseline_walk.md`](baseline_walk.md). The tapes are solved on its worlds.*

Each region's final demand is scaled by the ratio of its real GDP in the target year to its
GDP in 2011 (`engine/economy.py`). In an input-output table GDP equals final demand, so this
sets the size of each economy; the model does not forecast it. Simplifications:

- **Every final-demand category grows at the same rate**: households, government and
  investment alike.
- **Every product grows at the same rate.** The basket does not shift as incomes rise; that
  is the spending-mix step.
- **Growth is measured at market exchange rates**, in constant 2015 US dollars (World Bank
  series NY.GDP.MKTP.KD), and applied as a ratio to a table in 2011 euros. Only the ratio is
  used, so the currency does not matter; the choice of market rates over purchasing-power
  parity does, and follows the table, which is itself in market prices.
- **Taiwan has no World Bank series**, so Mainland East Asia's growth ratio describes the
  rest of that region. This holds after 2025 too: Taiwan has no rows at all.
- **The table is held by country and summed to regions when the walk loads it.** A region's
  growth ratio is like-for-like only where its countries report at both ends; a country
  with no figure in a year adds nothing to that year.

After 2025 the step needs GDP and population it cannot observe. They follow CMIP7 *Medium*'s
storyline (SSP2), from published paths:

- **The seam at 2025 keeps the record.** Every figure after 2025 is the country's World
  Bank level in 2025 grown along its source's path from 2025, so neither series jumps.
  KC's own 2025 population is 0.8% under the World Bank's for the world (China 1.4% over,
  India 1.3% under); the rebasing keeps the World Bank's level and KC's growth.
- **Population is KC's SSP2** (KC 2026, the 2025-rebased projections), summed over age,
  sex and education. Ten small territories with a World Bank figure and no KC row (Kosovo
  the largest, at 1.6 million) take the growth of the rest of their game region, marked
  `provisional`.
- **GDP is the OECD's long-term path where its file has been fetched** (Economic Outlook
  117, case `BAU1`, which carries the OECD's median climate damage). The OECD's terms
  allow reuse with credit but are not one of the licences this repository commits data
  under, so the file is fetched and the table built from it is not committed. The walk reports which path it used.
- **Otherwise GDP follows the IEA's printed regional rates to 2050** (WEO 2026, Table 2.1:
  2025–2035 and 2035–2050, each a constant annual rate). A country takes the rate of the
  row that names it (the United States, Brazil, the European Union, South Africa, Russia,
  China, India, Japan, Southeast Asia); every other country takes its region's
  *remainder*: the region less its named rows, weighted by World Bank GDP in 2025. The
  IEA's rates are at purchasing power parity and the weights at market rates; the
  remainder is approximate for that reason. These rows are `provisional`.
- **The same remainder rule fills the OECD file's gaps.** The file names 49 countries; every
  other country (Russia, Cyprus, Malta and Taiwan among EXIOBASE's own) takes the growth of
  its OECD region less the countries named in it. Where the named countries are the whole
  region, the region's own path is used.
- **After 2050 the fallback has no source country by country.** Income per head grows 1.6%
  a year in every country (Medium's world rate after 2050, Van Vuuren et al. 2026), times
  KC's population. It leans high for slow-growing rich economies and low for fast-growing
  ones, and its rows are marked `placeholder`.
- **Growth from a purchasing-power path is applied at market rates.** The OECD and IEA
  rates describe GDP at purchasing power parity; they are applied to each country's
  constant-dollar level, and regions are summed at market rates. Summed this way the
  world grows more slowly than the source's own world total (OECD: a factor of 1.68 against
  1.80 for 2025–2050), because the slower-growing rich economies weigh more.

Run alone this step is "the 2011 world, bigger", and overshoots observed emissions. The
overshoot is what the remaining steps have to explain.

### The baseline walk: spending mix

*Provisional — part of the baseline walk, [`baseline_walk.md`](baseline_walk.md). The tapes are solved on its worlds.*

Each region's household basket is moved by the growth in its income per head
(`engine/spending.py`): spending on a product is multiplied by one plus its income
elasticity times the change in income, and the basket is rescaled to its previous total.
This is Cap et al. 2024's Eq. 1 with the elasticities of Bjelle et al. 2021. The step
changes shares only; the economy-size step owns the total. Simplifications:

- **Elasticities are fixed at their 2011 values.** Acceptable to 2025; a saturation rule
  is needed before the step is used to 2050 and beyond (backlog).
- **Fifteen categories.** Products in a category move together, and every fuel and all
  electricity sit in one category whose elasticity is close to one, so the step hardly
  moves household energy use.
- **Game-region elasticities are spending-weighted averages** of the published figures for
  EXIOBASE's 49 regions.
- **Income per head is real GDP per person.**
- **Household direct emissions follow total household spending**, not fuel spending. Cap
  et al. scale them with energy-carrier purchases; that refinement is not made here.
- **Only households shift.** Government and investment keep their 2011 mix.
- **No price effects**, as in Cap et al., who describe this as a very simplified demand
  system consistent with the linear model around it.

In the hindcast the step lowers world CO₂ in 2025 by 0.07 Gt of 52, in line with Bjelle et
al.'s finding that the effect on the total is small.

### The baseline walk: electricity

*Provisional — part of the draft baseline walk, [`../plans/03-baseline-walk.md`](../plans/03-baseline-walk.md).
The tapes are solved on its worlds.*

The walk changes a region's generation mix by changing which of EXIOBASE's electricity
products everybody buys from it (`engine/electricity.py`). The simplifications:

- **Kilowatt-hours are conserved, not money.** Each buyer keeps the electricity it bought and
  takes it from different sources. The table's money per kWh differs several-fold between
  technologies in one region, so a money-for-money swap would change the kWh delivered.
  Purchases are converted at each technology's own 2011 price, reallocated and converted
  back. A buyer's spend on electricity changes as a result.
- **Each source moves by its observed change, from the table's own starting point**
  (2026-11-13). The table's 2011 mix is not the observed 2011 mix: in Russia the table's
  electricity products show 36% of observed generation and in Poland 8%, because
  combined heat-and-power plants are booked under *Steam and hot water supply services*.
  Imposing the observed mix on the electricity products added that coal and gas a second
  time, which is why Europe's emissions rose under the first version of this step. Now
  coal generation that fell by half in the record falls by half in the table, whatever
  share of it the table shows. This is the change-ratio method the walk is built on
  ([De Koning et al. 2016](https://doi.org/10.1080/14693062.2014.999224)). Walking to 2011
  leaves the table as it stands.
- **The steam product is not in this step.** Its heat-and-power plants follow the record and then the number of people
  (*the rest of industry, and other fuel*, below).
- **A new source enters at its observed amount, scaled to what the table shows.** A source
  with under 1 TWh in the 2011 table or record has no ratio to move by. It takes its
  observed TWh times the share of the region's 2011 generation that the table's
  electricity products hold (66% in Europe and Central Asia, 97% or more in USA and
  Canada and Mainland East Asia).
- **Wind and solar follow a recipe from outside the table** (2026-11-13). The table prices
  solar PV between under 1 and 194 million EUR per TWh by region and gives it up to 214 g
  of direct CO₂ per kWh, so its columns cannot be scaled. Each region's wind and solar
  column is replaced: no direct emissions, and purchases worked out from what the fleet
  cost to build and run (next section). The column's other accounts — labour, land,
  water, materials used directly — are set to zero and should not be read.
- **Other technologies stay as the 2011 table describes them** — the same inputs and the
  same emissions per kWh. Efficiency gains within coal or gas plant are not in this step.
- **A technology the table cannot describe, and that has no recipe, is represented by a
  stand-in.** Where a region's 2011 table holds under 1 TWh of a technology, or under 0.1%
  of its generation, or prices it more than four times above or below the regional average
  per kWh, its share is given to the region's other technologies of the same class (clean
  or fossil). With recipes for wind and solar this now covers bioenergy and geothermal in
  some regions: under 2% of generation in every region in 2025, down from a fifth in
  Mainland East Asia.
- **Three small products are left alone**: solar thermal, tide and wave, and "electricity
  n.e.c.", together under half a per cent of 2011 generation.

Observed generation is Ember's yearly electricity data (CC BY 4.0), summed from countries to
game regions. Countries outside EXIOBASE's 44 are assigned to its rest-of-world blocks by
continent, which is an assumption about those blocks' membership.

### The baseline walk: wind and solar recipes

*Provisional, as above.*

A wind or solar kilowatt-hour is described by what its fleet costs (`engine/technology.py`,
`jobs/technology_recipes.py`, inputs in `data/baseline/technology_costs.csv`). The
simplifications:

- **A fleet, not a vintage.** The plant generating in a given year was built over many
  years at different costs. Each year the fleet uses up one twenty-fifth of what each unit
  cost (a 25-year life, straight-line), and that is what it buys from the industries that
  make it. This matches how the baseline holds all other capital
  ([Södersten et al. 2018](https://doi.org/10.1021/acs.est.8b02791): the consumption of
  fixed capital, not investment). A unit counts for half of the year it was built in.
- **One world cost per build year.** IRENA's world average installed cost for 2010 and for
  2024 (solar PV USD 5,283 and 691 per kW; onshore wind USD 2,324 and 1,041, in 2024
  dollars) are joined by an experience curve on world installed capacity. Between those
  years the two figures imply a cost fall of 31% per doubling of capacity for solar and
  26% for wind. Before 2010 cost is held at its 2010 level. Regions differ in when they
  built and how much their fleets generate, not in what a kilowatt cost: China's cheaper
  plant and Europe's dearer plant are averaged away.
- **Onshore costs for all wind, utility-scale costs for all solar.** Offshore wind and
  rooftop solar cost more.
- **Which products the money buys** follows
  [Wiebe et al. 2018](https://doi.org/10.1186/s40008-018-0118-y) (SI Table SI1) for
  capital. For running costs it is our own assumption, marked `placeholder` in the ledger:
  60% is bought (business services, insurance, parts) and 40% is the operator's own labour
  and rents.
- **Inputs are sourced as the region sources them.** A recipe says how much electrical
  machinery a kWh needs, not where from. Each input is split between supplying regions in
  the shares in which the generating region bought that product in 2011, all buyers
  together.
- **The price of a kWh is its cost with a return on capital**: depreciation, running costs
  and a 5% real return on the money tied up (IRENA's assumption for OECD countries and
  China). The return is value added. The price decides what buyers spend on electricity
  and has no effect on emissions.
- **Money is brought to 2011 euros** by the US consumer price index and the 2011 exchange
  rate, the same route as every other conversion here.

What comes out: the world's solar fleet delivers at about 175 EUR per MWh in 2011 and 39 in
2025; its wind fleet at 48 and 33. **After 2024 cost follows the learning rates of
[Way et al. 2022](https://doi.org/10.1016/j.joule.2022.08.009)**: 20% cheaper per
doubling of world capacity for solar (exponent 0.319) and 13% for wind (0.194), starting
from IRENA's 2024 cost. Way et al. fit those rates on forty years of cost against
cumulative generation; here they are applied to installed cost against cumulative
capacity, which is a transfer, not a fit. The steeper rates IRENA's two points imply are
kept for the years between them, as the record. On the central path for capacity a solar
kilowatt built in 2050 costs about 184 euros (2011) rather than 118 on the old curve, and
a wind kilowatt 373 rather than 236. The rates are rows of `technology_costs.csv`.
Running costs are held at their 2024 level.

### The baseline walk: electricity use

*Provisional, as above.*

The economy-size step leaves every buyer using as much electricity per unit of output as
in 2011, so modelled generation grows with GDP. This step multiplies every purchase of a
region's electricity by one factor, so that the region's generation changes as Ember
records it (`engine.electricity.scale_electricity_use`). In 2025 the factor is 0.80 in
Europe and Central Asia and in USA and Canada, 0.98 to 1.04 in South Asia, South East Asia
and Latin America, 1.15 in Mainland East Asia and 1.08 in Africa and Middle East, where
electricity use grew faster than the economy.

- **One factor per region, for every buyer.** Households, steelworks and offices all move
  together. The step cannot say who became more efficient or who electrified.
- **The saving is not re-spent.** A buyer that needs less electricity is treated as more
  efficient, and its money is not moved to other purchases.
- **It is set from the record, so it explains nothing.** This is the hindcast's stand-in
  for the design's rule that electricity demand is a result of other steps (electric
  vehicles, heat pumps, industry). It measures how much those steps, once built, have to
  add up to. After 2025 a need for electricity, worked out from income and data centres, takes
  the record's place (see *The baseline walk past 2025: electricity*).

### The baseline walk past 2025: held steps, snapshots and warming

*Provisional, as above.*

The walk runs to 2100 in snapshots: 2015, 2019, 2025, then every fifth year. The two economy
steps read GDP and population to 2100, the electricity steps follow a forward rule (next
section), and each use of fuel has a path to 2100 (the sections after). The
simplifications:

- **A step can be held, and says so in a row.** A held step has a row in
  `data/baseline/held_steps.csv` naming the step, the first year it is held and the year it
  is held at, with a status of `held`. A held row wins over the step's forward rule. The
  walk refuses to build a year for which a step has neither an input nor a held row, so
  nothing is held by omission. No step is held in the committed table.
- **The growth-only curve is a run of its own.** Run `growth_only` of `just walk-baseline`
  walks economy size and spending mix alone, with both electricity steps held at 2025 (by
  rows the run makes in code) and no intensity step. It is the frame every later step is
  measured against: what growth does if nothing else changes after 2025.
- **Five-year snapshots, straight lines between.** A cumulative total (CO₂ from 2024 to
  2100) adds a figure for every year, read off a straight line between the snapshots on
  either side. Where the curve bends, this is off by a fraction of a year's emissions per
  five-year span.
- **Warming on a CO₂-only basis.** The scoreboard turns cumulative fossil and industrial CO₂
  into warming as 1.27 °C in 2023 (the marker workbook's median) plus 0.45 °C per 1,000 Gt
  emitted from 2024, likely range 0.27 to 0.63 (IPCC AR6 WG1, SPM D.1.1). Methane, nitrous
  oxide, aerosols and land-use CO₂ are left out, so the figure is below a full-gas
  temperature for the same path, and is set beside Medium's on the same rule rather than
  beside Medium's published temperature.

### The baseline walk past 2025: electricity

*Provisional, as above; marked `placeholder` where it is crude.*

After 2025 each region's electricity is worked out in two halves: how much is needed
(`jobs/electricity_demand.py`, `engine/need.py`) and what makes it
(`jobs/electricity_forward.py`, `engine/electricity.py`, `engine/plant_stock.py`). The
numbers are rows of `data/baseline/electricity_demand.csv` and
`data/baseline/electricity_forward.csv`. The generation is made from those rows and the 2025
record each time the walk loads, so a changed number is one edit.

*What is needed:*

- **Electricity per person depends on income alone,** along one curve for the world that
  levels off at 8,000 kWh a year. Climate, prices, industry and the shape of cities are left
  out. The curve is fitted on how countries moved over ten- and twenty-year windows, not on
  where they stand, and ceilings from 8,000 to 12,000 kWh fit about equally well. 8,000 is the
  lowest of them, so it leans low for a rich world.
- **Each region keeps its own distance from the curve,** fading by 1% a year. The fade is also
  weakly fixed by the record.
- **On years held back from the fit (2011–2022)** the mean error per country was 31%, against 60%
  for no change, 39% for growing with income and 49% for the country's own trend. Weighted by
  TWh, the curve and growing with income tie at 13%.
- **Data centres are a named assumption** on top: the IEA's path to 2030, then a share of
  world electricity with a ceiling of 7%. Regions' shares of them never change.
- **Electric vehicles are a part of their own**, from the road step below. **Heating that moves off
  fuel** joins the same way from 2051, from the buildings step.

*What makes it:*

- **Clean supply is an input and fossil plant fills the gap.** Solar and wind take a share of what
  hydro, nuclear and the other clean sources leave. The share follows an S-curve from the region's own in 2025 to a
  ceiling, as Way et al. 2022 model deployment. It does not respond to cost, to the price of fossil fuel or to the grid.
- **Storage sets the ceiling on that share** (since 2026-12-23, [plan 04](../plans/04-power-pathways.md), task 1). Batteries hold 0.3 hours of average use now, 0.9 in
  2035, 1.8 in 2050 and 4 in 2100; Ember's hourly model says how much of a steady need that lets solar and wind meet, by region. World: 72, 74 and
  79%. The hours are the named assumption, and past 2035 they are our own. The range is storage that stops at 2035's level with
  building that stops at 60%, to 12 hours in 2100. What is left stays fossil, standing in for the firm power that runs when sun and wind do not. A region
  rich in hydro and nuclear has less left to fill, and needs less fossil plant. *Before*, one number did this: 75%, with 60 and 90% as the range. Applied to all generation, as it was at first,
  it left Europe and Latin America with almost no fossil power by 2050 under frozen policy.
  No published source states a maximum share, and the record cannot choose one. 75% had been read off the IEA's net-zero mix for 2050; it
  turns out to be about what two hours of battery allow. Firm power and plant age by region are still to come.
- **The rate is chosen, not fitted.** A logistic fitted to the world share 2011–2025 runs
  at 0.157 a year. The central rate, 0.12, is slower and puts 2035 near the IEA's Current
  Policies level. The low case has 0.10 and the high case the fitted 0.155. 
- **Each region builds halfway between that shared rate and its own** (since 2026-12-23, [plan 04](../plans/04-power-pathways.md), task 3). Its own is the
  logistic fitted to its share from 2015 to 2025: 0.13 a year in Europe and in USA and Canada, 0.16 in the two southern Asian regions, 0.20 in Mainland East
  Asia, 0.21 in Africa and the Middle East, 0.24 in Latin America. Carried on alone, a region's own rate overshoots, because early growth looks faster than it
  lasts; the shared one undershoots. Fitted on seven years and asked for the next three, from five starting years, halfway misses by 0.8 points of
  share, the shared rate by 1.4 and the region's own by 1.3. Halfway is a round number, not a fit. The test looks three years ahead and we use it for 75,
  so it says nothing on whether policy or cheap gas slows a region later. *It lowers fossil power*: 24% of the world's electricity in 2050 against 28% with
  one rate, where the IEA has 31% (Current Policies) and 23% (Stated Policies). The low case has the shared low rate alone.
- **Nuclear follows the IEA's Current Policies world growth** (48% above 2025 by 2035, twice
  2025 by 2050, level after; read from the 2026 outlook's text, which gives "about 4% a year" and
  "more than doubles"). Half of the added part goes to regions by the nuclear they made in 2025, and half by how
  much more electricity they will need (since 2026-12-23, [plan 04](../plans/04-power-pathways.md), task 2; until then all of it went by need). The
  half is our own number. The first half stands for sites, trained people and rules that exist already. No list of plants under construction is
  used, so China still gets less than it is building.
- **Hydro, bioenergy and geothermal go on at their own record's pace, and fade** (same date). Each region adds a year what it added between
  the averages of 2011–2015 and 2021–2025 (Ember), and that addition halves every 25 years. The 25 is our own placeholder: the best sites go first.
  It leans low for the world, where it uses under half of the hydro that Xu et al. 2023 find still worth building. It may lean high for Mainland East
  Asia, which nearly doubles its hydro by 2100. *Before*, hydro was held per head and the other two at 2025.
  Tested on 2021–2025 from the years before, the pace beats "no change" for bioenergy, ties for geothermal and is slightly worse for hydro,
  because those were dry years and China built less.
- **Fossil plants last 45 years (coal) or 35 (gas, oil).** Provisional: the figures are
  conventional and no primary source has been read for them. Age is read from the year
  capacity was added since 2000 (Ember); what stood in 2000 is taken to be evenly aged.
  Plants run at their 2025 hours, all less when less is needed. New ones are split between
  coal, gas and oil like the region's additions since 2015.
- **Backup plants are counted in a report and not built in the walk** (2026-12-24, [plan 04](../plans/04-power-pathways.md), task 4). If each region keeps as much
  firm plant for its use as in 2025, the world needs 5,100 to 7,900 GW of fossil plant in 2050, by whether batteries count, and the walk has 3,500. The rest
  would seldom run, so little CO₂ is missing; the steel, concrete and money are.
- **Extra need burns fossil fuel.** Clean supply is planned for the walk's own need. A need
  handed in beside it moves fossil generation one for one
  (`electricity_forward.forward_generation`, `clean_planned_for`).
- **Fusion is a named assumption:** nothing before 2060, growing with the cube of the years
  since to 100 GW in 2100. It is carried by the table's nuclear product.
- **Carbon capture and removal are outside the table.** Both are zero to 2050 and then grow in a straight line, to 0.47 Gt a year captured at
  plants and 0.40 removed from the air in 2100. They are taken off the world's CO₂ after the walk (`jobs/capture_removal.py`), belong to no region, and use no
  electricity in the model. Leans low for the power removal would need.

### The baseline walk: steel and cement by tonnes

*Plan 03 task 9.*

Until this step, steel and cement grew with the economy like everything else. The record says
otherwise: a country builds once, then mostly replaces. So the walk now sets how many tonnes
each region makes, and the table is scaled to make exactly that.

**To 2023** the tonnes are the record's: cement from Andrew's dataset, steel from the US
Geological Survey. Steel in 2011 was typed in from a table in a PDF (84 countries; they sum to
1,538 Mt where the survey prints 1,540).

**After 2023** they follow a rule with three parts. Income sets the stock of steel or cement a
person's share of buildings, roads and machines comes to: an S-curve, one for the whole world. A
build speed sets how much of the gap to that stock is closed each year. What is made is the new
building plus the replacement of what wears out. A fast builder peaks high and early and then
falls; a slow one climbs to a low plateau.

- **Income and population are the only drivers.** City growth, investment and age are left out
  on purpose, and each part of the rule is a separate function so that one can be added
  ([Start simple, leave a socket](baseline_walk.md#start-simple-leave-a-socket)).
- **Each region has one build speed, for good.** It is fitted on the region's own tonnes,
  2011–2023. Regions differ by up to twenty-five times (cement: 0.5% of the gap a year in USA
  and Canada, 13% in Mainland East Asia). South Asia's own speed for cement, 2.1%, falls
  between the Latin American pattern (1.0%) and the East Asian one (4.7%), where the designer
  wanted it, without being set there.
- **The rule is weak over a decade or two.** Fitted on 29 countries to 2000 and tested on
  2001–2019, its mean error is 0.35 of a country's cement, where assuming no change gives 0.32.
  For steel it is 0.62 against 0.38, clearly worse. It is used because "no change" cannot say
  what happens when a region's income triples, and because its shape (a hump, then a plateau)
  is the record's. The yearly figures before about 2040 deserve little trust. World cement in
  2024, which was not fitted, comes out at 3,884 Mt against 3,871 on record; South Asia is 8%
  high and Mainland East Asia 3% low.
- **Steel's curve is partly borrowed.** Early steel records are thin, so its ceiling is
  published (13 tonnes a head; Pauliuk, Wang and Müller 2013), its lifetime of 40 years is a
  provisional figure from the stock literature, and its climb with income is cement's.
- **Steel is counted where it is made, not where it is used.** A region that imports its steel
  looks like one that builds slowly. Africa and the Middle East's speed (0.4% a year) is
  probably this. Leans low for the regions still to build, and so for the world after 2050.
- **Mainland East Asia falls very far**: cement from 2,091 Mt in 2023 to 429 in 2050 and 80 in
  2100. By 2100 that is under 100 kg a head, below any built country today (110 to 400). Its fast
  speed means the stock is finished early and then outlasts a falling population. Leans low.
- **Cement lasts 80 years in the rule**, the longest value tried, so the data might prefer
  longer still. It sets the plateau.
- **Near-zero steel and cement plants are left out**: under 2% of either to 2050.

**How tonnes reach the table.** A region's output of the steel and cement products is its 2011
output times its tonnes in the year over its tonnes in 2011. Every buyer's purchases of that
product are scaled by one factor, so the split between buyers is kept. Prices are 2011's, so
money moves with tonnes. The money saved on steel is not re-spent.

**Cement's chemistry.** Heating limestone gives off CO₂ whatever the fuel. That is 64% of the
cement product's CO₂ in the 2011 table. It follows Andrew's record per tonne to 2023 and stays
level after, out of reach of the crude intensity step, whose rates are about energy.

### The baseline walk: road transport

*Plan 03 task 11.*

**What counts as road.** The table says how much road fuel each industry and each region's
households burn ("Energy Carrier Net TROA", in TJ). At 72 tonnes of CO₂ per TJ, between petrol (69.3)
and diesel (74.1), that is 5.07 Gt in 2011, against 5.32 in CEDS; every region is within 17%. It is
kept in an account of its own beside the table's CO₂ (`jobs/sector_groups.py`, `split_road_co2`).
Power plants' own vans are left out: they are 3% of road fuel and their recipes are replaced elsewhere.

**To 2023** each region's road CO₂ changes as CEDS says it did. **After 2023** it follows a rule in
four parts, each a function that can be replaced on its own (`jobs/road_transport.py`):

- **How much people drive follows income,** along one curve for the world, measured as the fuel
  they would burn if every vehicle burnt fuel: 4,000 kg of CO₂ a head at most, half of it at $40,000
  a head. Prices, density, public transport and cars per head are left out. A ceiling that falls
  with density (Dargay et al. 2007) is the next thing to add; it is where a compact-cities tape
  would act. A region keeps its own distance from the curve, fading by 1% a year.
- **The same driving takes 0.25% less fuel each year.** Fitted with the curve, on countries of ten
  million people or more, 1980–2022. The record cannot tell the two apart well: ceilings from 3,000 to
  8,000 kg, with yearly falls from 0 to 0.75%, fit almost equally. On years held back (2011–2019) the
  curve missed by 11% weighted by size, against 17% for no change and 13% for growing with income.
- **Electric shares of sales climb an S-curve** from each region's own 2025. The ceiling (95%)
  is the designer's choice and the same everywhere. The speed is set by region where the IEA's *Global EV Outlook
  2026* gives a share for 2035 on current policies, and is 0.06 a year elsewhere. Those shares are inputs here,
  so agreement with the IEA on electric cars is no check on the walk. For Europe and Central Asia the European Union's "over 90%"
  is lowered to 80% for the countries outside it, by our estimate. Trucks have a figure of their own
  in Mainland East Asia (60%) and take 0.06 elsewhere. Sales shares outside the three
  big markets are our estimates from a few countries' published figures.
- **The fleet follows as vehicles are replaced.** Cars last 13 to 20 years by region, trucks 15. A
  car scrapped is as likely to be electric as any other on the road. The trade in used cars is left out: it would
  slow poorer regions, which buy other regions' old petrol cars.

**Cars and trucks are 60 and 40% of road CO₂ in every region**, from world figures for 2018 (Our World
in Data). Poorer regions probably have more freight. Two- and three-wheelers count as cars.

**Electric vehicles draw 1.1 kWh for each kilogram of CO₂ not burnt**, between the IEA's figures for
2025 (1.0) and 2035 (1.2). What is drawn beyond 2025's is added to the region's need for electricity,
and power stations meet it. What was drawn by 2025 is already in the generation record.

**Left out, all leaning high or unknown:**

- *Fuel is still bought.* The step changes what vehicles emit, not what people and firms buy. So
  the money saved on fuel buys nothing else (leans low). Refineries emit for the fuel burnt alone (*crude intensity*, below).
- *One factor per region* for households and every industry. A bakery's vans and a family's car
  change together.
- *Making electric cars* costs what making petrol cars did in 2011: no batteries. Leans low.
- *Biofuel* is inside the 0.25% a year and has no line of its own.

### The baseline walk: buildings

*Plan 03 task 12, the simple version.*

**What counts as buildings.** The CO₂ of trade and services in the table, and of households' own fuel, both without
road fuel: 3.18 Gt in 2011, against 2.80 for homes and commercial buildings in CEDS. Only the change is
used, so the difference in level stays. Heat networks are under power and heat.

**To 2023** each region changes as CEDS says it did. **After 2023** (`jobs/buildings.py`):

- **Each region keeps its own level for good,** because climate sets it. The fit was a little better when countries' levels drew together
  by 1% a year (error 29% against 30%), and that was refused: it would send India toward Russia's heating.
- **Fuel moves with income as 1 ÷ (1 + $8,000 ÷ income), and falls 1.25% a year for the same comfort.** Fitted on
  countries of ten million people or more that burnt at least 10 kg a head in every year, 1980–2022. Below
  10 kg the record is close to nothing and its ratios are noise. The record cannot tell the pair apart from $5,000 with 1%, which leaves
  about 80 Mt more in 2050. On years held back (2011–2019) it missed by 15% weighted by size, against 14% for no change.
- **The 1.25% holds everything that cut fuel in the past:** insulation, better boilers, coal giving way to gas, and heating
  that moved to electricity or heat networks. It carries on to 2100. Leans low if the easy part is done.
- **From 2051, 0.8% a year of what still burns fuel moves to electric heating** (0.3 to 1.5), on top of the 1.25%. A named
  assumption: nothing published says what frozen policy does to boilers after 2050.
- **A kilogram of CO₂ not burnt takes 1.5 kWh:** a 90% efficient gas boiler replaced by a heat pump that gives three units
  of heat per unit of electricity. Leans high where the boiler burnt coal or oil, and low where plain electric heaters replace it.

**Cooling has no part of its own.** The curve of electricity against income was fitted on hot countries as well as cool ones.
If cooling were missing from it, hot countries would have outgrown it. From 2011 to 2022 the middle one of 29 was
3% above it; from 2000 to 2022 the middle one of 26 was 27% below. A separate part would count it twice. A warming climate adds to cooling and is not in the curve (leans low).

**Left out:** floor area (income stands in for it), the mix of fuels, warmer winters (8 to 9% less heating by 2050
in Europe, North America and East Asia, R13; leans high), and wood and dung, which the CO₂ record does not count. One
factor serves every household and service in a region. Gas is still bought; its supply emits for the gas burnt alone.

### The baseline walk: aviation and shipping

*Plan 03 task 17, the simple version.*

**What counts.** The CO₂ of air transport, and of sea and inland water transport, in the table: 0.75 Gt each in 2011, against
0.77 and 1.02 in CEDS with international trips in. Only the change is used, so the differences in level stay, and the walk's
ships lean low by a quarter.

**International trips** are one figure for the world in CEDS. A region's share is its own airlines' and ships' CO₂ in
the 2011 table, scaled so that the world meets the record, less its domestic trips; it is then held for every
year. This follows who flies the aircraft and runs the ship, as the table does, and not who travels or
whose goods they are. China's airlines have grown faster than the world's since 2011, so its share leans low and Europe's high.

**To 2023** each region changes as the record says it did. **After 2023** (`jobs/aviation_shipping.py`):

- **Flying moves with income as 1 ÷ (1 + ($20,000 ÷ income)²),** each region keeping its own level. Fitted on the domestic flights
  of the 45 countries that had at least 1 kg of CO₂ a head in every year, 1980–2019 (error 26%, weighted by CO₂). International flights are assumed to follow
  the same curve, since no open record gives them by country. The fit stops at 2019 to leave the pandemic out.
- **It lost on held-back years.** Fitted to 2011 and tested on 2011–2019 it missed by 32%, against 23% for no change and 10% for
  growth in step with income. Kept because a rule without a ceiling would run to 2100 unchecked. Leans low.
- **Aircraft use 0.9% less fuel a year for the same travel to 2050** (IEA, Current Policies), 0.45% after. The fit gives 1.5% for 1980–2019;
  part of that was fuller aircraft, which cannot go on.
- **Freight grows as fast as world GDP, and ships use 1.5% less fuel a year** to 2050, 0.75% after. The pair is fitted together on the world's
  ships, 1980–2019 (error 6%, against 34% for no change). All regions' ships share one path.
- **The halving after 2050** is plan 03's fallback for a rate with no mechanism (R17).

**The pandemic.** The walk starts from 2023, when aircraft burnt 8% less than in 2019. No catch-up is added (leans low by about 0.1 Gt: the IEA has 1.06 Gt in 2025, this rule 0.97).

**Left out:** new fuels, contrails, the coal and oil that ships will no longer carry (leans high), and trains in place of flights.

### The baseline walk: the sector record

**The record.** CEDS v_2025_03_18 (Hoesly, Smith et al. 2025, CC BY 4.0), summed into game
regions and the sector check's groups. It replaces EDGAR's booklet, whose CO₂ series is
CC BY-NC-ND and could not be committed; with CEDS the check runs on a fresh clone. CEDS ends in
2023, so the check's last year moved from 2024 to 2023.

- **Refineries, coke ovens and other fuel making ("other transformation", 1.75 Gt in 2011) are
  fuel supply**, where EXIOBASE puts their products (coke, motor gasoline and the like). An
  inventory sometimes puts them with power; the change compared would then differ.
- **China's "other transformation" more than doubles after 2019** (0.35 Gt in 2019, 0.56 in
  2020, 0.83 in 2022, 0.91 in 2023), in steps, with no matching fall in China's industry rows.
  Its own 2011–2019 series is flat at 0.28 to 0.41 Gt. It may be a change in the underlying
  energy statistics rather than in refining and coking; it has not been checked against the
  detailed CEDS file. It lies after the fit years, so no rate rests on it; it shows up only in
  the 2023 test, as most of East Asia's fuel-supply miss. The table keeps it as published.
- **Process CO₂ is its own group in the record** (cement, lime, chemicals, iron and steel:
  2.9 Gt in 2011). The walk's table cannot split it from fuel, so the check adds it back into
  industry; the steel and cement step reads cement's from Andrew's dataset.
- **Farm, forestry and fishing fuel** (0.43 Gt) is paired with the walk's agricultural
  products, and **waste incineration** (0.04 Gt) with waste treatment. The fuel use CEDS cannot
  assign (0.2 Gt, including military) is put with industry.
- **International aviation and shipping** (1.35 Gt in 2011) are given by CEDS for the world only.
  They are shared out between regions (see *aviation and shipping* above), so the walk's air and sea transport
  meets the same trips in the record.
- **Coal-seam fires** (0.05 Gt a year, held flat by CEDS) are not counted.

### The baseline walk: the rest of industry, and other fuel

*Plan 03 tasks 18 and 19, the simple version.*

**What counts.** Five uses of fuel, each set to the record's change to 2023 and then to a rule (`jobs/other_fuel.py`).

**Industry other than steel and cement** is the record's industry, fuel and processes, less steel, cement's chemistry and the fuel of
cement, glass, brick and lime: 4.50 Gt in 2011. In the table it is every industry product but steel and cement, glass and brick among
them: 4.15 Gt. Only the change is used.

- **Fuel moves with income as 1 ÷ (1 + $40,000 ÷ income), and falls 2% a year for the same goods.** Fitted on the 63 countries of ten million
  people or more that emitted at least 50 kg a head in every year, 1980–2022 (error 33%, weighted by CO₂, against 56% for no change and
  80% for growth in step with income). The record cannot tell the pair apart from $20,000 with 1.5% or $80,000 with 2.5%.
- **On years held back (2011–2019) it missed by 34%, and no change by 18%.** China is most of that: its other industry fell while its
  income grew by half. Without China it is 24% against 20%.
- **After 2050 the fall halves** (R17's fallback). Buildings' fall does not halve, because heating also moves off fuel there at a stated
  rate. Halving industry's adds 1.4 Gt in 2100.
- **Where goods are made does not shift.** A region's industry follows its own income (leans low where industry is arriving, high where
  it is leaving).

**Heat plants, farms, railways and pipelines, and waste** burn after 2023 what each region burnt a head in 2023. A use under 5 Mt in a region's 2011 record
follows people from 2011. On 2011–2019, no change per head against a fitted curve: heat 26% and 24%, farms 18% and 17%, railways and pipelines 19% and 22%,
waste 7% and 7%.

- **Heat holds China at its 2023 level a head,** after it rose by two thirds in twelve years. If that growth was the end of building out heat networks,
  this is right; if not, it leans low.
- **CEDS books 3.7 Gt under heat plants in 2011 and the table 1.4,** because plants that make both heat and power sit under electricity in the
  table. The change is read from one and applied to the other; the two are checked with power, as one group.

### The baseline walk: crude intensity

*Placeholder, plan 03 task 5; cut down by tasks 18 and 19.*

What is left for it: CO₂ per tonne of steel and of cement's fuel, and CO₂ per unit of fuel supply. It lands in emission rates only
(`S`, the CO₂ row): output is untouched.

**The fuel still burnt.** Every buyer is taken to need fuel in step with its CO₂ per unit of output against 2011, all fuels together, and the
chain among fuels is solved, so that less petrol needs less crude oil (`engine/fuel_chain.py`). Each fuel product's emission rate is
multiplied by the share of its output still needed. Gas wells booked as investment, and fuel put into stock, burn nothing themselves: they move
with the fuel the burners need.

- A buyer that changes fuel looks like one that burns less. Fuel bought as a raw material falls with the rest (leans low).
- Purchases stay as they are, so the money for fuel not burnt still reaches the refinery and its other suppliers.
- Cement's chemistry counts as fuel in cement's ratio (leans high, a little).

**Fuel supply's rate** is fitted for each region so that, after that cut, it changes from 2011 to 2019 as the record does. It is carried to 2025,
tested on 2023, and zero after: a unit of fuel takes what it takes in 2025. Mainland East Asia misses by 0.6 Gt in 2023,
from the jump in China's record described above.

- **Steel, and the fuel cement burns, have rates measured and not fitted**: the
  world's CO₂ per tonne over 2011–2019, −1.5% a year for steel and −2.9% for cement's fuel, the
  same in every region. Cement's fuel is read from the fuel of cement,
  glass, brick and lime together, the finest the record gives. Carried on to 2023 it falls too
  far: 0.23 tonnes of CO₂ per tonne of cement against 0.27 on record.
- **After 2025 they fall 1.2% a year:** energy per tonne of material or unit of value added across industry in the IEA's Current Policies to
  2035 (*World Energy Outlook 2026*, chapter 3, p. 148), carried to 2050, then halved. Energy is not CO₂, so it leans high where steel moves from
  coal to scrap and power.
- **It depends on the other steps,** and is re-fitted when they change (`just fit-intensity`).
  The fit reads only 2011–2019, so a change to a step's rule after 2025 leaves it as it is.
- **Only the CO₂ row moves.** The extension's other rows, the GHG total among them, keep their
  2011 rates in the saved worlds. The row is rebuilt when a tape is solved
  ([The tapes are solved on the walked world](#the-tapes-are-solved-on-the-walked-world)).

## IO / pymrio model

### Actions target different IO matrices — and that matters for performance

Each action type modifies a different part of the underlying IO system:

- **REDUCE** and **Y-side SWAP** modify final demand (Y). Recalculating from here is
  cheap: total output `x = L·y`, then the satellite accounts. The Leontief inverse is
  unchanged and can be cached with the baseline.
- **BUILD (construction phase)** adds to the investment column of Y — also cheap.
- **BUILD (post-build)** and **Z-side SWAP** change technical coefficients (A) or the
  stressor matrix (S). These need a full recalculation: A, then L = (I − A)⁻¹, then the
  downstream chain. On the 9800 × 9800 EXIOBASE system that is seconds to minutes.

The engine should not blindly call `calc_all()` after every change. Functions in
`engine/io_tables.py` should return enough information for the caller to choose the
minimal recalculation path. *Y-side tapes are the MVP path for this reason.*

### Basic prices vs purchaser prices

EXIOBASE records all monetary values in **basic prices**: what the producer receives,
excluding taxes on products and trade and transport margins. When a player budgets
a BUILD project, they are thinking in **purchaser prices** — the full cost to the buyer,
including taxes, trade margins, and transport.

```
Purchaser price = Basic price + Taxes on products + Trade margins + Transport margins
```

The correct implementation uses EXIOBASE's `TT` (taxes and subsidies on products) and
`TTM` (trade and transport margins) matrices to convert sector-by-sector. For now,
`engine/prices.py` uses a **universal markup of 1.20** (20%) as an approximation, in the
middle of the typical range for construction and manufactured goods (1.15–1.25). Services
tend to be lower; tax-heavy energy products can be much higher. Proper TT/TTM conversion
is a backlog item.

Player-facing prices should always be quoted in purchaser prices. Internal engine
calculations use basic prices throughout.

### Product-by-product (pxp) IO table

Red Worlds uses EXIOBASE 3.8.2's **product-by-product (pxp)** monetary table
(`IOT_2011_pxp.zip`). The 2011 year is the latest in 3.8.2 with complete,
non-extrapolated supply-use data, and 3.8.2 is the last release under CC BY-SA 4.0. The
pxp table is preferred over industry-by-industry because product-level classification
maps more naturally to the player actions (building a technology, swapping a consumer
product) and to the scenario categories in `data/concordances/exiobase_to_scenario.csv`.
The capital use matrices are also published at pxp resolution for 2011.

### Monetary units and currency conversion

EXIOBASE monetary values are in **2011 million EUR at basic prices**. Red Worlds converts
all monetary values to **2026 constant million USD** before exposing them to players:

- The average 2011 EUR/USD exchange rate (ECB): **1.3917**
- The US BLS CPI-U deflator ratio 2026/2011: **≈ 1.489**
- Combined factor: **≈ 2.072** (1 MEUR 2011 ≈ 2.07 MUSD 2026)

The cached 2011 baseline stays one step from source, in 2011 MEUR. Player-facing BUILD
budgets are converted back through the purchaser-price markup and the 2.072 currency factor
before being injected into that table. Exported GDP impacts state the table unit explicitly.
A future walked 2050 baseline may choose to persist in 2026 MUSD, but the unit must travel
with the artifact rather than be assumed.

---

## What the game sends and what it expects back

The game's finale resolves dice, variance and civic effects itself and sends this engine a
tape id, the realised **outcome fraction** of that tape's physical ceiling, and a push
level. The tape record carries everything physical (region, product groups, ceiling,
reference cost and build time, deployment curve). The engine derives its own inputs from
those and returns the cumulative delta, the annual curve and the GDP impact. Full contract:
[`red_carbon_contract.md`](red_carbon_contract.md) §4; data shapes:
[`game_mechanics.md`](game_mechanics.md).

The shared abatement unit, the brick, is **one nuclear reactor** (Nathan, 2026-12-23; ten until then): 1.2 GW, 9.5 TWh a year.
One plant is a thing a person can picture and be for or against, where ten are a programme. On the walked world it is worth
**0.179 Gt CO₂e** for a game that opens in 2050 and 0.231 for one that opens in 2040. **How much of each
intervention equals a brick is a question this engine answers**, per region.

---

## Keeping the wings in line

<a id="keeping-the-wings-in-line"></a>

A player who finds that building always beats reducing will build every time, and the game
stops being about the choice. So the three wings are kept close enough in value that picking
one is a question about *how you want to act* rather than arithmetic.

### How it is handled: one anchor, and a spread around it

Balance here is not a per-tape dial. It is one shared anchor plus a deliberate spread.

**The anchor is the golden tape.** Brick-calibrated tapes use the same reference value — one
reactor, currently 0.179 Gt CO₂e over 2050–2100. A tape's cover magnitude is then
*derived* from that: 1.7 GW of geothermal, 2.5 million homes, 0.3% of a basket are
answers to "what equals a brick?", not numbers anyone picked. They land on unrelated-looking
figures precisely because that is what equal climate effect across unlike interventions looks
like. A tape's supply may honestly be short: Smart Grid's cover is half the region's grid, so there are only two of them.

Covers are sized once, for a 2050 opening. The table also says what magnitude would be exactly one brick, for
each tape and either opening, so a 2040 opening needs no re-sizing by hand. They are rounded to numbers that can be said aloud,
which leaves each within 7% of a brick in 2050 and 8% in 2040.

**The spread is what distinguishes tapes.** With expected value held equal, what makes one
tape different from another is the *distribution* around it — how wide the outcome band is,
how it fails, how abrasive it is civically. That is the design lever, and it is the game's to
pull. Equal expected value with unequal variance is a real choice between real strategies;
unequal expected value is just a right answer and a wrong one.

So the engine's job is to report what a tape is worth, and the anchor keeps those reports
comparable. The distribution work happens game-side and does not touch the model.

### What has actually been needed

**Nothing yet.** No tape's modelling has been adjusted for balance, and the wings have not
had to be weighted differently. Recorded here so the absence is legible: if a future reader
finds this section elaborate, it is because the *principle* was worth settling early, not
because the practice has been extensive.

When an adjustment is needed it happens **here, in the open, labelled, with the
physically-derived figure kept beside it**. The one thing that will not happen is a number
moved quietly: a ceiling changed for balance says so in its `regional_ceiling_basis`.

That record is worth keeping for its own sake. *How much* a model has to be bent to make
three climate strategies feel equally worthwhile is a real finding about those strategies,
not just about the game. If building needs no help and reducing needs a thumb on the scale,
that is telling you something about the world.

### The anchor itself is under review

Whether "the same brick" is well enough defined to carry this much weight is an open
question — three specific problems with it are set out in
[`tape_records.md` §10](tape_records.md#the-golden-tape-under-scrutiny). None of them is
fatal and none blocks the first playtest, but they bear on exactly this section, so read
them before leaning on the anchor.

### Further reading

- [*The Art of Game Design: A Book of Lenses*](https://schellgames.com/art-of-game-design),
  Jesse Schell — this project's reference for game design decisions generally. The balance
  chapter sets out twelve kinds of game balance, of which "fairness between strategies" is
  only one; worth knowing before assuming ours is the only sense meant.
- [Game Balance Concepts](https://gamebalanceconcepts.wordpress.com/2010/07/07/level-1-intro-to-game-balance/),
  Ian Schreiber — a free ten-week course, online in full, on balancing as a practical craft.
  Schreiber and Brenda Romero later wrote [*Game Balance*](https://www.routledge.com/Game-Balance/Schreiber-Romero/p/book/9781498799577)
  as the book-length version.

How this lands per tape — which ceilings were derived and which were adjusted — is in
[`tape_records.md`](tape_records.md).

---

## Known limitations

Every model has boundaries. Here are the main things this engine deliberately does not
(yet) capture, most of them inherited from the demand-driven MRIO method itself:

- Constant trade shares: production stays where it is today, so a large regional shift
  does not move supply chains between regions.
- No price channel: any price response (for instance a vendor raising prices when volumes
  fall) is an exogenous input, never derived.
- Physical energy constraints: capacity factors, grid balancing, curtailment. EXIOBASE has
  transmission and distribution sectors whose coefficients can carry losses, but not
  curtailment.
- Technology learning curves and cost reductions over time, beyond what the baseline
  walk bakes in.
- Political feasibility of player choices — this is the game's job.

These are not failures of the current model; they are the next layer of depth. The engine
is designed to be extended, and the assumptions above are the natural starting points for
future contributors to challenge.
