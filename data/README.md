# Data Guide

This directory contains two types of data with very different rules about what
gets committed to the repo.

---

## What IS committed (small reference data)

These files are version-controlled and live in this repo:

| Directory | Contents |
|-----------|---------|
| `concordances/` | Mapping files: EXIOBASE sectors → game scenario categories, EXIOBASE regions → game regions |
| `tech_choices/` | Reference data for BUILD/SWAP/REDUCE technology options and their scenario compatibility |

These files define the game's data contracts. If you want to propose a new technology
option or adjust a sector mapping, edit these files and raise a pull request.

`concordances/exiobase_to_scenario.csv` carries an optional `mean_life_years` column. It is
populated only for the product-lifetime basket and is the input to
`extra_years / (mean_life_years + extra_years)`; the `weight` column remains the derived
share at that tape's four-year ceiling.

---

## What is NOT committed (large or licensed data)

**Short of disk space?** The raw downloads can live on another drive. Move a folder there and leave a link of the
same name in `data/`. The jobs that rebuild tables need the drive; the tests and the walk do not. Two things are
best left on the machine: `worlds/`, which every run reads and writes, and `oecd/economy_gdp.csv`,
because the walk falls back to another GDP path when that file is missing.

| Directory | Why gitignored |
|-----------|---------------|
| `exiobase/` | EXIOBASE files are large (hundreds of MB) and licensed separately. Download — see below. |
| `ember/` | The raw Ember electricity download (16 MB). Small derived tables are committed in `baseline/`. |
| `worldbank/` | Raw World Bank GDP and population downloads. A small derived table is committed in `baseline/`. |
| `kc/` | KC's SSP2 population file (130 MB, CC BY 4.0). Too large for git; a small derived table is committed in `baseline/`. |
| `oecd/` | The OECD's long-term scenarios, and `economy_gdp.csv` built from them. Not redistributed: nothing derived from the OECD file is committed. |
| `ember_atlas/` | Ember's Wind + Solar + Battery Atlas (25 MB), and `usable_solar_wind.csv` and `plant_worth.csv` built from it. The site states CC BY 4.0 and the code repository no licence, so none is committed; rounded world figures stand in. |
| `bjelle2021/` | Two workbooks from the supplement to Bjelle et al. 2021. Small derived tables are committed in `baseline/` and `concordances/`. |
| `owid/` | Observed CO₂ by country (Our World in Data's distribution of the Global Carbon Budget). Read as a check only; nothing derived from it is committed. |
| `ceds/` | CEDS's CO₂ by country and sector (14.5 MB, CC BY 4.0). A small derived table is committed in `baseline/`. |
| `edgar/` | EDGAR's emissions by sector and country. No longer read by any job: the sector check moved to CEDS in November 2026. Its CO₂ series is CC BY-NC-ND 4.0, and nothing derived from it was ever committed. A copy left here does no harm. |
| `worlds/` | The cached 2050 baseline and (phase 2) per-player IO tables. Generated from EXIOBASE. |

---

## How to get EXIOBASE

Red Worlds uses **EXIOBASE 3.8.2**, a global multi-regional input-output (MRIO) database.

### Which file to download

Download `IOT_2011_pxp.zip` from Zenodo:

> **https://zenodo.org/records/5589597**

This is the 2011 product-by-product (pxp) table. We use 2011 because it is the latest
year in 3.8.2 with complete, non-extrapolated supply-use data. Red Worlds extrapolates it
under the CMIP7 *Medium* scenario to the in-game year of **2050** and on to 2100.

### Capital use matrices

Red Worlds endogenises capital in the baseline (see `docs/design/assumptions.md`). Download
the 2011 product-by-product capital use matrix from Zenodo:

> **https://zenodo.org/records/7073276** — file `Kbar_exio_v3_8_2_2011_cfc_pxp.mat`

Wood, R. & Södersten, C.-J. (2021). Capital use matrices for EXIOBASE v3.8.2 [Data set].
Zenodo. Licence CC-BY-4.0. Put it in `data/exiobase/capital/` (gitignored) and set
`capital_use_path` in `config/config.toml`.

### Licence

EXIOBASE 3.8.2 is released under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
— free to use with attribution and share-alike. Version 3.8.2 is what Red Worlds targets.
EXIOBASE 3.9 and later are released under a different, non-commercial licence (stated on
their Zenodo records, checked 2026-11-11) and are not used here.

---

## Baseline walk data (`baseline/`, committed)

Small tables the baseline walk reads, each derived from an open source by a job in
`src/redworlds/jobs/` and committed with attribution. See
`docs/design/baseline_walk.md` § Sources for the licence test a source has to pass before
its data may be committed here.

| File | What it holds | Derived from | Job |
|---|---|---|---|
| `electricity_generation.csv` | Observed TWh by game region, year and EXIOBASE electricity product, 2011–2025 | Ember yearly electricity data, CC BY 4.0 | `just prepare-electricity` |
| `electricity_observed.csv` | Observed generation, power emissions and emissions intensity by game region and year | same | same |
| `economy.csv` | Real GDP and population by country and year: yearly 2011–2025, five-yearly 2030–2100. Summed to game regions when the walk loads it | World Bank World Development Indicators to 2025; KC 2026 SSP2 population after; GDP after 2025 from `gdp_growth_outlook.csv`, then a stated rate. All CC BY 4.0 | `just prepare-economy` |
| `comparison.csv` | Published headline figures the walk is shown beside: CMIP7 Medium (world; harmonised or native), the IEA's Current Policies Scenario (WEO 2026), the band for CO2 per unit of GDP after 2050. Hand-entered; a comparison, never an input | Van Vuuren et al. 2026 (IIASA licence: parts quoted, cited); IEA, *World Energy Outlook 2026*, CC BY 4.0; the band is this project's reading of cited pathways | by hand |
| `gdp_growth_outlook.csv` | Real GDP growth by region, 2025–2035 and 2035–2050: the committed GDP path when the OECD file has not been fetched | IEA, *World Energy Outlook 2026*, Table 2.1, CC BY 4.0 | by hand |
| `electricity_forward.csv` | Electricity supply after 2025, and data centres: solar and wind's S-curve (rate, the most that is built, and hours of battery by year), fusion and data centres in three cases, nuclear's multipliers, how long fossil plants last. Forward generation is made from these, `electricity_demand.csv`, `fossil_capacity.csv` and the 2025 record when the walk loads; it is not stored | This project's own rows, CC BY-SA 4.0, resting on Ember (CC BY 4.0), Way et al. 2022 (CC BY 4.0) and the report bodies of the IEA's *World Energy Outlook 2026* and *Energy Technology Perspectives 2026* (CC BY 4.0) | by hand |
| `usable_solar_wind_world.csv` | How much of a steady need solar and wind can meet, by hours of battery: the world's average, six figures. The stand-in the walk reads when the table by region has not been built | Our own averages of Ember's Wind + Solar + Battery Atlas, rounded and hand-entered | by hand |
| `plant_worth_world.csv` | TWh of fossil power that a TWh from a plant running all year replaces, by hours of battery and share of solar and wind: the world's average. The stand-in for a table by region (`just prepare-plant-worth`). Read by `just plant-worth` | Our own arithmetic on Ember's atlas, rounded | `just prepare-plant-worth`, then rounded |
| `electricity_demand.csv` | Electricity needed per person against income: the curve's ceiling, half way income and steepness, and how fast a region's own distance from it fades | Fitted on country histories: Ember, World Bank and Maddison Project Database 2023, all CC BY 4.0 | `just fit-electricity-demand` |
| `road_need.csv` | Road fuel needed per person against income: the curve's ceiling, half way income and steepness, how fast a region's own distance from it fades, and the yearly fall in fuel for the same driving | Fitted on country histories: CEDS v_2025_03_18 and Maddison Project Database 2023, CC BY 4.0; UN population, CC BY 3.0 IGO | `just fit-road-transport` |
| `road_transport.csv` | Road transport after 2023: electric shares of sales by region in 2025, the S-curve they climb in three cases, how long vehicles last, what electricity replaces a kilogram of fuel CO₂ | This project's own rows, CC BY-SA 4.0, resting on the report text of the IEA's *Global EV Outlook 2024*, *2025* and *2026* (CC BY 4.0) and Our World in Data (CC BY 4.0) | by hand |
| `buildings_need.csv` | How fuel burnt in homes and services moves with income: the half way income and steepness, and the yearly fall in fuel for the same comfort | Fitted on country histories: CEDS v_2025_03_18 and Maddison Project Database 2023, CC BY 4.0; UN population, CC BY 3.0 IGO | `just fit-buildings` |
| `buildings.csv` | Buildings after 2050: heating that moves off fuel in three cases, and the electricity it draws in place of a kilogram of fuel CO₂ | This project's own rows, CC BY-SA 4.0 | by hand |
| `aviation_shipping_need.csv` | How flying moves with income and freight with world GDP, and each region's share of the world's international flights and shipping | Fitted on CEDS v_2025_03_18 and Maddison Project Database 2023, CC BY 4.0; UN population, CC BY 3.0 IGO; shares derived from EXIOBASE 3.8.2, CC BY-SA 4.0 | `just fit-aviation-shipping` |
| `aviation_shipping.csv` | The yearly fall in fuel for the same flying and freight, to 2050 and after | This project's own rows, CC BY-SA 4.0; one from the IEA, CC BY 4.0 | by hand |
| `other_fuel_need.csv` | How the CO₂ of industry other than steel and cement moves with income, and the yearly fall in fuel for the same goods, to 2050 and after | Fitted on CEDS v_2025_03_18 and Maddison Project Database 2023, CC BY 4.0; UN population, CC BY 3.0 IGO | `just fit-other-fuel` |
| `fossil_capacity.csv` | Installed coal, gas and oil power plant by game region, 2000–2025, GW: how old the fleet is | Ember yearly electricity data, CC BY 4.0 | `just prepare-electricity` |
| `power_pathways.csv` | Five named pathways for electricity supply, each one setting of the dials in `electricity_forward.csv`, with the published path it sits beside. The first is the walk's | Our own settings, CC BY-SA 4.0; a few published figures cited for comparison | By hand; compared by `just power-pathways` |
| `clean_firm_capacity.csv` | Installed hydro, nuclear, bioenergy and geothermal plant by game region, 2000–2025, GW. Read by the report on plants kept, not by the walk | Ember yearly electricity data, CC BY 4.0 | `just prepare-electricity` |
| `held_steps.csv` | Steps of the walk held at a past year's value; a held row wins over a step's forward rule. No step is held at present: the file keeps its header and comments for the mechanism | This project's own rows, CC BY-SA 4.0 | by hand |
| `income_elasticities.csv` | Income elasticity of household spending, and 2011 budget share, by game region and consumption category | Bjelle et al. 2021 supplement, CC BY 4.0; budget shares from EXIOBASE 3.8.2, CC BY-SA 4.0 | `just prepare-spending` |
| `intensity_outliers.csv` | Region-product cells whose emission intensity is far from the world's: a diagnostic, not an input | EXIOBASE 3.8.2 (the cached baseline), CC BY-SA 4.0 | `just diagnose-intensities` |
| `intensity_rates.csv` | The crude intensity step: annual rate of change in CO₂ per unit of output by game region, for fuel supply (fitted on 2011–2019, zero after 2025) and per tonne of steel and of cement's fuel (measured to 2025, then to 2050 and after). Placeholder | Fitted on `sector_co2.csv` with the walk (EXIOBASE, World Bank, Ember, all open); IEA, *World Energy Outlook 2026*, chapter 3, CC BY 4.0 | `just fit-intensity` |
| `material_history.csv` | Steel and cement made by game region and year from 1900, CO₂ from cement's chemistry, from steelmaking and from the fuel of cement, glass, brick and lime, with population and income per head. Steel before 2011 is an estimate | Andrew, GCP-CEM, CC BY 4.0; USGS Minerals Yearbook and Data Series 140, public domain; CEDS v_2025_03_18, CC BY 4.0; Maddison Project Database 2023, CC BY 4.0; Gapminder and UN population, CC BY | `just prepare-materials` |
| `steel_2011.csv` | Crude steel by country in 2011, the one year of the USGS record with no workbook | USGS Minerals Yearbook 2015, Table 10 (a PDF), public domain | by hand |
| `materials.csv` | The materials step's rule: the stock each region wants against income, how fast each builds, the two patterns at the ends of that dial | Fitted on `material_history.csv` and the same sources by country | `just fit-materials` |
| `sector_co2.csv` | Fossil and industrial CO₂ by game region, sector group and year, 2011–2023, Mt; international aviation and shipping as world-only rows. The record the sector check and the crude intensity step use | CEDS v_2025_03_18 (Hoesly, Smith et al. 2025), CC BY 4.0 | `just prepare-sector-co2` |

The same job writes `concordances/exiobase_to_consumption_category.csv`, which assigns each
EXIOBASE product to one of the paper's fifteen consumption categories.

All of these files are comma-separated with the column header on the first line and `#` comment
lines after it; read them with `pandas.read_csv(path, comment="#")`.

### How to get the household energy data

What homes use energy for, by fuel: Eurostat table `nrg_d_hhq`, one file a year into `data/eurostat/` (gitignored). Then run
`just prepare-home-energy`, which writes `concordances/home_energy_by_use.csv`.

```sh
for year in 2017 2018 2019; do
  curl -o data/eurostat/nrg_d_hhq_$year.json \
    "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/nrg_d_hhq?format=JSON&lang=EN&unit=TJ&time=$year"
done
```

Fetched 2026-12-23. Eurostat's copyright notice (read the same day) authorises reuse of its statistics for any purpose with the
source acknowledged and changes stated, except data for countries outside the EU, EFTA and the candidates; Kosovo is left out for that reason.

> Eurostat. *Disaggregated final energy consumption in households - quantities* (nrg_d_hhq). © European Union.
> https://ec.europa.eu/eurostat/databrowser/view/nrg_d_hhq

### How to get the Ember data

Download `release_generation_yearly_global.csv` (about 16 MB) from Ember's yearly
electricity data page, https://ember-energy.org/data/yearly-electricity-data/ , into
`data/ember/` (gitignored). Then run `just prepare-electricity`.

> Ember. *Yearly electricity data.* https://ember-energy.org — licensed CC BY 4.0.

### How to get the World Bank data

Two indicators from the World Bank's open API, saved into `data/worldbank/` (gitignored)
under the indicator's code:

```sh
cd data/worldbank
for code in NY.GDP.MKTP.KD SP.POP.TOTL; do
  curl -L -o "$code.json" \
    "https://api.worldbank.org/v2/country/all/indicator/$code?format=json&date=2011:2025&per_page=20000"
done
```

Then run `just prepare-economy`.

> World Bank. *World Development Indicators*: GDP (constant 2015 US$), NY.GDP.MKTP.KD, and
> Population, total, SP.POP.TOTL. https://data.worldbank.org — licensed CC BY 4.0.

### How to get the population projections

`just prepare-economy` also needs KC's SSP2 file, `PROJresult_AGE_SSP2y2025_V01.csv`
(130 MB), from Zenodo record 21738149, https://doi.org/10.5281/zenodo.21738149 . Save it
into `data/kc/` (gitignored) under that name. Fetched 2026-11-14.

> KC, S. (2026). *SSP Population and Human-Capital Projections, 2025-Rebased, 2025-2100
> (zen2025V01)* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.21738149 — licensed
> CC BY 4.0.

### How to get the OECD long-term scenarios (optional)

The walk runs without this file: GDP after 2025 then follows the committed fallback
(`baseline/gdp_growth_outlook.csv`). With it, `just prepare-economy` writes
`data/oecd/economy_gdp.csv` (gitignored), and the walk reads GDP after 2025 from there.
One request to the OECD's data service returns the three measures used (31 MB):

```sh
curl -L -o data/oecd/ltb.csv \
  "https://sdmx.oecd.org/public/rest/data/OECD.ECO.MAD,DSD_EO_LTB@DF_EO_LTB,1.0/.GDPVTRD+GDPVD+POP..?format=csvfilewithlabels&startPeriod=2020"
```

Fetched 2026-11-14. The OECD's terms and conditions (read 2026-11-14) allow its data to be
downloaded, adapted and shared for any purpose with credit to the OECD. That is permission
in substance and not one of the licences this repository commits data under, so the file
and anything built from it stay out of the repository.

> OECD (2025). *OECD global long-run economic scenarios: 2025 update.* OECD Economic Policy
> Papers, No. 36. OECD Publishing, Paris. https://doi.org/10.1787/00353678-en . Data:
> Economic Outlook 117 long-term scenarios, dataflow `OECD.ECO.MAD,DSD_EO_LTB@DF_EO_LTB`.

### How to get Ember's Wind + Solar + Battery Atlas (optional)

The walk runs without it: every region then uses the world's average (`baseline/usable_solar_wind_world.csv`). With it, each region
has its own figures, a few points apart. Put these files from the atlas's `deployment/` data into `data/ember_atlas/` (gitignored) and
run `just prepare-usable-solar-wind`, which writes `usable_solar_wind.csv` beside them:

- `summary_w0.parquet` to `summary_w6.parquet`
- `voronoi_electricity_demand.csv` and `voronoi_overlapping_countries.csv`

The code and data are at https://github.com/ember-labs-org/WindSolarBatteryAtlas_Labs, fetched 2026-12-23. The atlas's
site states that its content is CC BY 4.0; the repository states no licence (read 2026-12-23), so it is treated as not open.

> Walter, D., Butler-Sloss, S., Issac, A., & Bond, K. (2026). *Harnessing the winds.* Ember. — report CC BY 4.0. Atlas:
> https://ember-labs.org/experiments/wind-solar-battery-atlas

### How to get the income elasticities

The supplementary data to Bjelle et al. 2021 is one zip file, linked from the article page
under *Appendix A. Supplementary data* (https://doi.org/10.1016/j.eneco.2021.105114; the
article and its supplement are open access under CC BY 4.0). Unzip it and put two of its
workbooks into `data/bjelle2021/` (gitignored):

- `SI_regression_data.xlsx` — sheet `eps_income` holds the income elasticities
- `SI_concordances.xlsx` — sheet `Products` maps EXIOBASE products to categories

Then run `just prepare-spending`. It also reads `Y.txt` from the EXIOBASE download, to weight
countries into game regions by what their households spend.

> Bjelle, E. L., Wiebe, K. S., Többen, J., Tisserant, A., Ivanova, D., Vita, G., & Wood, R.
> (2021). Future changes in consumption: The income effect on greenhouse gas emissions.
> *Energy Economics*, 95, 105114. https://doi.org/10.1016/j.eneco.2021.105114 — CC BY 4.0.

### How to get the observed CO₂ series

`just hindcast-walk` compares the walk with observed emissions. Download
`owid-co2-data.csv` from https://github.com/owid/co2-data into `data/owid/` (gitignored).
Our World in Data publishes its own work under CC BY 4.0; the fossil CO₂ figures in this
file come from the Global Carbon Budget, whose own terms have not been checked here, so the
file is read locally and nothing derived from it is committed.

### How to get the observed CO₂ by sector

`just hindcast-sectors` and `just fit-intensity` read the committed `baseline/sector_co2.csv`
and need no download. To rebuild it, download `CEDS_v_2025_03_18_aggregate.zip` from Zenodo
record 15059443 (https://doi.org/10.5281/zenodo.15059443), take
`CO2_CEDS_estimates_by_country_sector_v_2025_03_18.csv` out of it into `data/ceds/`
(gitignored), and run `just prepare-sector-co2`. Fetched 2026-11-14. The CEDS sectors are
summed into the walk's sector groups by `concordances/ceds_to_emission_sector.csv`.

> Hoesly, R., Smith, S. J., Ahsan, H., Prime, N., O'Rourke, P., Crippa, M., Klimont, Z.,
> Guizzardi, D., Feng, L., Harkins, C., McDonald, B., & Wang, S. (2025). *CEDS v_2025_03_18
> Aggregate Data* [Data set]. Community Emissions Data System. Zenodo.
> https://doi.org/10.5281/zenodo.15059443 — licensed CC BY 4.0.

Until November 2026 the sector check read EDGAR's 2025 booklet
(`EDGAR_2025_GHG_booklet_2025.xlsx`, https://edgar.jrc.ec.europa.eu/report_2025). Its CO₂
series is built on International Energy Agency data and licensed CC BY-NC-ND 4.0, so it was
read locally and nothing derived from it was committed. No job reads it now.

### How to get the steel and cement data

`just prepare-materials` and `just fit-materials` read these, all gitignored. The walk itself
reads only the committed tables.

| File | Folder | From |
|---|---|---|
| `0. GCP-CEM.csv`, `1. annual_cement_production.csv` | `data/gcp_cement/` | Zenodo record 20397304 (https://doi.org/10.5281/zenodo.20397304), version 260526 |
| `myb1-2016-iron-steel.xlsx`, `myb1-2019-iron-steel.xlsx`, `myb1-2023-feste-ert.xlsx` | `data/usgs/` | USGS National Minerals Information Center, Iron and Steel Statistics, *Minerals Yearbook* editions 2016, 2019 and 2023 |
| `ds140-iron-steel-2021.xlsx` | `data/usgs/` | USGS Data Series 140, Historical Statistics, iron and steel |
| `owid-co2-data.csv` | `data/owid/` | As above. Only its `population` and `gdp` columns are used here |
| The CEDS file | `data/ceds/` | As above |

Licences, read at the source: Andrew's dataset is CC BY 4.0 (Zenodo record, 2026-11-14); USGS
publications are public domain; the Maddison Project Database 2023, behind the `gdp` column, is
CC BY 4.0 (its release page, 2026-12-23); population is Gapminder's (CC BY 4.0) before 1950 and
the UN's *World Population Prospects 2024* (CC BY 3.0 IGO) after.

### The technology tables

Three hand-entered or derived tables in `baseline/` describe technologies:

- `technology_cards.csv` — market status and deployment by scenario, from the IEA's
  *Energy Technology Perspectives 2026* (CC BY 4.0). Entered by hand; each row names its page.
- `technology_costs.csv` — cost, lifetime and spending split for wind and solar, and the
  learning rate after 2024 (Way et al. 2022, CC BY 4.0). A few cited figures from IRENA,
  Wiebe et al. 2018 and Way et al. 2022, entered by hand.
- `electricity_capacity.csv` — installed wind and solar capacity from 2000, rebuilt by
  `just prepare-electricity` from the same Ember download as the generation tables.

### Citation

> Stadler, K., Wood, R., Bulavskaya, T., Södersten, C.-J., Simas, M., Schmidt, S.,
> Usubiaga, A., Acosta-Fernández, J., Kuenen, J., Bruckner, M., Giljum, S., Lutter, S.,
> Merciai, S., Schmidt, J. H., Theurl, M. C., Plutzar, C., Kastner, T., Eisenmenger, N.,
> Erb, K.-H., … Tukker, A. (2021). EXIOBASE 3 (3.8.2) [Data set]. Zenodo.
> https://doi.org/10.5281/zenodo.5589597

### Installation

1. Download `IOT_2011_pxp.zip` from the Zenodo link above.
2. Create the directory `data/exiobase/` (it is gitignored — git will never see its contents).
3. Extract the zip into `data/exiobase/`.
4. Copy `config/config.example.toml` to `config/config.toml` and set your paths:

```toml
[data]
exiobase_path = "/path/to/redworlds/data/exiobase"
capital_use_path = "/path/to/redworlds/data/exiobase/capital/Kbar_exio_v3_8_2_2011_cfc_pxp.mat"
worlds_path = "/path/to/redworlds/data/worlds"
```

### Monetary units

EXIOBASE values are in **2011 million EUR at basic prices**. Basic prices are producer
prices — what the seller receives — excluding taxes on products and trade/transport
margins. Red Worlds converts these to **2026 constant million USD** for all player-facing
figures (see `src/redworlds/engine/currency.py`).

### Regions

EXIOBASE 3.8.2 covers ~49 countries and regions. Red Worlds aggregates these into **7
game regions**. Our calculations are therefore slightly less granular than results you
would get running EXIOBASE at full country resolution. The region mapping is in
`data/concordances/region_mapping.csv`.

---

## Running without EXIOBASE (for developers and contributors)

You do not need EXIOBASE to run the unit tests. All default tests use
`pymrio.load_test()` — a small built-in IO world included with pymrio.

```bash
just test          # runs fine with no data files
```

Integration tests against real EXIOBASE data are marked and skipped by default:

```bash
just test -m integration   # requires config/config.toml + EXIOBASE files
```

---

## Concordance files

### `concordances/exiobase_to_scenario.csv`

Maps game scenario categories (e.g. `residential_heating`) to the EXIOBASE sectors
that represent that activity. One scenario category can span multiple EXIOBASE sectors.

Schema:

| Column | Description |
|--------|-------------|
| `scenario_category` | Game scenario key (e.g. `residential_heating`) |
| `exiobase_sector` | Exact EXIOBASE sector label |
| `weight` | Relative weight of this sector within the scenario (default: 1.0) |
| `notes` | Optional human-readable note or data source reference |

### `concordances/ceds_to_emission_sector.csv`

Maps each of the 62 working sectors of CEDS to a sector group of the walk's sector check, so
that `just prepare-sector-co2` can sum CEDS's CO₂ into `baseline/sector_co2.csv`. Written
here, CC BY-SA 4.0; the file's header gives the rules.

| Column | Description |
|--------|-------------|
| `ceds_sector` | CEDS sector code and name, as in the CEDS file |
| `sector_group` | The group: power and heat (power plants), heat plants, industry (fuel use or processes), fuel supply, road, aviation, shipping, transport (rail, pipelines and off-road), buildings, agriculture, waste, or international aviation or shipping |
| `basis` | Why it sits there: its IPCC category, placed where EXIOBASE puts the matching product, zero in this release, or not counted (with the reason) |

### `concordances/country_to_outlook_region.csv`

Maps each country to the regions of the two published GDP outlooks the economy step reads
after 2025. Written here, from stated rules; the file's header gives them.

| Column | Description |
|--------|-------------|
| `iso3` | ISO 3166-1 alpha-3 code, the same list as `country_to_exiobase.csv` |
| `country` | Name |
| `iea_region` | Region row of IEA WEO 2025 Table 2.2 |
| `iea_named_row` | The country or group row shown inside that region (empty where none) |
| `oecd_region` | One of the seven World Bank-style regions of the OECD's long-term scenarios |
| `basis` | How each assignment was made: a named list, the continent, the UN subregion, or a territory placed by geography |

### `concordances/region_mapping.csv`

Maps EXIOBASE country/region codes to the 7 amalgamated game regions.

Schema:

| Column | Description |
|--------|-------------|
| `exiobase_region` | EXIOBASE region code (ISO-2 for countries, e.g. `DE`, `CN`; special codes for rest-of-world blocks, e.g. `WA`, `WF`) |
| `game_region_id` | Numeric game region ID (1–7) |
| `game_region_name` | Amalgamated game region label |

The 7 game regions are:

| ID | Name |
|----|------|
| 1 | USA and Canada |
| 2 | Latin America and the Caribbean |
| 3 | Europe and Central Asia |
| 4 | Africa and Middle East |
| 5 | South Asia |
| 6 | Mainland East Asia |
| 7 | South East Asia and Pacific Ocean |

`WA`, the rest of Asia and the Pacific, holds countries of four game regions. Its members'
regions are the `game_region_id` column of `concordances/country_to_exiobase.csv`, and the
block is split between them by 2011 GDP when the baseline is built.

---

## Tech choices file

### `tech_choices/options.toml`

Defines the technologies and eco-choices available to players for each action type,
with compatible scenario tags and key parameters. See
`docs/design/game_mechanics.md` for the full schema description.
