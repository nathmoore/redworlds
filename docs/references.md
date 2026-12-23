# References

---

## EXIOBASE 3

**Primary dataset citation:**

> Stadler, K., Wood, R., Bulavskaya, T., Södersten, C.-J., Simas, M., Schmidt, S.,
> Usubiaga, A., Acosta-Fernández, J., Kuenen, J., Bruckner, M., Giljum, S., Lutter, S.,
> Merciai, S., Schmidt, J. H., Theurl, M. C., Plutzar, C., Kastner, T., Eisenmenger, N.,
> Erb, K.-H., … Tukker, A. (2021). EXIOBASE 3 (3.8.2) [Data set]. Zenodo.
> https://doi.org/10.5281/zenodo.5589597

Red Worlds uses version 3.8.2, the `IOT_2011_pxp.zip` file (2011 product-by-product
monetary table), licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

**Methodological paper:**

> Stadler, K., Wood, R., Bulavskaya, T., Södersten, C.-J., Simas, M., Schmidt, S., …
> Tukker, A. (2018). EXIOBASE 3: Developing a Time Series of Detailed Environmentally
> Extended Multi-Regional Input-Output Tables. *Journal of Industrial Ecology*, 22(3), 502–515.
> https://doi.org/10.1111/jiec.12715

**Capital use matrices (for capital endogenisation):**

> Wood, R., & Södersten, C.-J. (2021). Capital use matrices (Version 3.8.2) [Data set].
> Zenodo. https://doi.org/10.5281/zenodo.7073276

Red Worlds uses the 2011 product-by-product file, `Kbar_exio_v3_8_2_2011_cfc_pxp.mat`
(consumption of fixed capital, flow form, million EUR), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The method is Södersten, Wood &
Hertwich (2018), cited below.

---

## pymrio

> Stadler, K. (2021). pymrio — Multi Regional Input-Output Analysis in Python.
> *Journal of Open Source Software*, 6(59), 3028.
> https://doi.org/10.21105/joss.03028

---

## Structural decomposition / MRIO methodology

> Wood, R., Stadler, K., Bulavskaya, T., Lutter, S., Giljum, S., de Schrijver, A., …
> Tukker, A. (2015). Global Sustainability Accounting — Developing EXIOBASE for
> Multi-Regional Footprint Analysis. *Sustainability*, 7(1), 138–163.
> https://doi.org/10.3390/su7010138

---

## Game design

Red Carbon game design by Nathan Moore. The engine design draws on:

> Schell, J. (2008). *The Art of Game Design: A Book of Lenses*. Morgan Kaufmann.

---

## Scenario implementation in EE-MRIO (harvested from the Red Carbon literature review, 2026-09)

> Wiebe, K. S., Bjelle, E. L., Többen, J., & Wood, R. (2018). Implementing exogenous
> scenarios in a global MRIO model for the estimation of future environmental footprints.
> *Journal of Economic Structures*, 7, 20. https://doi.org/10.1186/s40008-018-0118-y
> Code and data: https://doi.org/10.5281/zenodo.1342557

> Cap, S., de Koning, A., Tukker, A., & Scherer, L. (2024). (In)Sufficiency of industrial
> decarbonization to reduce household carbon footprints to 1.5°C-compatible levels.
> *Sustainable Production and Consumption*, 45, 216–227.
> https://doi.org/10.1016/j.spc.2023.12.031

> Vita, G., Lundström, J. R., Hertwich, E. G., Quist, J., Ivanova, D., Stadler, K., &
> Wood, R. (2019). The environmental impact of green consumption and sufficiency
> lifestyles scenarios in Europe: Connecting local sustainability visions to global
> consequences. *Ecological Economics*, 164, 106322.
> https://doi.org/10.1016/j.ecolecon.2019.05.002

> Wood, R., Moran, D., Stadler, K., Ivanova, D., Steen-Olsen, K., Tisserant, A., &
> Hertwich, E. G. (2018). Prioritizing consumption-based carbon policy based on the
> evaluation of mitigation potential using input-output methods. *Journal of Industrial
> Ecology*, 22(3), 540–552. https://doi.org/10.1111/jiec.12702

> Bjelle, E. L., Wiebe, K. S., Többen, J., Tisserant, A., Ivanova, D., Vita, G., &
> Wood, R. (2021). Future changes in consumption: The income effect on greenhouse gas
> emissions. *Energy Economics*, 95, 105114. https://doi.org/10.1016/j.eneco.2021.105114

> Södersten, C.-J., Wood, R., & Hertwich, E. G. (2018). Endogenizing capital in MRIO
> models: The implications for consumption-based accounting. *Environmental Science &
> Technology*, 52(22), 13250–13259. https://doi.org/10.1021/acs.est.8b02791

> Simas, M., Wood, R., & Hertwich, E. (2015). Labor embodied in trade: The role of labor
> and energy productivity and implications for greenhouse gas emissions. *Journal of
> Industrial Ecology*, 19(3), 343–356. https://doi.org/10.1111/jiec.12187

> Ivanova, D., & Wood, R. (2020). The unequal distribution of household carbon footprints
> in Europe and its link to sustainability. *Global Sustainability*, 3, e18.
> https://doi.org/10.1017/sus.2020.12

## Climate physics and scoring metric

