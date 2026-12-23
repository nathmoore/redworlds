# Backlog

The informal working backlog for Red Worlds. Two tiers:

- **This file** holds direction, sequencing, and open modelling decisions: things that need
  thinking or a model run before they are implementable.
- **GitHub issues** hold implementable units: one function, one test file, a clear done
  condition. When an item here becomes that shaped, promote it to an issue and link it.

Dated entries, newest at the top of each section. Strike or move items rather than deleting
them, so the reasoning trail survives.

The ordered execution view for completing all nine tapes is
[`plans/02-tape-completion.md`](plans/02-tape-completion.md), closed 2026-09-22. This backlog remains the authority for
the modelling questions that plan routes into implementation work.

---

## Sequencing (MVP path)

The MVP the game needs is a stateless function: one 2050 baseline world, one shock, one
Leontief solve, a deployment curve, a 50-year cumulative delta. See
`docs/design/red_carbon_contract.md` §7. Order of work:

1. [x] ~~Rewrite `docs/design/game_mechanics.md`, `docs/design/assumptions.md` and
       `examples/prompts/red_worlds_context.md` to the 2050 tape contract.~~ Done 2026-09-16,
       together with `architecture.md`, the READMEs and CLAUDE.md.
2. [x] ~~`load_config()` — GitHub issue #5.~~ Done 2026-09-17 (`tests/test_config.py`;
       the `exiobase_mrio` integration fixture is now live).
