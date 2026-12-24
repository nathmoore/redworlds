# How it all fits together

*Updated 2026-12-24.* One page for the whole engine: what each part does, what feeds it, how deep it goes and what comes next. The detail is in
[How we predict the future](design/how_we_predict_the_future.md) and [Assumptions](design/assumptions.md).

Red Worlds takes the real economy of 2011 and walks it forward, one named change at a time, to the world a game is played in. Then it plays one change
on that world, a *tape*, and says how much CO₂ it saves by 2100. Nothing is tuned to the published paths it is set beside.

**This page is the source of the picture.** `just walkthrough` turns it into a web page, with the parts as a map you can tap. The builder reads the headings and the bold labels
below, so keep their form. When a part changes, change its lines and the [progress](#progress) table in the same commit.

## The parts

**Level** says how much of a real mechanism is behind a part: 0 is held at 2011, 1 is one yearly rate, 2 is a rule with a driver, 3 is a real mechanism. A part that is a
record or a result has none.

### Where it starts

#### The 2011 table

- **What it does:** A record of who bought what from whom, everywhere, in 2011: 200 products and seven regions, with the emissions of making each one.
- **Rests on:** EXIOBASE 3.8.2, the last year in it built from full data. Machines and buildings are counted as part of what each product needs.
- **Leans:** It is wrong where 2011's record was: shipping starts 27% low, and Europe's power plants 20% low.
- **Next:** The same walk with 49 countries and regions in place of seven.

#### People and income

- **Level:** 2
- **What it does:** Every region's economy and population each year. Everything people need is read from these two.
- **Rests on:** World Bank to 2025. After that, the population path of the published middle-of-the-road scenario (SSP2) and the OECD's long-term growth path.
- **Leans:** The world grows a little slower than in published scenarios, because the table adds up countries at market exchange rates.
- **Next:** Growth that differs between households, government and investment. Worth about 0.15 Gt so far.

### What people need

#### What people buy

- **Level:** 2
- **Fed by:** People and income; The 2011 table
- **What it does:** As people get richer they spend less of their money on food and more on travel and eating out.
- **Rests on:** Measured spending habits for 49 regions (Bjelle and others, 2021).
- **Leans:** Almost nothing on the world total: about 0.1 Gt.
- **Next:** Poorer regions' budgets coming to look like rich ones. Diet as a step of its own: about 0.3 Gt either way in 2050.

#### Everyday electricity

- **Level:** 2
- **Fed by:** People and income
- **What it does:** Electricity per person against income, on one curve for the world that levels off at 8,000 kWh a year. Cooling is inside it.
- **Rests on:** Country histories from Ember and the World Bank.
- **Leans:** A little low for a rich world: ceilings up to 12,000 kWh fit the past about as well.
- **Next:** Climate, prices and cooling as a part of its own, by region.

#### Data centres

- **Level:** 2
- **Fed by:** People and income
- **What it does:** A named guess: the IEA's path to 2030, then a share of the world's electricity that levels off at 7%.
- **Rests on:** The IEA's figures to 2035. The ceiling is ours, and no source sets it.
- **Leans:** Unknown. The ceiling matters far more than the next ten years do.
- **Next:** Where they get built. Today each region's share never changes.

#### Cars and trucks

- **Level:** 3
- **Fed by:** People and income
- **What it does:** How much people drive, fuel used per kilometre, and electric vehicles replacing old ones as they wear out.
- **Rests on:** Fuel records to 2023, then income. Electric sales follow the IEA's 2026 outlook in three regions.
- **Leans:** Low cases are not low before 2080: a quick start that stalls beats a slow climb until then.
- **Next:** A ceiling on driving in dense cities, and cars per person.
- **Step:** `road_transport`

#### Heating buildings

- **Level:** 2
- **Fed by:** People and income
- **What it does:** Fuel burnt in homes and services. It follows income, and heating starts to move to electricity after 2050.
- **Rests on:** The emissions record by country to 2023.
- **Leans:** High if heat pumps spread sooner than current policy suggests.
- **Next:** Floor area, insulation and the age of boilers. Income alone explains heating poorly.
- **Step:** `buildings`

#### Flying and shipping

- **Level:** 2
- **Fed by:** People and income; What people buy
- **What it does:** Flying follows income. Freight follows the size of the world economy.
- **Rests on:** The record to 2023, with international trips counted on both sides.
- **Leans:** Low. Aircraft rise 26% to 2050 where the IEA has 53%. Shipping starts 27% under the record.
- **Next:** Routes, and fuels other than kerosene and fuel oil.
- **Step:** `aviation_shipping`

#### Other industry and farms

- **Level:** 2
- **Fed by:** People and income; What people buy
- **What it does:** Chemicals, food, paper and the rest against income. Heat plants, farms and railways follow the number of people.
- **Rests on:** The emissions record by sector to 2023.
- **Leans:** Low beside the IEA, by about 1.7 Gt in 2050.
- **Next:** Plastics, chemicals and machinery counted in tonnes, the way steel and cement are.
- **Step:** `other_fuel`

#### Steel and cement

- **Level:** 3
- **Fed by:** People and income
- **What it does:** Income sets how much a region wants to have built. A build-speed dial sets how fast it gets there. Old stock is replaced.
- **Rests on:** A century of tonnes made, by country.
- **Leans:** Low after 2050 for regions that import their steel.
- **Next:** Steel counted where it is used and not where it is made. What cars, wind farms and homes are built of.
- **Step:** `materials`

### What supplies it

#### Power plants

- **Level:** 3
- **Fed by:** Everyday electricity; Data centres; Cars and trucks; Heating buildings
- **What it does:** Clean supply is set first. Hydro, bioenergy and geothermal keep their region's own pace and slow down. New nuclear goes half where plants already are and half where the need grows. Solar and wind then climb toward what the year's batteries let them supply, at a pace halfway between the region's own and one shared by all. Fossil plants fill the gap until they are old, then new ones are built.
- **Rests on:** Hours of battery (0.3 now, 1.8 in 2050, 4 in 2100) and an hourly model of what each hour allows, by region. The age of today's fossil plants, and nuclear growth from the IEA (International Energy Agency).
- **Leans:** Low for fossil power: 24% in 2050, beside the IEA's 31% and Medium's 30% if policy stays as it is, and the IEA's 23% if announced plans happen. Africa and the Middle East, South East Asia and North America burn 15 to 27 points less than the IEA expects.
- **Next:** Nathan chooses which pace is the baseline (plan 04). Backup plants are counted in a report and not yet built in the walk: 1,600 to 4,400 GW in 2050.
- **Step:** `electricity_mix`

#### Mines, wells and refineries

- **Level:** 1
- **Fed by:** Cars and trucks; Heating buildings; Flying and shipping; Other industry and farms; Steel and cement
- **What it does:** They emit only for the fuel still being burnt. What is left is one crude yearly rate, which also covers cleaner steel and cement plants.
- **Rests on:** Fitted on 2011 to 2019 and tested on 2023.
- **Leans:** Low, by about 0.9 Gt in 2050. This is the only placeholder left, and carries 8% of the fall.
- **Next:** A rate with a reason: methane leaks, refinery efficiency, clean steel.
- **Step:** `crude_intensity`

#### Methane, trade and machinery

- **Level:** 0
- **Fed by:** The 2011 table
- **What it does:** Three things the walk leaves as they were: methane and nitrous oxide, who trades with whom, and what factories are built of.
- **Rests on:** The 2011 table.
- **Leans:** No effect on world CO₂ from the first, under 1% from trade. The gases matter for the temperature the game shows.
- **Next:** Methane first. It is needed for a full greenhouse gas figure and a full temperature.

### The world it makes

#### World CO₂

- **Fed by:** Power plants; Mines, wells and refineries; Methane, trade and machinery
- **What it does:** The sum of everything above, by region and by sector, every five years to 2100.
- **Rests on:** Checked against the record of 2023: the world, all four large regions and seven of ten sectors pass. Shipping, railways and waste miss, as they already do in the 2011 table.
- **Leans:** 4.6% under the record. The game can put that right with one factor at the end.
- **Next:** A better match by sector, one step at a time.

#### Capture and removal

- **Level:** 1
- **Fed by:** World CO₂
- **What it does:** Carbon caught at plants or pulled from the air. Nothing until 2050, then a slow rise to 0.9 Gt a year in 2100.
- **Rests on:** Two named guesses, kept outside the table and taken off afterwards.
- **Leans:** Above what Medium assumes, inside what other models do.
- **Next:** Which region does it, and what it costs.

#### The saved worlds

- **Fed by:** World CO₂; Capture and removal
- **What it does:** Copies of the walked table at chosen years from 2025 to 2100, kept on disk. Each carries a stamp of every number that built it, and worlds with different stamps cannot be mixed.
- **Rests on:** Every part above.
- **Leans:** As World CO₂ does.
- **Next:** Refresh after each change to the rules. A full run takes about five minutes.

### The tapes

#### Building things

- **Level:** 2
- **Fed by:** The saved worlds
- **What it does:** Nuclear, geothermal and fusion. Concrete and steel come first and emit. Then each TWh made replaces a TWh of fossil power.
- **Rests on:** Published costs of building, by material. One reactor is the unit every tape is sized to: 0.23 Gt from 2040 to 2100.
- **Leans:** High. An hourly model says a plant that runs all year replaces only about half a TWh for each TWh by 2050, and then a reactor is worth 0.10 Gt.
- **Next:** Nathan chooses whether the tapes count that (plan 04, task 14). Then power lines between places, which would sharpen it.

#### Swapping things

- **Level:** 2
- **Fed by:** The saved worlds
- **What it does:** Electric cars, homes off gas, and a smarter grid. The money stays in the household, and what is saved gets spent on something else.
- **Rests on:** How much energy the use takes, then a stated efficiency: a third as much electricity as petrol for a car.
- **Leans:** Electric cars lean high: households burn more petrol in the walk than their cars would.
- **Next:** Cars and trucks apart. Heat pump and thermostat tapes from the home-heating table.

#### Using less

- **Level:** 2
- **Fed by:** The saved worlds
- **What it does:** Buying less, keeping things longer, working from home. The spending leaves the model and the economy is that much smaller.
- **Rests on:** Weighted baskets of products, how long each lasts, and who can work from home.
- **Leans:** High for goods, because methane grows with the economy here and nothing makes it cleaner.
- **Next:** Better figures for how long things last, and how far people commute. Diet.

### The game

#### The tape table

- **Fed by:** Building things; Swapping things; Using less
- **What it does:** One file with everything the game needs: what each tape saves each year, how much of it equals one reactor, and how many fit in the region. The game opens in 2040; a table for 2050 is one command away.
- **Rests on:** Each tape solved in 2040, 2050, 2060 and 2100, with straight lines between.
- **Leans:** Nothing is adjusted to match the real world. The factor that would do it, 1.05, is in the file and applied to nothing.
- **Next:** More regions than Europe and Central Asia, and tapes that affect each other.

#### Red Carbon

- **Fed by:** The tape table
- **What it does:** Reads the table and scores a play. It is a separate, private project.
- **Rests on:** A test runs the game's own scoring on the table: totals agree on all nine tapes, for both openings.
- **Leans:** Its code still starts at 2050, so a 2040 tape's yearly line is drawn ten years late. Totals are right.
- **Next:** Reading the opening year from the table, then how each tape's effect changes over time.

## Progress

| State | What | Where |
|---|---|---|
| Done | The walk to 2100: every use of fuel has a rule with a driver, and 2023 lands 4.6% under the record | [Plan 03](plans/03-baseline-walk.md), closed 2026-12-23 |
| Done | Nine tapes solved on the walked worlds, sized to one reactor, for a game that opens in 2040 | [Tape records](design/tape_records.md) |
| Done | Storage sets how far solar and wind can go | [Plan 04](plans/04-power-pathways.md), task 1 |
| Done | Hydro, bioenergy, geothermal and nuclear grow by region | Plan 04, task 2 |
| Done | Each region builds solar and wind nearer its own pace | Plan 04, task 3 |
| Done | How many fossil plants are kept, and how much they run: a report | Plan 04, task 4 |
| Done | Five named power pathways side by side, each beside a published one | Plan 04, task 5 |
| Done | A new full run on the changed power rules, and the tapes solved again: 33.3 Gt in 2050, 29.3 in 2100 | Plan 04 |
| Done | What a TWh from a new plant really replaces: a report | Plan 04, task 14 |
| Now | Nathan picks the baseline pathway: keeps climbing (24% fossil in 2050) or frozen policy (32%) | Plan 04, checkpoint A |
| Next | Power lines between places, so the hourly model wastes less than it does alone | Plan 04, task 6 |
| Later | Methane and nitrous oxide after 2011, which every tape's score rests on | [Backlog](backlog.md) |
| Later | Cars and trucks apart; industry by what it makes; buildings by floor area and boiler age | Backlog |

## What is left out

| Left out | What it costs |
|---|---|
| Methane and nitrous oxide have no rule | Nothing on CO₂. Tapes that cut goods come out large, and a temperature cannot be stated in full |
| Diet | About 0.3 Gt either way in 2050 |
| Trade moving between regions | Under 1% of world CO₂ |
| Prices | Nobody buys more of a thing because it got cheaper |
| Hours and seasons | A TWh of midday solar counts the same as one of nuclear |