> Allen, M. R., Friedlingstein, P., Girardin, C. A. J., Jenkins, S., Malhi, Y., Mitchell-
> Larson, E., Peters, G. P., & Rajamani, L. (2022). Net zero: Science, origins, and
> implications. *Annual Review of Environment and Resources*, 47, 849–887.
> https://doi.org/10.1146/annurev-environ-112320-105050

> IPCC. (2021). Summary for Policymakers. In *Climate Change 2021: The Physical Science
> Basis. Contribution of Working Group I to the Sixth Assessment Report of the
> Intergovernmental Panel on Climate Change*. Cambridge University Press.
> https://www.ipcc.ch/report/ar6/wg1/

Used for the best estimate and likely range of warming per 1000 Gt CO₂ (0.45 °C, 0.27 to
0.63), SPM D.1.1: the rule behind the scoreboard's CO₂-only warming.

## Combustion emission factors

> IPCC. (2006). *2006 IPCC Guidelines for National Greenhouse Gas Inventories*, Volume 2:
> Energy, Chapter 3: Mobile Combustion, Tables 3.2.1 and 3.2.2.
> https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/2_Volume2/V2_3_Ch3_Mobile_Combustion.pdf

Red Worlds uses the default road-transport CO₂, CH₄ and N₂O factors for motor gasoline and
gas/diesel oil. The characterised EXIOBASE GHG row uses IPCC 2007 GWP100, so CH₄ and N₂O are
converted with 25 and 298 respectively. The stationary-combustion chapter is the intended
factor source once a compatible Region 3 residential-gas activity balance is available:
https://www.ipcc-nggip.iges.or.jp/public/2006gl/pdf/2_Volume2/V2_2_Ch2_Stationary_Combustion.pdf

## Register and method for sizing interventions

> MacKay, D. J. C. (2008). *Sustainable Energy — Without the Hot Air*. UIT Cambridge.
> https://www.withouthotair.com/

## Tape sizing — external figures

These do not come from the IO table. They convert a tape's real-world cover magnitude into
a fraction of a product basket, so they sit in `data/tech_choices/options.toml` as a
`regional_ceiling_basis` and are only as good as the source. See `docs/backlog.md`
§Tape sizing figures for the work item to firm them up.

> Dingel, J. I., & Neiman, B. (2020). How many jobs can be done at home?
> *Journal of Public Economics*, 189, 104235. https://doi.org/10.1016/j.jpubeco.2020.104235

37% of US jobs can be performed entirely at home. The replication code and the
occupational classification are at https://github.com/jdingel/DingelNeiman-workathome.

> Sostero, M., Milasi, S., Hurley, J., Fernández-Macías, E., & Bisello, M. (2020).
> *Teleworkability and the COVID-19 crisis: a new digital divide?* JRC Working Papers
> Series on Labour, Education and Technology 2020/05. European Commission, Seville.

Applies the Dingel–Neiman classification to Europe and reaches the same 37% for EU
dependent employment. Red Worlds shades this to ~35% for Region 3, which also contains
middle-income economies that Dingel & Neiman's cross-country extension scores lower.

> Eurostat. *Passenger mobility statistics.* Statistics Explained.
> https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Passenger_mobility_statistics

Commuting is the largest single reason for daily distance travelled, ranging from 27% of
daily distance in Germany to 47% in Croatia. Red Worlds uses ~30% for commuting's share of
household car distance, at the low end deliberately: annual distance carries more
long-distance leisure travel than daily distance does.

## Emissions intensity over time

Context for the baseline walk's own fall in CO₂ per unit of GDP. No number here is read by the engine. The first was the
2011 → 2026 factor used until the tapes were solved on the walked world.

> Enerdata. *World CO₂ intensity of GDP.* Global Energy & CO₂ Data yearbook.
> https://yearbook.enerdata.net/co2/world-CO2-intensity.html

Global CO₂ intensity of GDP fell an average of 2.2% a year over 2010–2019 and stood 27% below
its 2010 level by 2025 — about −2.1%/yr compounded.

> European Environment Agency. *Greenhouse gas emission intensity of electricity generation.*
> https://www.eea.europa.eu/en/analysis/indicators/greenhouse-gas-emission-intensity-of-1/greenhouse-gas-emission-intensity

EU electricity emission intensity fell 26% in the decade to 2024, reaching 213 g CO₂/kWh.
Recorded as context rather than used directly.

> World Bank. *Carbon intensity of GDP.* Indicator EN.GHG.CO2.RT.GDP.KD.
> https://data.worldbank.org/indicator/EN.GHG.CO2.RT.GDP.KD

An alternative series for the same quantity, for anyone wanting to check the figure above
against a different compiler.

---

## The baseline walk (plan 03)

Sources for [`plans/03-baseline-walk.md`](plans/03-baseline-walk.md). Every entry below was
checked against the Crossref record for its DOI on 2026-11-11 (authors, year, title, journal,
pages). Links go to the publisher; several are paywalled.

**Walking an input-output table forward**

> De Koning, A., Huppes, G., Deetman, S., & Tukker, A. (2016). Scenarios for a 2 °C world: a
> trade-linked input–output model with high sector detail. *Climate Policy*, 16(3), 301–317.
> https://doi.org/10.1080/14693062.2014.999224

> Beaufils, T., & Wenz, L. (2022). A scenario-based method for projecting multi-regional
> input–output tables. *Economic Systems Research*, 34(4), 440–468.
> https://doi.org/10.1080/09535314.2021.1952404