3. [x] ~~`scale_final_demand()` and `get_sector_emissions()`. First REDUCE runs end to end
       on `pymrio.load_test()`.~~ Done 2026-09-17, with `get_region_emissions()`,
       `recalculate_from_final_demand()` (Y-side path, reuses L) and `apply_reduce()`
       (issue #8). Emissions are consumption-based (`D_cba`).
4. [x] ~~A test-world concordance fixture under `tests/fixtures/` so region aggregation gets
       real unit tests.~~ Done 2026-09-16 (`tests/fixtures/test_world_regions.csv`; the
       `exiobase_mrio` integration fixture also exists now). Scenario-mapping fixture still to do.
5. [x] ~~Validate `region_mapping.csv` against the real EXIOBASE 3.8.2 download (integration
       test); settle Taiwan (CSV says region 7, game design says 6).~~ Done 2026-09-17:
       Taiwan is region 6 per the game's regions doc; integration test checks the CSV's
       codes equal the table's.
6. [ ] `jobs/build_baseline.py` stub: 2011 EXIOBASE → capital endogenised → CMIP7 Medium 2050
       world → 2050–2100 trajectory. First check the capital-flow data resolution (see
       Modelling decisions).
7. [ ] `score_tape()` composition returning the result shape in the contract doc §4.3.
8. [x] ~~First empirical notebook: "what does a 0.5% cut in Region 3 household demand do to
       cumulative CO2 2050–2100?" This is the moment outsiders can use the repo.~~ Done
       2026-09-17 on the 2011 table (`examples/03_first_reduce_number.ipynb`): a 1% cut
       is −59 Mt/yr, one brick ≈ 0.33% at flat deployment. Re-run once the 2050
       baseline exists.
9. [x] ~~Fix stub TODO issue numbers (issue #10) and merge the two references files.~~ Done
       2026-09-16 for the five issues that exist (#5–#9). The engine primitives, `capital.py`,
       `scoring.py` and `build_baseline.py` have no issues yet (issue #10 assumed #11–#15,
       which Dependabot took): their TODOs point here.
10. [x] ~~Create GitHub issues for the stubs without one.~~ Done 2026-09-21. Every
       `TODO: implement` in `src/` now names a real issue: #15 `rebalance_economy`,
       #16 `shift_sector_share`, #17 the baseline walk (*done 2026-12-23;* it replaced `intensity.py`'s two
       stand-in scalars and finishing `build_baseline`), #18 `update_scenarios`.
       #5 `load_config` and #8 `apply_reduce` closed as shipped.

Phase 2, not on the MVP path: per-player worlds, the shared job queue, multi-tape
interaction, nightly growth.

---

## Beta Day tape table (the game's next epic, 2026-09-18)

The game's next playtest scores real tapes from **a precomputed table** produced here, not
from a live worker: the per-play inputs are tape id, outcome fraction and push level, and
Y-side shocks are linear in the fraction, so each tape's solve runs once and ships as JSON.
The queue/worker design in `architecture.md` is unchanged and becomes necessary only when
tapes must interact. Contract: `docs/design/red_carbon_contract.md` §4.4.

- [ ] **T1 Cache the aggregated baseline.** `jobs/build_baseline.py` for now means: load
      2011 pxp → `aggregate_regions` → `endogenise_capital` → `calc_all` → persist to
      `data/worlds/baseline_2011_agg7/`; add `just baseline`. *Done when:* a second process
      loads it in seconds and `total_emissions` matches notebook 03 (44.5 Gt). The SSP2
      walk stays a TODO in the docstring, not a stub in the way.
- [ ] **T2 Populate the tape records and the concordance.** `data/tech_choices/options.toml`
      and `data/concordances/exiobase_to_scenario.csv` are placeholders. One record per game
      tape (`eca_nuclear`, `eca_geothermal`, `eca_fusion`, `eca_electric_vehicle_transition`,
      `eca_smart_grid`, `eca_ban_gas_supply`, `eca_extended_product_lifetimes`, `eca_buy_less`,
      `eca_remote_work_commuters`) with the contract §4.2 fields plus a `beta_day_assumption`
      text field. Baskets use exact `products.txt` labels. Each record also carries
      `regional_ceiling` — the physical maximum for that intervention in the region
      (land, resource or behavioural, MacKay-style) — from which the game derives how
      many copies of the tape exist. *Done when:* a loader validates every product in
      every basket against the aggregated table's index, and every record has a
      ceiling with its basis stated.
- [ ] **T3 REDUCE tapes through the existing path.** `apply_reduce` works; the three REDUCE
      tapes need their baskets (T2) and, for the commuting tape, the direct-household
      emissions fix (scale the `F_Y` row by the fuel product's own change — see Open).
- [x] **T4 Consumer-side SWAP.** `apply_swap`: cut product A in the region's household
      column by `pct_rollout`; add product B at the tape's service-equivalent (COP 3 for gas
      → heat-pump electricity; ~⅓ energy for petrol → EV electricity), priced; re-spend the
      remainder flat across the household basket via `rebalance_economy` (flat weighting,
      as sanctioned above). *Done when:* `gdp_impact` ≈ 0 for a SWAP (the closed-budget check).
- [x] **T5 BUILD, construction phase.** GFCF injection in the region across *Construction
      work (45)* 40%, *Machinery and equipment n.e.c. (29)* 42%, *Electrical machinery (31)*
      9%, *Other business services (74)* 9% (Wood/Wiebe 2018 SI1), spread over `build_years`.
      Injection, with the reallocation flag exposed but off. Returns the construction-phase
      annual delta (positive). *Done when:* nuclear's construction total is a few percent of
      its operating abatement.
- [x] **T6 BUILD, operating phase — A-matrix mix change.** Decided 2026-09-18 (game): for
      every region-3 column of `A` (and the region's `Y` columns), move the fossil
      electricity input coefficients (*Electricity by coal / gas / petroleum*) to the built
      product (*Electricity by nuclear* / *by Geothermal*) sized to the tape's TWh at the
      table's basic price, keeping each column total; re-invert `L`; rescale nothing in `S`
      (the target product's own intensity row already exists). Wiebe et al. 2018 §3.3. A
      Y-only substitution is a cross-check, not the method — industrial electricity sits
      in `Z`. Returns the operating-phase annual delta (negative). *Done when:* nuclear lands
      in the contract's 0.5–1.8 Gt range at the 10-reactor cover.
- [x] **T7 Grid tape — efficiency and demand response, completed 2026-09-21.** The game-side
      decision excludes distributed solar and defines Smart Grid as lower grid losses plus
      demand response. The pure A-matrix action lowers generation inputs to transmission and
      distribution for a 6.2% → 4% loss change, then lowers electricity inputs to other
      industries by a provisional 2%. It does not change generation shares or claim avoided
      curtailment: this MRIO has no dispatch, capacity or time resolution from which to
      derive that effect. The cached-world result is −0.074 Gt CO₂e at 0% demand response,
      −0.476 Gt at 2% (0.86 brick), and −0.677 Gt at 3% (1.22 bricks). The record is
      numerical and `provisional`; firmer evidence for the demand-response saving is the
      promotion gate.
- [x] **T8 Fusion.** Nuclear's mechanics with `build_years_reference` 20 and 2× capex per GW;
      the table gets one honest number, the game's outcome band carries the maturity story.
- [x] **T9 The export job.** `jobs/export_tape_table.py` (notebook 04 first if faster):
      for each record, run from the cached baseline and write `data/exports/tape_table_<date>.json`
      — per tape `annual_delta_construction`, `annual_delta_operating`, `gdp_impact_full`,
      `build_years_reference`, `deployment_curve`, `cover_magnitude`, `cumulative_full_flat`,
      `provenance`, `regional_ceiling` and `copies` (ceiling ÷ brick, floored);
      file-level `baseline`, `intensity_scalar_2050`, `units`. For BUILD (T6 is
      non-linear) also store deltas at deployment 0.25 / 0.5 / 0.75. A JSON schema beside it;
      `just export-tapes` regenerates byte-identically. *Done when:* all nine tapes export.
- [x] **T10 Docs.** `assumptions.md`: the 2011 → 2050 intensity scalar (0.6 working, source
      to cite) and the Beta Day simplifications; `game_mechanics.md`: the table shape;
      close the "GitHub issues for stubs" item above while there.

---

## Modelling decisions

Each of these changes a number the game shows. Sources and working numbers are in
`docs/design/red_carbon_contract.md`. Decided items stay here, struck, so the reasoning
trail survives.

### Decided

- [x] ~~**REDUCE rebound, factor of two.**~~ **Decided 2026-09-16 (Nathan): REDUCE reduces
      total spend (GDP) with no rebound, at least for now.** RE2 stands; the 2026-08-06
      "halved for re-spending rebound" sizing is withdrawn. This is a structural feature of
      the wings: BUILD moves money, SWAP keeps it, REDUCE removes it. *Owed on the game
      side:* a decisions-log entry, and re-sizing the REDUCE covers that still carry the
      halving (Make Stuff Last, Remote Work). Use Less Stuff was already corrected to 0.5%.
- [x] ~~**2050 baseline: which SSP.**~~ **Decided 2026-09-16: SSP2. Named as CMIP7 *Medium*
      2026-11-13** (SSP2's people and economy, climate policy held at 2025; rationale in
      `design/assumptions.md`, change recorded in plan 03 § Decided). How to get there from
      2011 is still a to-do (see Sequencing step 6). Precedents: Cap et al. 2024 (SSP1 on
      EXIOBASE 3.8.2), Wiebe et al. 2018 (IEA ETP to 2030, code on Zenodo).
- [x] ~~**Construction-sector footprint multiplier.**~~ **Resolved to a to-do 2026-09-16.**
      Not an assumption once the model runs: it is the footprint intensity of the products
      the capex is injected into, weighted by the split. Adopt Wood/Wiebe 2018 SI Table SI1
      shares per technology (nuclear: 42% machinery, 40% construction, 9% electrical
      machinery, 9% other business services), run for Region 3, read off the number.
      Refine later with per-region splits and explicit steel/cement content.

### Emissions accounting — which rows to read, and the two traps

**Verified against the real 2011 pxp tables, 2026-09-18.** Recorded here because it is the
kind of thing that is invisible until a number is wrong by a factor of a million.

**The rule: read one pre-characterised row. Never sum rows.** EXIOBASE's `impacts` extension
is not a set of disjoint stressors — it contains the same emissions several times over, in
different characterisations and at different levels of aggregation:

- `Carbon dioxide (CO2) IPCC categories 1 to 4 and 6 to 7 (excl LULUCF)` and
  `Carbon dioxide (CO2) CO2EQ IPCC categories ...` are **the same number** (CO2's GWP is 1).
- `Carbon dioxide (CO2) Fuel combustion and cement` and `Carbon dioxide (CO2) Fuel combustion`
  are **nested subsets** of it.
- There are at least six GHG GWP variants — CML 2001 baseline, CML 1999 baseline, GWP20,
  GWP500, and net GWP100 min/max — which are the same emissions re-characterised.

So anything of the form "sum every row whose label contains CO2" multiply-counts. The rows to
use, both already pre-aggregated:

| Quantity | Extension | Row | Unit |
|---|---|---|---|
| All-GHG | `impacts` | `GHG emissions (GWP100) \| Problem oriented approach: baseline (CML, 2001) \| GWP100 (IPCC, 2007)` | **kg CO2 eq.** |
| CO2 only | `impacts` | `Carbon dioxide (CO2) IPCC categories 1 to 4 and 6 to 7 (excl land use, land use change and forestry)` | **Gg** |

⚠ **Trap 1 — the units differ by 10⁶.** The GHG row is in **kg CO2 eq**; the CO2 row is in
**Gg** (10⁶ kg). Adding a CO2 field by copying the GHG read path gives an answer a million
times out, and at these magnitudes that can still look superficially plausible. Read
`impacts/unit.txt` per row rather than assuming.

⚠ **Trap 2 — `F_Y` is not optional.** Industry emissions (`F`) are 39.4 Gt CO2e; direct
household emissions (`F_Y`) are another 5.1. The world total only reconciles with both.

**Reconciliation, world 2011, F + F_Y:**

| | Value | Cross-check |
|---|---|---|
| All-GHG | **44.5 Gt CO2e** | matches `examples/03_first_reduce_number.ipynb` |
| CO2 only | **32.5 Gt CO2** | real-world 2011 fossil + cement is ~34 Gt |
| CO2 share of CO2e | **73%** | — |

The CO2 share is global; it will differ by region and by tape, which is the argument for
carrying both fields per tape in the export rather than applying one global fraction.

**Two assumptions this bakes in, for `assumptions.md`:** the totals **exclude LULUCF** (it is
in the row name), and the GWPs are **IPCC 2007 (AR4)** via CML 2001, not AR5 or AR6. Both are
defensible and neither is the current convention, so both should be stated once rather than
discovered later.

**Known oddity, not ours:** pymrio issue #72 reports surprising GHG intensities in EXIOBASE 3
for solar photovoltaic and geothermal electricity. Both are Beta Day tape technologies, so
check those two sectors' coefficients explicitly at T5/T6 before trusting a BUILD result.

### Open

- [ ] **Split EXIOBASE's rest-of-world blocks across game regions instead of assigning each
      one whole.** EXIOBASE 3.8.2 resolves 44 countries plus five residual blocks — `WA`
      (rest of Asia-Pacific), `WL`, `WE`, `WF`, `WM` — and `region_mapping.csv` currently
      assigns each block entire to one game region. Four of those are roughly honest: `WE`
      to Europe, `WL` to Latin America, `WF` and `WM` to Africa and Middle East.

      **`WA` is not.** It is the most heterogeneous block and it currently lands wholesale in
      region 7, "South East Asia and Pacific Ocean". That puts **Kazakhstan and the other
      Central Asian states in South East Asia**, and the Caucasus with them. Region 3 is named
      "Europe and Central Asia" and contains **no Central Asian country at all** — it is EU27
      plus GB, NO, RU, CH, TR and `WE`. Two visible consequences so far: the region's name
      misdescribes it, and `eca_geothermal`'s ceiling basis cites "the Caucasus" as part of a
      resource that sits outside the region it is being counted for.

      The established fix is to disaggregate each residual block across the game regions its
      constituent countries belong to, weighted by an allocator — population, GDP or a
      published country-level disaggregation — rather than assigning it whole. Done properly
      this also fixes the geothermal basis and any other ceiling reasoned from geography.

      *Before building it, measure it.* Report each residual block's share of world output,
      final demand and GHG, and `WA`'s share of region 7 specifically. If `WA` is a few per
      cent the current assignment is a documented simplification and the region name is the
      only thing that needs fixing; if it is large, the allocator is real work and belongs in
      the same sequencing slot as the baseline walk, because both re-base every tape. **Do not
      change the mapping before the measurement** — a re-split moves every regional result.

- [x] ~~**Direct household emissions under a REDUCE.**~~ Done 2026-09-21. pymrio recomputes `F_Y` from `S_Y`,
      which is normalised per final-demand *column* total, so cutting one product's demand
      scales a region's direct household emissions (fuel burnt in cars and boilers) by the
      change in total household spend, not by the change in that product. Right for a
      broad basket, wrong for a vehicle-fuel or gas tape, where `F_Y` should track the fuel
      row. The action now scales only a named share of `F_Y` by the fuel product's own
      change; the remaining direct emissions stay fixed.
      **Confirmed in scope 2026-09-18 (Nathan): do it in T3, not later.** Two Beta Day
      tapes are exactly this case — the remote-work tape cuts vehicle fuel and the gas tape
      cuts household gas — so the broad-basket approximation is wrong for both, and `F_Y` is
      11% of the world total (5.1 of 44.5 Gt CO2e), not a rounding error. The first MVP used
      `Energy Carrier Net TROA / Total` for road and the tape's gross physical heating anchor
      for gas. Road has since been replaced by the reproducible fuel-factor derivation below;
      gas remains provisional.
- [x] ~~**Carry CO2 as well as CO2e through to the export.**~~ Done 2026-09-21. The game converts cumulative
      emissions to a 2100 temperature reading, and that conversion (the transient climate
      response to cumulative emissions) is defined on **CO2 alone** — CO2e hides the
      difference between a permanent gas and a decade-lived one, so two tapes with equal
      CO2e can have unequal consequences for 2100. Cheap to fix, because EXIOBASE already
      publishes both as pre-characterised rows in the `impacts` extension. See **Emissions
      accounting** below for the row names and the unit trap. Decided in scope 2026-09-18;
      do it in T9 so the export schema is right first time.

- [ ] **GDP impact attribution.** `gdp_impact` books the world total of final demand
      removed. A Region 3 cut in imported goods also lowers value added abroad; per-region
      attribution needs the `Value Added` factor input through the Leontief solve
      (`D_pba` of value added by region). Do it when the game shows GDP per region.

- [x] ~~**BUILD capex (a): is capital endogenous?**~~ **Decided 2026-09-16 (Nathan):
      endogenise capital from the start, as a `build_baseline` step.** Method: Södersten,
      Wood & Hertwich 2018: move the depreciation-based capital-goods flow from the GFCF
      column into the coefficient matrix, leaving net expansion in Y. Why now: it is a
      one-time baseline operation, and it makes every consumer-demand tape (SWAP, REDUCE)
      carry its capital consequences automatically (less computer demand → less factory
      capital; more electricity → more grid and generation capital), and it captures
      renewables' in-window replacement cycles without special-casing. Construction stays
      a normal product; it just also appears as an input of every capital-using sector.
      *Consequences:* the BUILD hump still needs an explicit GFCF injection during the
      build years because endogenised capital is proportional to output and a plant under
      construction produces nothing; the operating-years capital charge then overcounts a
      long-lived new plant a little (roughly the hump spread over 40 years, small against
      displacement, consistent with the baseline's treatment of every other plant).
      **MVP decision 2026-09-21: keep that steady-state charge.** The cached `A` matrix does
      not retain the capital component separately, so an exact net-out is unavailable and
      a guessed one would treat new plants unlike the baseline. Revisit only with stored
      capital coefficients or a cohort model. The REDUCE "non-capital Y" basket excludes
      only the remaining net-investment column. *Checks before building:*
      - [x] ~~Confirm the published capital-flow matrices exist at this repo's resolution.~~
            Confirmed 2026-09-16: Zenodo record 7073276 (Wood & Södersten) has pxp and ixi
            files for 1995–2020, CC-BY-4.0; the file is `Kbar_exio_v3_8_2_2011_cfc_pxp.mat`
            (flow form, MEUR; coefficient form is Kbar · x̂⁻¹). Reading `.mat` needs scipy
            (add as a dependency when implementing `load_capital_use`).
      - [x] ~~Implement `load_capital_use` and `endogenise_capital`.~~ Done 2026-09-17.
            On the real 2011 pxp table Kbar totals 8.90 T EUR against 13.04 T EUR of
            GFCF (68%). After subtraction, 6,363 of 480,200 GFCF cells go negative,
            summing to −2.25 T EUR: net investment is negative wherever a region's
            industries consumed more of a capital good (from a given supplier region)
            than the region's GFCF column bought from that supplier. Left as it falls
            for now, so the accounting identity holds.
      - [x] ~~Decide what to do with negative net-investment cells.~~ **Decided
            2026-09-18 (Nathan): keep them**, as Södersten et al. do — net investment is a
            residual and the accounting identity holds. Still run the diagnostic inside T1
            (how much of the −2.25 T is supplier-region trade mismatch versus genuine
            same-region disinvestment) and record it; revisit only if it is mostly the
            latter, which would mean the subtraction is saying something about capital
            stocks rather than about trade.
      - [x] ~~Diagnostic, run in T1 2026-09-19.~~ **It is mostly the latter, and the
            decision still holds — for a different reason than the one it was made on.**
            At EXIOBASE's own 49 regions, of the −2.25 T EUR across 6,363 cells:

            | | Cells | Value |
            |---|---|---|
            | same-country (genuine disinvestment) | 361 | **−2.03 T EUR (90%)** |
            | cross-country (trade mismatch) | 6,002 | −0.22 T EUR (10%) |

            So trade mismatch is almost all of the *cells* and almost none of the *value*.
            The value is concentrated: the US alone is −1.00 T (44% of the total) and
            *Construction work (45)* is the largest cell in nearly every affected country
            (US −704 bn, BR −103 bn, RU −90 bn, MX −82 bn, DE −63 bn).

            That pattern is not an artefact — it is 2011. Consumption of fixed capital on
            structures is large and steady because it depreciates a stock accumulated over
            decades, while gross investment in construction collapsed after 2008 and had
            not recovered by 2011. A negative net investment in US structures in 2011 is
            the table correctly reporting that the US was running its building stock down
            that year. Keeping it is right: clipping it would invent investment that did
            not happen, and the identity would break.

            **What it does mean** is that the 2011 basis is a construction trough, and two
            things downstream touch exactly that cell. (a) The baseline walk (5b) is where a
            trough year should be normalised, if it is going to be — worth an explicit
            decision there rather than inheriting 2011 silently. (b) T5 injects BUILD capex
            into *Construction work (45)*, whose baseline net investment is negative in the
            anchor year; the injection is a delta against baseline so the arithmetic is
            unaffected, but the J-curve story is told against an unusually depressed base.
            Neither blocks sprint 2.

            *Caveat on method:* the diagnostic in `jobs/build_baseline.py` runs on the
            aggregated world, where "same region" means same *game* region and so counts
            DE→FR as domestic. It reported 96% same-region against the true 90%, close
            enough to be a usable smoke test but not the number to quote. The 49-region
            figures above come from the unaggregated table (the GFCF subtraction alone —
            no Leontief inversion needed, so it is a cheap check to repeat).
      - [ ] Carry the capital coefficients through the 2011 → 2050 extrapolation
            consistently.
      - [ ] Runtime: the full-system integration test (parse, invert, endogenise,
            re-invert 9800 × 9800) takes ~19 min and 2.9 GB peak on an 8 GB laptop.
            Fine for a one-off baseline build; cache the result, never run per tape.
- [x] ~~**BUILD capex (b): where does the money come from?**~~ **Decided 2026-09-18
      (Nathan): injection.** New money, GDP rises, strongest J-curve; matches BU1 and Wiebe
      et al. 2018. The construction phase is a GFCF injection into construction (45),
      machinery n.e.c. (29), electrical machinery (31) and other business services (74) on
      the Wood/Södersten SI1 split; the operating phase is a separate A-matrix mix change
      (T6). The alternative considered was reallocation within the remaining GFCF column
      (GDP-neutral, crowds out other investment, softens the hump). **Keep the reallocation
      flag on `rebalance_economy` exposed but off**, so the cross-check stays cheap.
- [ ] **BUILD phase two: post-build technology mix.** The genuinely hard half of BUILD:
      after the build years, change the electricity sector's coefficient column (more
      nuclear/geothermal product, less coal/gas) with column rescaling to one, and rescale
      the matching stressor entries. Wiebe et al. 2018 §3.3 is the recipe. Needs a
      deployment curve (S-curve) over the remaining years.
- [x] **Grid tape design (Delta) — decided and implemented 2026-09-21.** Lower losses and
      demand response are coefficient changes; distributed solar and curtailment are out of
      scope. See T7 above and `docs/design/assumptions.md` for the operational definition.
- [ ] **Region 3 consumption footprint.** The game's ~7 Gt CO₂e/yr is built up from an EU
      anchor. First number the engine should return; every REDUCE sizing hangs off it.
      *2011 table, 2026-09-17:* 9.2 Gt CO₂e/yr consumption-based, with Russia and Turkey
      inside the region (world 44.5 Gt). The 2050 figure waits on the baseline.
- [ ] **Per-region brick calibration** (one reactor's abatement on that region's
      grid), and later a global-grid-average anchor.
- [ ] **Rebalancing weighting scheme.** *Rung 2 built 2026-11-12:* `rebalance_economy`
      takes per-product weights, and the tape export passes income elasticities (Bjelle et
      al. 2021) for SWAP. Effect on the 2011 table: EV −2.2% abatement, gas ban +0.2%.
      Rationale in `design/assumptions.md` § "Where the money goes". Still open:
      - **Sufficiency-targeted weighting** (rung 3): not built.
      - **Direct rebound.** Cheaper warmth or travel inviting more of it. Needs own-price
        elasticities; Bjelle et al.'s supplement publishes them by region and category.
      - **BUILD.** Reallocation from investment stays flat. A household-funded build
        (`reallocate_from = "households"`) exists and is elasticity-weighted, but whether
        any tape should use it is a game decision.
      - **Re-export.** The table shipped to the game was last exported with the flat rule.
      REDUCE does not rebalance (decided above).
- [ ] **Spending-mix step: saturation, and household fuel.** The walk's step 2
      (`engine/spending.py`) holds income elasticities at 2011 values, which will not do
      for 2050–2100: pick the reference-region method (Chen et al. 2022) or Bjelle et al.'s
      full demand system. And household direct emissions should follow fuel spending, as
      in Cap et al. 2024, instead of total spending.
- [ ] **`eca_buy_less` basket.** Recommended Basket A (goods and leisure, protected list:
      housing, food, household energy, vehicle fuel). Decide whether government and NPISH
      demand are spared.
- [ ] **Lifetime extension apportionment `k`** per durable product group: split the effect
      between a volume fall in `y` and an intensity fall in `S`. Never both.
- [ ] **Tape sizing figures — firm up the external numbers.** Three numbers in
      `data/tech_choices/options.toml` come from outside the IO table and convert a tape's
      real-world cover into a fraction of a product basket. They are sourced and stated,
      but they are order-of-magnitude and each is the largest single uncertainty in its
      tape's `max_reducible_fraction`:
      - **Commuting's share of household car distance, ~30%** (Eurostat passenger mobility
        gives 27% in Germany to 47% in Croatia, of *daily* distance). Wanted: a share of
        *annual* vehicle-km, for Region 3 rather than the EU, and ideally by fuel spend
        rather than distance, since EXIOBASE's basket is money.
      - **Teleworkable share of the Region 3 workforce, ~35%** (Dingel & Neiman 2020 and
        Sostero et al. 2020 both give 37% for the US and the EU; shaded down for the
        region's middle-income economies). Wanted: the non-EU parts of Region 3 sized
        properly rather than by judgement.
      - **Do teleworkable workers commute by car at the regional average?** Assumed yes.
        Unlikely to be exactly true in either direction — office work is more urban, where
        car mode share is lower, but office commutes are longer. A mode-share-by-occupation
        source would settle it.
      Only `eca_remote_work_commuters` depends on these today. `eca_buy_less` and
      `eca_extended_product_lifetimes` derive their fractions from their own stated
      ceilings and need no external figure. Full citations in `docs/references.md`.
- [x] ~~**The 2011 → 2026 → 2050 walk, replacing the intensity scalars.**~~ Done 2026-12-23 (issue #17;
      [`plans/03-baseline-walk.md`](plans/03-baseline-walk.md), task 14). Every tape is solved on the
      walked worlds of the opening year, 2060 and 2100. `engine/intensity.py` and its two factors (0.73 to
      2026, 0.60 to 2050) are deleted. What changed and which way each choice leans is in
      [`assumptions.md`](design/assumptions.md#the-tapes-are-solved-on-the-walked-world).
- [x] ~~**A build must replace power kilowatt-hour for kilowatt-hour.**~~ Done 2026-12-23 (plan 03, task 36). Ten reactors (95 TWh)
      replaced 33 TWh in 2050 and now replace 95. What a TWh replaces as the grid changes is plan 04, task 14.
- [ ] **Methane and nitrous oxide grow with the economy.** Their rates per unit of output are held at 2011, so the
      world's other gases reach 54 Gt CO₂e in 2100, more than its CO₂. They are 45% of what Buy Less and Extended
      Lifetimes abate and 4% of what nuclear does. On CO₂ alone, those two covers would be worth 0.6 of the nuclear
      cover. Step 10 of the walk (plan 03, task 21), and it bears on whether the brick is CO₂ or CO₂e.
- [ ] **Cars and trucks share one road factor.** The walk moves a region's road CO₂ as a whole, so households keep more petrol
      than their cars would burn (70% of Region 3's are electric by 2050). The electric-vehicle and remote-work tapes lean
      high. *Done when:* households' road fuel follows cars and industry's follows trucks. The same change would let the 320 M-car
      ceiling count the cars still on fuel.
- [x] ~~**Weighted baskets.**~~ Done 2026-09-21. `scale_final_demand_per_product` is the
      general form and the flat one delegates to it; `apply_reduce` gained `weights` and
      `direct_emissions_driver`. The lifetimes tape runs on eight products at `N/(life+N)`
      with N = 4, and remote work widened to four products with Motor Gasoline driving `F_Y`.
      Linearity in the headline fraction holds with uneven weights and is tested. Follow-up
      completed the non-linear endpoint on 2026-09-21: mean lives are explicit concordance
      data and the +1-year cover is solved independently at 3.352 bricks, not obtained by
      dividing the four-year ceiling by four.
- [ ] **Fuel-resolved direct-household (`F_Y`) shares: road and gas done, one gap left.** Road: Region 3 household `Energy
      Carrier Net TROA` sets activity, EXIOBASE petrol/diesel purchases set the interpolation
      between IPCC 2006 fuel factors, and the result is 53.65% of direct household CO₂e and
      54.23% of direct CO₂. Gas (2026-12-23): 29.4% and 30.4%, from Eurostat's household energy by use.
      `jobs/derive_direct_emissions.py` reproduces both. *Still open:* a residential gas balance for Russia, Belarus and Central
      Asia, which the survey leaves out, before promoting Ban Gas from provisional.
- [ ] **Trace geothermal's 211 g CO2e/kWh coefficient.** *(migrated from the tape-completion
      plan 2026-09-22, where it was Milestone D1 — it lived nowhere else.)* EXIOBASE reports
      roughly 211 g CO2e/kWh lifecycle for Region 3 geothermal, far above the technology
      literature and above the 44 g/kWh the same table gives nuclear. pymrio issue #72 flags
      surprising values for this sector and for solar PV, so it may be a known allocation
      problem rather than a regional composition effect.

      Trace it through the unaggregated countries and stressor inputs and determine whether it
      is composition, a known EXIOBASE allocation issue, or a label/unit problem. Compare
      against cited lifecycle literature **without overwriting the database coefficient** —
      the engine reports what the table says and marks it provisional. Promote `eca_geothermal`
      to `ready` only if the value is explained; otherwise keep the table result and the
      limitation.

- [ ] **Report EV rebound as a sensitivity rather than selecting one weighting.**
      *(migrated from the tape-completion plan 2026-09-22, where it was Milestone C4 — it
      lived nowhere else.)* `eca_electric_vehicle_transition` is a SWAP, so freed motoring
      money re-spends under a closed budget, and where it re-spends changes the answer. The
      tape currently uses flat proportional re-spend.

      Run and export **both** flat proportional re-spend and the documented income-elasticity
      weighting, as a named sensitivity pair. **Do not silently select the one that makes EV
      beneficial** — its sign has already moved once on an input change, and a tape whose sign
      depends on the rebound assumption should say so in the export rather than pick. Pairs
      with the baseline walk (issue #17, done 2026-12-23): this is what is left before EV can leave `provisional`.

- [ ] **Mean product lifetimes, against Vita et al. 2019.** The weights in
      `appliances_and_devices` are `N / (mean life + N)`, and the mean lives behind them
      (~4 yr devices and clothing, ~7 medical/precision, ~11 white goods, ~12 furniture) are
      order-of-magnitude figures, not sourced. They are the largest uncertainty in the tape
      and it is now the second-largest REDUCE tape, so they matter more than they did. Vita
      et al. 2019 is already in `docs/references.md`.
- [ ] **Is four extra years the right lifetimes ceiling?** The ceiling is expressed in years
      rather than as a demand fraction, which is right — the fraction differs per product. But
      N = 4 is a judgement about where repair stops paying, not a measurement, and it sets the
      tape's whole magnitude. The cover (+1 year) and the ceiling (+4) are also related
      non-linearly, so the linear deployment curve understates partial rollouts slightly; the
      endpoints are exact.
- [ ] **Remote work's ceiling wants re-checking.** *Its cover was re-sized 2026-12-23: 39 million commuter-days a week is one brick, with
      18 copies.* What is left is the ceiling. As written in September: the engine says 3
      copies where the game sized ~9. The difference is the teleworkable share: a sourced
      ~35% of workers times commuting's ~30% of household car distance gives an 11% ceiling
      on the basket, where the earlier working figure was 28%. Either the cover moves (the
      normal handshake) or the commuting-share figure is wrong — see the tape sizing figures
      item above, which is the same uncertainty seen from the other end.
- [ ] **Region 3 population and workforce.** Several ceilings scale per head (nuclear off
      France's build rate, remote work off the teleworkable share) and both figures are
      currently order-of-magnitude guesses: ~900 M people, ~300-400 M workers. Derive them
      from the region concordance's country list against a public population series, and
      record them once where the ceilings can cite them.
- [ ] **Nuclear ceiling: forging capacity, not population.** The France-scaled ceiling
      (~650 reactors over a ten-year mobilisation, ~19 kWh/d/person) scales a build rate by
      population, which ignores the constraint the literature actually names: heavy forging
      capacity for reactor pressure vessels is concentrated in a handful of plants worldwide.
      Population scaling is fine while the tape is effectively ungated at cohort size, but if
      the ceiling ever needs to bind, forging is where to look. See
      `docs/design/tape_records.md` §3.
- [ ] **Basic → purchaser prices from the real matrices.** `engine/prices.py` uses a universal
      1.20 markup where EXIOBASE carries TT (taxes and subsidies on products) and TTM (trade
      and transport margins) sector by sector. Energy products are taxed far more heavily than
      1.20 and services far less, so a fuel tape's spend figure is the least reliable monetary
      number the engine produces. See `docs/design/units_and_currency.md` §2.
- [ ] **Size covers on the real deployment curve, not the flat one.** Covers are sized on
      `cumulative_full_flat` but scored on the curves the game draws, and the gap is not
      wing-neutral: a REDUCE tape delivers 0.91 of its flat figure, a 10-year BUILD 0.77, a
      20-year BUILD 0.57. **A BUILD tape therefore delivers ~16% less than a REDUCE tape sized
      to the same flat brick**, before construction emissions add another 2–3%. That is a
      systematic bias that makes building look better on paper than it plays, and its danger
      is invisibility: if it surfaces in playtesting as "BUILD feels weak", the tempting fix
      is a thumb on a ceiling, which would treat a sizing artefact as a physical finding.
      Keep the flat figure as a wing-neutral comparison and label it as that.
      *Done when:* the export carries a curve-corrected cumulative alongside the flat one.
- [x] ~~**Decide whether the brick is CO₂ or CO₂e.**~~ Decided 2026-12-23 (Nathan): CO₂e. The export carries CO₂ beside it. The
      argument, for the record: the anchor is denominated in CO₂e; the
      game's temperature reading uses TCRE, which is defined on CO₂ alone. Measured per tape,
      CO₂ is 88.0% of CO₂e for remote work, 80.8% for buy-less and 79.6% for lifetimes — so
      **two tapes worth the same CO₂e brick differ by about a tenth in their effect on 2100
      temperature.** A fuel tape is nearly pure CO₂; a manufactured-goods tape carries more
      methane and nitrous oxide from its supply chains. Carrying both figures is already
      decided, so the data will be there; what is missing is a statement of which one the
      anchor *is*. Either is defensible — a warming anchor is more honest about what the game
      measures, a CO₂e anchor is more honest about what a tape removes.
- [x] ~~**Separate the brick reading from `copies`.**~~ Completed 2026-09-21.
      `cumulative_at_cover_co2e_t`, `bricks_at_cover`, `regional_ceiling_scale` and
      `cover_basis` now travel separately from full-ceiling `copies`. Non-linear lifetime
      cover and ceiling are solved independently. The file-level `brick_co2e_t` records the
      actual 0.555 Gt peg so the exported formula no longer describes it as a round 1 Gt.
- [ ] **Check world vs regional deltas when T6 lands.** Deltas are world totals. For a
      consumption-based REDUCE tape on Region 3 the two coincide almost exactly. For a BUILD
      tape that changes Region 3's electricity recipe they may not, because output shifts
      across borders — worth measuring rather than assuming the REDUCE result carries over.
- [ ] **Region 3's power sector is split between two products in the 2011 table.** Found
      2026-11-11 by the electricity hindcast (plan 03, Milestone A). In *Europe and Central
      Asia* the table's twelve electricity products supply 3,337 TWh and emit 914 Mt CO₂,
      against 5,074 TWh observed for the same countries in 2011 (Ember). The difference sits
      in *Steam and hot water supply services*: 779 Mt CO₂ and 1,834 TWh of energy supplied,
      the region's largest single CO₂ source. Combined heat-and-power plants, common in
      Russia and eastern and northern Europe, are booked there. In *USA and Canada* the same
      product is 104 Mt and the electricity products match observed generation within 3%.
      Two consequences to work through:
      - **The walk.** Observed generation shares include heat-and-power plants' electricity,
        so walking only the electricity products leaves the steam product's coal and gas
        untouched. Decide whether steam and hot water is walked with electricity or under
        the heating step.
      - **BUILD tapes in Region 3.** As the records stand, a built reactor displaces
        purchases of *Electricity by coal / gas / petroleum*, so the fossil generation it can
        reach is smaller in the table than on the real grid. Which products a tape displaces
        is a design choice, not a limit: `apply_build_operation` already takes the list as
        `fossil_sectors`. Decided in principle 2026-11-11 (Nathan): tapes get designed
        concordances and mixes. To do: measure how much of the region's fossil power the
        current list reaches, then set the list per tape, with the heat-and-power share of
        the steam product as the candidate addition.
      *Confirmed 2026-11-13* on the 49-region table. The table's electricity products show
      36% of Russia's observed 2011 generation, 8% of Poland's, 48% of the Netherlands',
      61% of Germany's and 65% of Italy's; seventeen of the 49 regions are under 70%.
      Russia's steam product emits 437 Mt and Poland's 121 Mt, against 21 and 9 Mt for
      their electricity products. Its largest buyers are the electricity distribution and
      transmission services, which is where the generation goes. China's steam product
      (381 Mt) is district heat: its electricity products match observed generation.
      *The walk half is resolved* by moving each source by its observed change
      (`assumptions.md`, "The baseline walk: electricity"). *Still open:* the steam
      product itself is not walked, so heat-and-power emissions follow GDP. In the sector
      hindcast, power and heat in Europe and Central Asia falls 8% from 2011 to 2024
      against about a third observed. Candidate: move the steam product's fuel use by the
      region's observed change in fossil generation.
- [x] ~~**Does a built TWh displace a fossil TWh?**~~ Raised 2026-11-11, decided and done 2026-12-23: it does, one for one, each at its
      own price from the same table (`design/assumptions.md`, *BUILD: operation replaces fossil electricity coefficients*). Measured first:
      ten reactors replaced 33 TWh of the 95 they make.
- [ ] **Diet tapes: the wing decides the number.** A plant-based diet costs a household less
      than the one it replaces, so what happens to the saved money dominates the result. Vita
      et al. 2019 (supplement), modelling European diets on EXIOBASE, find that re-spending
      the savings offsets roughly 65% of a vegan diet's food-related GHG reduction, leaving
      about a 4.9% cut in the carbon footprint. Under this engine's rules that is exactly the
      difference between the wings: as a SWAP the money stays and the rebound is in, as a
      REDUCE it leaves and the full cut is booked. Decide the wing of each food tape
      (vegetarian, vegan, food waste, eating less) on what the intervention *is*, and show the
      other reading as a named sensitivity rather than choosing the larger number. Two further
      notes: the CO₂ row excludes land-use change, so a diet tape reads lower here than in
      food-systems studies (Springmann et al. 2018; Poore & Nemecek 2018); and a food-waste
      tape has a published ceiling to cite — Springmann et al. treat a 75% cut as close to the
      maximum avoidable. Needs the food step of the baseline walk
      ([`plans/03-baseline-walk.md`](plans/03-baseline-walk.md)) before it has a 2050 base.
- [ ] **Tape interactions — start with the ones that share a constraint.** Ceilings are
      currently stated independently and are not all additive: nuclear and fusion compete for
      the same heavy forging capacity, and electrifying cars and banning gas boilers land
      their new demand on the same grid. A stack that adds every ceiling is an upper bound on
      an upper bound.
      This may be cheaper to model than it looks. The full version — re-solving a world with
      several shocks applied together — is the queue/worker design and is far off. But the
      **pairwise** version is close: a table of `(tape A played) → (tape B's ceiling or delta
      reduced by X)`, applied by whoever assembles the score. Most pairs are independent and
      need no entry; the interesting ones are few and nameable.
      *Worth deciding first:* whether an interaction reduces the other tape's **ceiling** (you
      cannot build both) or its **delta** (you can, but the second one abates less because the
      first already cleaned the grid). Those are different claims and probably both occur —
      forging capacity is the first kind, a decarbonised grid the second.
      *Start by writing the assumption down*, even with no numbers: which pairs interact, in
      which direction, and roughly how strongly. That is useful before it is implemented, and
      it is what stops the export's independence being mistaken for a finding.
- [ ] **Multiple simultaneous tapes.** MVP scores one tape vs baseline. When does the
      engine score against baseline plus the day's other tapes?
- [ ] **Net-zero threshold and scope** if the game ever displays "reached net zero":
      regional or global, and how close counts.

---

## The baseline walk: what it leaves out

*Moved here on 2026-12-23 when [plan 03](plans/03-baseline-walk.md) closed, in the order its evidence suggests. Electricity supply is not
here: it is [plan 04](plans/04-power-pathways.md). Task numbers are plan 03's; its [research file](plans/03-research.md) has what each R number found.*

- [ ] **Home heating in Russia and Central Asia.** Eurostat's survey leaves them out, and they heat with more gas, so the gas ban leans low.
      *Done when:* an open source of household fuel use covers them.
- [ ] **Methane and nitrous oxide after 2011** (task 21). The entry is under *Modelling decisions*. No effect on CO₂. It decides how every tape
      compares in CO₂e, which is what a brick is measured in, and any temperature the game states. The US EPA's projections are the open source to start from (R19).
- [ ] **How the game states its temperature.** The walk gives about 2.5 °C on CO₂ alone. The published 2.8 to 2.9 °C for this kind of world
      includes methane, lost aerosol cooling and a more sensitive climate. For Nathan, once methane is in.
- [ ] **Central Asia's own emissions** (task 33). The rest-of-Asia block is split at one rate of emissions per euro, so the Caucasus and Central Asia get
      0.20 Gt in 2011 against 0.52 on record. That hides about 0.4 Gt of Europe and Central Asia's excess, in the region the tapes are set in.
      *Done when:* the block's emissions are split by the CEDS record, sector by sector.
- [ ] **Europe and Central Asia's power** (task 13). It reads 20% under the record from 2011, which is the table's own booking. The region is inside its pass mark.
- [ ] **Steel by where it is used** (task 34). The rule reads steel where it is made, so a region that imports it looks like a slow builder.
      The table's trade shares could turn tonnes made into tonnes used. Leans low after 2050.
- [ ] **Food and diet** (task 22). About ±0.3 Gt in 2050. Diet tapes need it more than the baseline does (R21).
- [ ] **Growth by kind of demand** (task 4). China's investment share falls as its growth does. About 0.15 Gt in the hindcast, and steel and cement already carry most of it (R5, R6).
- [ ] **Poorer regions' budgets coming to look like rich ones** (task 16). Under 0.5 Gt in 2050 (R16).
- [ ] **Trade** (task 20). Who buys from whom stays as in 2011. Under 1% of world CO₂, and it moves CO₂ between regions (R22).
- [ ] **Seven regions or 49** (task 25, Q1). Inputs are kept by country, so 49 can be switched on. Published walks run at 49.
- [ ] **Who lives in a household** (tasks 23 and 30). Age is in the population file; household size has no source; town and country differ most in China.
- [ ] **Capital by kind** (task 24). Capital coefficients stored apart, and 2011's trough in construction.
- [ ] **A guide to using your own data for a step** (task 28), now that the steps have settled.
- [ ] **Licences nobody has read:** Global Energy Monitor's download form, the IPCC emission factor database, the Energy Institute's *Statistical Review*, and the
      US EIA's public-domain statement on shares it estimated from the IEA's balances. Each needs a person with a browser, only when a task wants the source.

---

## Parked ideas

- Community-authored scenario library living in this repo, with the game curating which
  scenario runs per region and day (game architecture fork F5, unsettled).
- Companion regions doc with the full EXIOBASE code table and cross-model mapping notes
  (IPCC, World Bank, IMAGE/REMIND). Requested by the game's REGIONS doc.