> Dai, N., Liu, Q., Li, M., Malik, A., & Lenzen, M. (2024). Coupling an integrated assessment
> model with an input–output database. *Economic Systems Research*, 36(4), 527–544.
> https://doi.org/10.1080/09535314.2024.2387023

> Kikstra, J. S., Li, M., Brockway, P. E., Hickel, J., Keysser, L., Malik, A., Rogelj, J.,
> et al. (2024). Downscaling down under: towards degrowth in integrated assessment models.
> *Economic Systems Research*, 36(4), 576–606. https://doi.org/10.1080/09535314.2023.2301443

Wiebe et al. 2018, Cap et al. 2024, Vita et al. 2019, Bjelle et al. 2021, Södersten et al.
2018 and Ivanova & Wood 2020 are cited in full under *Scenario implementation in EE-MRIO*
above.

**The baseline scenario (CMIP7 Medium), the SSPs and long-term scenario models**

> O'Neill, B. C., Kriegler, E., Ebi, K. L., Kemp-Benedict, E., Riahi, K., Rothman, D. S.,
> van Ruijven, B. J., et al. (2017). The roads ahead: Narratives for shared socioeconomic
> pathways describing world futures in the 21st century. *Global Environmental Change*, 42,
> 169–180. https://doi.org/10.1016/j.gloenvcha.2015.01.004

> Riahi, K., van Vuuren, D. P., Kriegler, E., Edmonds, J., O'Neill, B. C., Fujimori, S.,
> Bauer, N., et al. (2017). The Shared Socioeconomic Pathways and their energy, land use, and
> greenhouse gas emissions implications: An overview. *Global Environmental Change*, 42,
> 153–168. https://doi.org/10.1016/j.gloenvcha.2016.05.009

> Van Vuuren, D. P., O'Neill, B. C., Tebaldi, C., Sanderson, B. M., Chini, L. P.,
> Friedlingstein, P., Hasegawa, T., et al. (2026). The Scenario Model Intercomparison Project
> for CMIP7 (ScenarioMIP-CMIP7). *Geoscientific Model Development*, 19(7), 2627–2656.
> https://doi.org/10.5194/gmd-19-2627-2026

Van Vuuren et al. 2026 defines the baseline's scenario, *Medium* (§3.3), and its path
beyond 2100 (§4).

> Van Vuuren, D. P., et al. (2026). *ScenarioMIP-CMIP7 marker scenarios: harmonised and
> infilled emissions and climate assessment*, marker scenario workbook v0.2 [Data set].
> Zenodo. https://doi.org/10.5281/zenodo.19825038

Medium's marker run (IMAGE 3.4) in the comparison table (`data/baseline/comparison.csv`):
world fossil and industrial CO₂, harmonised to 2023, and its cumulative total to 2100. The
native series, population, GDP and the range of the seven models running Medium are from
the scenario database, v0.1, https://doi.org/10.5281/zenodo.22296051. IIASA's licence
allows parts to be quoted with citation; only world figures are entered.

> Hausfather, Z. (2026). Explainer: The CMIP7 emissions scenarios – and how they explore
> future climate change. *Carbon Brief*.
> https://www.carbonbrief.org/explainer-the-cmip7-emissions-scenarios-and-how-they-explore-future-climate-change

Used for Medium's headline figures (cumulative CO₂, warming in 2100 and its range, the
year 2 °C is passed), from a simple-climate-model ensemble on the published scenario data.

> KC, S., et al. (2024). *Updating the Shared Socioeconomic Pathways (SSPs) Global
> Population and Human Capital Projections*. IIASA Working Paper WP-24-003. Data: https://doi.org/10.5281/zenodo.7767425; 2025-rebased projections,
> https://doi.org/10.5281/zenodo.21738149 (CC BY 4.0).

The population half of SSP2 in its 2024/25 update. Full author list still to be taken from
the working paper.

> KC, S. (2026). *SSP Population and Human-Capital Projections, 2025-Rebased, 2025-2100
> (zen2025V01)* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.21738149

The population after 2025 in `data/baseline/economy.csv` (SSP2 file, summed by country).
CC BY 4.0.

> OECD (2025). *OECD global long-run economic scenarios: 2025 update.* OECD Economic Policy
> Papers, No. 36. OECD Publishing, Paris. https://doi.org/10.1787/00353678-en

> OECD (2025). *Economic Outlook 117, long-term scenarios* [Data set], dataflow
> `OECD.ECO.MAD,DSD_EO_LTB@DF_EO_LTB`. https://sdmx.oecd.org/public/rest/data/OECD.ECO.MAD,DSD_EO_LTB@DF_EO_LTB,1.0

GDP after 2025 when fetched: case `BAU1` (business as usual, median climate damage), measure
`GDPVTRD` (potential GDP at purchasing power parity). Used under the OECD's terms and
conditions, which allow reuse with credit and are not one of the licences this repository
commits data under: the file is fetched, and nothing derived from it is committed.

> IEA (2026). *World Energy Outlook 2026*. IEA, Paris. CC BY 4.0 for the report body and
> Annex B; Annex A is non-commercial and is not used.
> https://www.iea.org/reports/world-energy-outlook-2026

Read 2026-12-23. Table 2.1, "GDP average growth assumptions by region", p. 115: the committed GDP
fallback to 2050 (`data/baseline/gdp_growth_outlook.csv`) and the world GDP growth in the
comparison table. Table B.1, p. 490 (Annex B): world population. Section 3.2.2, p. 133:
energy-related CO₂ in the Current Policies Scenario, about 38 Gt to 2050. Section 3.4, pp.
150–155: electricity demand, generation and nuclear, which sets the world's nuclear growth in the
electricity rule (`data/baseline/electricity_forward.csv`). Chapter 3, p. 148: industry's energy per tonne or unit of value added,
which sets steel and cement per tonne after 2025 (`data/baseline/intensity_rates.csv`). Annex A (CC BY-NC-SA 4.0), tables A.2a, A.4a and A.5a: CO₂,
energy and activity by sector in the Current Policies Scenario, quoted beside the walk and not committed as data.

> IEA (2025). *World Energy Outlook 2025*. IEA, Paris. CC BY 4.0 for the report body and
> Annex B. https://www.iea.org/reports/world-energy-outlook-2025

One part is still used: section 3.2.2, p. 124, power's share of CO₂ in 2050, which the 2026 edition does not give.
Section 3.3, p. 125, the fall in end-use energy per unit of GDP, set the crude intensity step after 2025 until 2026-12-23.

> NGFS (2024). *NGFS Climate Scenarios for central banks and supervisors, Phase V*, scenario
> data set v5.1. Network for Greening the Financial System, Paris.
> https://www.ngfs.net/ngfs-scenarios-portal/

The Current Policies runs of three models, read for the world's rate of fall in CO₂ per
unit of GDP after 2050 (−1.40 to −1.84% a year): one of the three pathways behind the band
in the comparison table. Cited; the data is not reproduced.

> Armstrong McKay, D. I., Staal, A., Abrams, J. F., Winkelmann, R., Sakschewski, B.,
> Loriani, S., Fetzer, I., Cornell, S. E., Rockström, J., & Lenton, T. M. (2022). Exceeding
> 1.5 °C global warming could trigger multiple climate tipping points. *Science*,
> 377(6611), eabn7950. https://doi.org/10.1126/science.abn7950

Used for the warming thresholds named in the description of the 2050 world.

> Krey, V. (2014). Global energy-climate scenarios and models: a review. *WIREs Energy and
> Environment*, 3(4), 363–383. https://doi.org/10.1002/wene.98

> Jewell, J., & Cherp, A. (2023). The feasibility of climate action: Bridging the inside and
> the outside view through feasibility spaces. *WIREs Climate Change*, 14(5), e838.
> https://doi.org/10.1002/wcc.838

> Vaidyanathan, G. (2021). Integrated assessment climate policy models have proven useful,
> with caveats. *Proceedings of the National Academy of Sciences*, 118(9), e2101899118.
> https://doi.org/10.1073/pnas.2101899118

> Grubler, A., Wilson, C., Bento, N., Boza-Kiss, B., Krey, V., McCollum, D. L., Rao, N. D.,
> et al. (2018). A low energy demand scenario for meeting the 1.5 °C target and sustainable
> development goals without negative emission technologies. *Nature Energy*, 3(6), 515–527.
> https://doi.org/10.1038/s41560-018-0172-6

**Technology change: diffusion, feasibility and saturation** (used in
`docs/design/technology_change.md`, from research notes R33 and R34, 2026-11-16; most were
read at abstract or summary level and their figures are marked there to be confirmed)

> Cherp, A., Vinichenko, V., Tosun, J., Gordon, J. A., & Jewell, J. (2021). National growth
> dynamics of wind and solar power compared to the growth required for global climate
> targets. *Nature Energy*, 6, 742–754. https://doi.org/10.1038/s41560-021-00863-0

> Kazlou, T., Cherp, A., & Jewell, J. (2024). Feasible deployment of carbon capture and
> storage and the requirements of climate targets. *Nature Climate Change*, 14, 1047–1055.
> https://doi.org/10.1038/s41558-024-02104-0

> Odenweller, A., Ueckerdt, F., Nemet, G. F., Jensterle, M., & Luderer, G. (2022).
> Probabilistic feasibility space of scaling up green hydrogen supply. *Nature Energy*, 7,
> 854–865. https://doi.org/10.1038/s41560-022-01097-4

> Bento, N., & Wilson, C. (2016). Measuring the duration of formative phases for energy
> technologies. *Environmental Innovation and Societal Transitions*, 21, 95–112.
> https://doi.org/10.1016/j.eist.2016.04.004

> Vinichenko, V., Cherp, A., & Jewell, J. (2021). Historical precedents and feasibility of
> rapid coal and gas decline required for the 1.5 °C target. *One Earth*, 4, 1477–1490.
> https://doi.org/10.1016/j.oneear.2021.09.012

> Dargay, J., Gately, D., & Sommer, M. (2007). Vehicle ownership and income growth,
> worldwide: 1960–2030. *The Energy Journal*, 28(4), 143–170.

> Pauliuk, S., Wang, T., & Müller, D. B. (2013). Steel all over the world: estimating
> in-use stocks of iron for 200 countries. *Resources, Conservation and Recycling*, 71,
> 22–30. (Bibliographic details to be confirmed against the record.)

> Bodirsky, B. L., et al. (2015). Global food demand scenarios for the 21st century.
> *PLoS ONE*, 10(11), e0139201. https://doi.org/10.1371/journal.pone.0139201

> Wiedenhofer, D., Guan, D., Liu, Z., Meng, J., Zhang, N., & Wei, Y.-M. (2017). Unequal
> household carbon footprints in China. *Nature Climate Change*, 7, 75–80.

> Bogra, S., Creutzig, F., & Pichler, P.-P. (2025). *Journal of Industrial Ecology*,
> 29(5), 1736–1747. On urban and rural household footprints in India. Title to be taken
> from the record.

- Our World in Data, CO₂ and greenhouse gas emissions dataset (population and GDP per head
  columns), used in the first cement test on the technology-change page; read locally, not
  committed. The built step uses the Maddison figures below instead. https://github.com/owid/co2-data

**Technology cost and maturity**

> Way, R., Ives, M. C., Mealy, P., & Farmer, J. D. (2022). Empirically grounded technology
> forecasts and the energy transition. *Joule*, 6(9), 2057–2082.
> https://doi.org/10.1016/j.joule.2022.08.009

CC BY 4.0. Two uses. Its learning parameters (Document S1: solar PV 0.319, wind 0.194, about
20% and 13% cheaper per doubling) are the experience exponents for wind and solar installed
cost after 2024 (`data/baseline/technology_costs.csv`), fitted there on cost against
cumulative generation and applied here to installed cost against cumulative capacity. Its
model of deployment, growth by a percentage each year until a cap bends it, is the shape of
the forward rule for solar and wind's share of generation.

Three sources behind the range of the ceiling on solar and wind's share (60 to 90%) in
`data/baseline/electricity_forward.csv`. The details below were given from memory and are
**to be confirmed** against each record:

> Tong, D., Farnham, D. J., Duan, L., et al. (2021). Geophysical constraints on the
> reliability of solar and wind power worldwide. *Nature Communications*, 12, 6146.
> https://doi.org/10.1038/s41467-021-26355-z

> Sepulveda, N. A., Jenkins, J. D., de Sisternes, F. J., & Lester, R. K. (2018). The role of
> firm low-carbon electricity resources in deep decarbonization of power generation.
> *Joule*, 2(11), 2403–2420. https://doi.org/10.1016/j.joule.2018.08.006

> Denholm, P., et al. (2022). *Examining Supply-Side Options to Achieve 100% Clean
> Electricity by 2035*. National Renewable Energy Laboratory, NREL/TP-6A40-81644.

- IEA (2026), *Energy Technology Perspectives 2026*, IEA, Paris. Licence: CC BY 4.0. Chapter 3
  holds the technology deployment dashboards; its technical notes define the market status
  categories used in the design doc. https://www.iea.org/reports/energy-technology-perspectives-2026
- IEA (2025), *World Energy Outlook 2025*, IEA, Paris. Licence: CC BY 4.0 for the report;
  CC BY NC SA 4.0 for Annex A, whose tables therefore cannot be committed here.
  https://www.iea.org/reports/world-energy-outlook-2025
- IEA (2023), *Net Zero Roadmap: A Global Pathway to Keep the 1.5 °C Goal in Reach* (2023
  update), IEA, Paris. Licence: CC BY 4.0.
  https://www.iea.org/reports/net-zero-roadmap-a-global-pathway-to-keep-the-15-0c-goal-in-reach
- IEA (2025), *Global Energy and Climate Model* documentation, "Understanding GEC Model
  scenarios" (the scenario definitions for the World Energy Outlook 2025).
  https://www.iea.org/reports/global-energy-and-climate-model/understanding-gec-model-scenarios
- IEA terms of use, which separate CC BY 4.0 reports from datasets and data annexes.
  https://www.iea.org/terms
- IAEA (2025), *World Fusion Outlook 2025*, including global deployment modelling by the MIT
  Energy Initiative. Cited for ranges only; figures quoted in the design doc are from
  summaries and are to be confirmed in the report. https://doi.org/10.61092/iaea.agh6-zpih
- IRENA (2025), *Renewable power generation costs in 2024*, International Renewable Energy
  Agency, Abu Dhabi. The source of the installed costs, running costs, lifetime and cost of
  capital behind the wind and solar recipes (`data/baseline/technology_costs.csv`). Reuse
  terms, read in the report 2026-11-13: material "may be freely used, shared, copied,
  reproduced, printed and/or stored, provided that appropriate acknowledgement is given of
  IRENA as the source and copyright holder"; third-party material in it is excluded. Not a
  Creative Commons licence, so only a few cited figures are entered, by hand.
  https://www.irena.org/Publications/2025/Jun/Renewable-Power-Generation-Costs-in-2024
- EDGAR (2025), *Community GHG database*, version EDGAR_2025_GHG, European Commission, Joint
  Research Centre. Fossil CO₂ by sector and country: the record of the walk's sector check
  until November 2026, read locally, when CEDS replaced it. The EU's own material is CC BY
  4.0; the CO₂ series (IEA-EDGAR CO₂) is built on IEA data and is CC BY-NC-ND 4.0, so it was
  never committed (terms read 2026-11-13). https://edgar.jrc.ec.europa.eu/report_2025

**Emissions by sector**

> Hoesly, R., Smith, S. J., Ahsan, H., Prime, N., O'Rourke, P., Crippa, M., Klimont, Z.,
> Guizzardi, D., Feng, L., Harkins, C., McDonald, B., & Wang, S. (2025). *CEDS v_2025_03_18
> Aggregate Data* [Data set]. Community Emissions Data System. Zenodo.
> https://doi.org/10.5281/zenodo.15059443 (concept DOI 10.5281/zenodo.15059442)

CC BY 4.0 (the record's licence field, read 2026-11-14). Fossil and industrial CO₂ by
country and sector, 1750–2023; the file used is
`CO2_CEDS_estimates_by_country_sector_v_2025_03_18.csv`, fetched 2026-11-14. Summed into
`data/baseline/sector_co2.csv`: the record of the walk's sector check and the series the
crude intensity step is fitted on.

> Hoesly, R. M., Smith, S. J., et al. (2018). Historical (1750–2014) anthropogenic emissions of reactive gases and
> aerosols from the Community Emissions Data System (CEDS). *Geoscientific Model
> Development*, 11, 369–408. https://doi.org/10.5194/gmd-11-369-2018

The method behind CEDS, to cite alongside the data. Given from memory; **to be confirmed**
against the record and the CEDS repository (https://github.com/JGCRI/CEDS).

**Demographics and households**

> Chen, S., Huang, Q., Muttarak, R., Fang, J., Liu, T., He, C., Liu, Z., & Zhu, L. (2022).
> Updating global urbanization projections under the Shared Socioeconomic Pathways.
> *Scientific Data*, 9(1), 137. https://doi.org/10.1038/s41597-022-01209-5

> Ottelin, J., Heinonen, J., Nässén, J., & Junnila, S. (2019). Household carbon footprint
> patterns by the degree of urbanisation in Europe. *Environmental Research Letters*, 14(11),
> 114016. https://doi.org/10.1088/1748-9326/ab443d

> Rao, N. D., Sauer, P., Gidden, M., & Riahi, K. (2019). Income inequality projections for
> the Shared Socioeconomic Pathways (SSPs). *Futures*, 105, 27–39.
> https://doi.org/10.1016/j.futures.2018.07.001

**Food**

> Springmann, M., Clark, M., Mason-D'Croz, D., Wiebe, K., Bodirsky, B. L., Lassaletta, L.,
> de Vries, W., et al. (2018). Options for keeping the food system within environmental
> limits. *Nature*, 562(7728), 519–525. https://doi.org/10.1038/s41586-018-0594-0

> Poore, J., & Nemecek, T. (2018). Reducing food's environmental impacts through producers
> and consumers. *Science*, 360(6392), 987–992. https://doi.org/10.1126/science.aaq0216

> Zhao, J., Huang, J., & Nie, F. (2022). The Income Elasticities of Food, Calories, and
> Nutrients in China: A Meta-Analysis. *Nutrients*, 14(22), 4711.
> https://doi.org/10.3390/nu14224711

**Data sources**

- Ember, yearly electricity data by country and source. CC BY 4.0.
  https://ember-energy.org/data/electricity-data-explorer/
- PRIMAP-hist national historical emissions time series, **v2.6** (later versions are
  non-commercial). CC BY 4.0. https://zenodo.org/records/13752654
- JRC baseline projection by MR-GRAS. https://publications.jrc.ec.europa.eu/repository/handle/JRC120513
- IEA (2025), *Energy and AI*. Cited for figures only. https://www.iea.org/reports/energy-and-ai
- IEA (2026), *Global EV Outlook 2026*, IEA, Paris. Report: CC BY 4.0. Its data file is
  under the IEA's terms for non-CC material; the 2025 edition's data file is CC BY 4.0
  (both read 2026-11-14). https://www.iea.org/reports/global-ev-outlook-2026

**Road transport** (the road step, plan 03, task 11; read 2026-12-23)

- IEA (2026), *Global EV Outlook 2026*, IEA, Paris. Report text only, CC BY 4.0. "Trends in
  electric cars" and "Trends in other EV modes" for the electric share of car and truck sales by
  region in 2025; "Outlook for electric mobility" for the oil that electric vehicles displace
  (1.7 million barrels a day in 2025, about 9 in 2035) and the electricity they draw (250 TWh in
  2025, over 1,500 in 2035, Current Policies).
- IEA (2025), *Global EV Outlook 2025*, IEA, Paris. Report text, CC BY 4.0. One car in ten on
  China's roads electric at the end of 2024, close to one in twenty in Europe; India's sales share.
  https://www.iea.org/reports/global-ev-outlook-2025
- IEA (2024), *Global EV Outlook 2024*, IEA, Paris. Report text, CC BY 4.0. About 3.5 million
  battery electric cars in the United States and over 90% of the world's electric trucks in China,
  2023. https://www.iea.org/reports/global-ev-outlook-2024
- Ritchie, H., "Cars, planes, trains: where do CO₂ emissions from transport come from?", Our World
  in Data (CC BY 4.0), from IEA figures for 2018: passenger road 45.1% of transport CO₂, road
  freight 29.4%. https://ourworldindata.org/co2-emissions-from-transport
- CEDS v_2025_03_18, sectors `1A3ai_International-aviation`, `1A3aii_Domestic-aviation`,
  `1A3di_International-shipping` and `1A3dii_Domestic-navigation`: aircraft and ships, the world and by country, 1980–2023.
- CEDS v_2025_03_18, sector `1A3b_Road`: road CO₂ by country and year (cited in full above).
- IPCC 2006, volume 2, table 3.2.1: CO₂ per TJ of petrol and diesel (cited in full above).
- Vehicle lives: Held et al. 2021 and Greene and Leard 2024, below.

**Steel and cement by tonnes** (the materials step, plan 03, task 9; data read 2026-12-23)

> Andrew, R. M. (2026). *Global CO₂ emissions from cement production*, version 260526
> [Data set]. Zenodo. https://doi.org/10.5281/zenodo.20397304. CC BY 4.0. Cement made and the
> CO₂ from its chemistry, by country.

- U.S. Geological Survey, *Minerals Yearbook*, Iron and Steel, 2015, 2016, 2019 and 2023
  editions: crude steel by country, 2011–2023. Public domain.
  https://www.usgs.gov/centers/national-minerals-information-center/iron-and-steel-statistics-and-information
- U.S. Geological Survey, Data Series 140, *Historical statistics for mineral and material
  commodities in the United States*, iron and steel: the world total before 2011. Public
  domain.

> Bolt, J., & van Zanden, J. L. (2024). Maddison-style estimates of the evolution of the world
> economy: a new 2023 update. *Journal of Economic Surveys*. The Maddison Project Database
> 2023: income per head by country. CC BY 4.0 (its release page, read 2026-12-23). Read
> through Our World in Data.

> Cao, Z., Myers, R. J., Lupton, R. C., Duan, H., Sacchi, R., Zhou, N., Miller, T. R.,
> Cullen, J. M., Ge, Q., & Liu, G. (2020). The sponge effect and carbon emission mitigation
> potentials of the global cement cycle. *Nature Communications*, 11, 3777.
> https://doi.org/10.1038/s41467-020-17583-w. That the stock of cement levels off with income.
> (Bibliographic details to be confirmed against the record.)

- Population by country: Gapminder (CC BY 4.0) to 1949; United Nations, *World Population
  Prospects 2024* (CC BY 3.0 IGO) after. Read through Our World in Data.

**Sources found by the survey of 2026-11-14** (plan 03, *Variable inventory*). Licences as
read on each publisher's page that day; author lists still to be completed from the
records.

- ScenarioMIP-CMIP7 marker scenarios, harmonised and infilled emissions and climate
  outcomes, v0.2 (2026). https://doi.org/10.5281/zenodo.19825038. The full scenario data,
  v0.1: https://doi.org/10.5281/zenodo.22296051. IIASA's licence adapted from CC BY 4.0:
  figures are cited, the data is not reproduced. The source of Medium's yearly CO₂.
- OECD (2025), *Economic Outlook 117*, long-term scenarios (dataflow
  `DSD_EO_LTB@DF_EO_LTB`): GDP, population and energy to 2100 for 49 countries and seven
  world regions. The GDP path after 2025 when fetched (cited in full above); fetched, not
  committed.
- Hoesly, R., Smith, S. J., et al., Community Emissions Data System (CEDS), release
  v_2025_03_18. CC BY 4.0. https://zenodo.org/records/15059443
- Climate TRACE emissions inventory. CC BY 4.0 for its own estimates.
  https://climatetrace.org
- Friedlingstein, P., et al. (2026), Global Carbon Budget 2026, supplemental data.
  CC BY 4.0 under the ICOS data licence. https://doi.org/10.18160/gcp-2026
- Andrew, R. M., & Peters, G. P., The Global Carbon Project's fossil CO₂ emissions
  dataset. CC BY 4.0. https://zenodo.org/records/7215364
- US Environmental Protection Agency (2025), *Global Non-CO₂ Greenhouse Gas Emission
  Projections & Mitigation Potential* (EPA 430-R-25-002). Terms to be settled before any
  use beyond citation.
- Schulte et al. (2024), *Earth System Science Data*, 16, 2669.
  https://doi.org/10.5194/essd-16-2669-2024. CC BY 4.0. On the uncertainty of EXIOBASE's
  greenhouse-gas accounts, methane and nitrous oxide in particular. Title and author list
  to be taken from the record.

**The ledger's named assumptions** (cited in `data/baseline/ledger.csv`, plan 03, task 7,
2026-11-16; each read at second hand in research notes R12, R14 and R31 unless said
otherwise, and to be confirmed at the source before a step reads the row)

> McNeil, M. A., & Letschert, V. E. (2010). Modeling diffusion of electrical appliances in
> the residential sector. *Energy and Buildings*, 42(6), 783–790.
> https://doi.org/10.1016/j.enbuild.2009.12.015. The climate ceiling on air conditioner
> ownership, as printed in CLASP's appliance model appendix (R31).

> Davis, L. W., & Gertler, P. J. (2015). Contribution of air conditioning adoption to
> future energy use under global warming. *PNAS*, 112(19), 5962–5967.
> https://doi.org/10.1073/pnas.1423558112

> Andrijevic, M., Byers, E., Mastrucci, A., Smits, J., & Fuss, S. (2021). Future cooling
> gap in shared socioeconomic pathways. *Environmental Research Letters*, 16(9), 094053.
> https://doi.org/10.1088/1748-9326/ac2195. CC BY 4.0.

> Masanet, E., Shehabi, A., Lei, N., Smith, S., & Koomey, J. (2020). Recalibrating global
> data center energy-use estimates. *Science*, 367(6481), 984–986.
> https://doi.org/10.1126/science.aba3758

> Held, M., Rosat, N., Georges, G., Pengg, H., & Boulouchos, K. (2021). Lifespans of
> passenger cars in Europe: empirical modelling of fleet turnover dynamics. *European
> Transport Research Review*, 13, 9. https://doi.org/10.1186/s12544-020-00464-0. CC BY 4.0.

> Greene, D. L., & Leard, B. (2024). On the average lifetime of US light-duty vehicles,
> about 17 years. Cited in R12 from a secondary source; title, venue and DOI to be taken
> from the record.

> Abergel, T., & Delmastro, C. (2020). *Is cooling the future of heating?* International Energy
> Agency, commentary, 13 December. https://www.iea.org/commentaries/is-cooling-the-future-of-heating.
> Heat pumps give 3 to 4 units of heat per unit of electricity over a season (read in extract).

---

## Power pathways (plan 04)

Sources for [`plans/04-power-pathways.md`](plans/04-power-pathways.md), read 2026-12-23 unless said otherwise. Journal
entries were checked against the Crossref record for their DOI, and so were Tong et al. 2021 and Sepulveda et al. 2018,
cited [above](#the-baseline-walk-plan-03). Nothing here is read by the engine yet.

- IEA (2026), *World Energy Outlook 2026*, IEA, Paris. Licence: CC BY 4.0 for the report, CC BY NC SA 4.0 for Annex A.
  The body gives storage to 2035 (p. 359) and Annex B the costs of plants and batteries to 2050 (pp. 494–497). The mix by region to 2050 is in
  Annex A: cited and compared, not committed. https://www.iea.org/reports/world-energy-outlook-2026
- IEA (2024), *The Future of Geothermal Energy*, IEA, Paris. Licence: CC BY 4.0. The executive summary was read.
  https://www.iea.org/reports/the-future-of-geothermal-energy
- Walter, D., Butler-Sloss, S., Issac, A., & Bond, K. (2026), *Harnessing the winds*, Ember. Licence: CC BY 4.0. How much of a
  constant load solar, wind and batteries meet, on ten years of hourly weather.
  https://ember-energy.org/latest-insights/harnessing-the-winds/. Its data is behind the Wind + Solar + Battery Atlas, whose site
  states CC BY 4.0 and whose code repository states no licence. https://ember-labs.org/experiments/wind-solar-battery-atlas
- IAEA (2025), *Energy, Electricity and Nuclear Power Estimates for the Period up to 2050*, Reference Data Series No. 1, 45th
  edition. No open licence stated: cited for a few figures. https://doi.org/10.61092/iaea.gwov-o544
- IAEA (2025), *Nuclear Power Reactors in the World*, Reference Data Series No. 2, 2025 edition. Table 8, reactors connected and
  building times. No open licence stated. https://www-pub.iaea.org/MTCD/Publications/PDF/RDS-2-45_web.pdf
- National Renewable Energy Laboratory, *Annual Technology Baseline*, 2025 electricity edition. Licence: CC BY 4.0, as stated on its
  data record. Not used yet. https://data.openei.org/submissions/8759

> Xu, R., Zeng, Z., Pan, M., Ziegler, A. D., Holden, J., Spracklen, D. V., Brown, L. E., He, X., Chen, D., Ye, B., Xu, H.,
> Jerez, S., et al. (2023). A global-scale framework for hydropower development incorporating strict environmental
> constraints. *Nature Water*, 1(1), 113–122. https://doi.org/10.1038/s44221-022-00004-1

Hydro still worth building, by continent. Read in the authors' accepted version; all rights reserved.

> Hoes, O. A. C., Meijer, L. J. J., van der Ent, R. J., & van de Giesen, N. C. (2017). Systematic high-resolution assessment
> of global hydropower potential. *PLOS ONE*, 12(2), e0171844. https://doi.org/10.1371/journal.pone.0171844

CC BY 4.0. The physical potential of every river, an upper bound and not a buildable amount.

> Sepulveda, N. A., Jenkins, J. D., Edington, A., Mallapragada, D. S., & Lester, R. K. (2021). The design space for
> long-duration energy storage in decarbonized power systems. *Nature Energy*, 6(5), 506–516.
> https://doi.org/10.1038/s41560-021-00796-8

How cheap long storage has to be before it replaces firm power. Read in the abstract, at second hand.

---

## Home heating (plan 03, task 37)

- Eurostat, *Disaggregated final energy consumption in households - quantities* (nrg_d_hhq), 2017 to 2019, downloaded 2026-12-23. © European
  Union; reuse authorised with acknowledgement. https://ec.europa.eu/eurostat/databrowser/view/nrg_d_hhq
- IPCC (2006), *Guidelines for National Greenhouse Gas Inventories*, volume 2, chapter 2, table 2.5: CO₂, methane and nitrous oxide per TJ of
  fuel burnt in homes. The CO₂ figures were checked against Commission Implementing Regulation (EU) 2018/2066, annex VI, which repeats them; the
  chapter itself would not load on 2026-12-23, so the methane and nitrous oxide figures are not checked. For gas they add 0.3%.
- MacKay (2008), cited in full [above](#register-and-method-for-sizing-interventions): chapter 2 for comparing energy one kilowatt-hour for one, p. 27, and chapter 21 for heating:
  what a building needs, p. 140, and heat pumps, p. 147.
