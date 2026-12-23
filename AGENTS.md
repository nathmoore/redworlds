# AGENTS.md — Red Worlds

The working agreement for this repository. It is written for whoever is doing the work:
a human contributor, or an AI coding agent (Claude Code, Codex, Cursor, Copilot, Gemini,
or whatever comes next). Read it before writing or modifying anything.

There is no second source of truth. `CLAUDE.md` points here.

---

## What this project is

**Red Worlds** is the open-source Python engine behind **Red Carbon**, a web game about
decarbonisation. It is not the game. The game's front end lives in a separate private repo.

Red Worlds handles:

- **The baseline** — a one-off job builds a 2050 world from the 2011 EXIOBASE table
  (CMIP7 *Medium* scenario, capital endogenised) and caches it.
- **Player actions** — BUILD, SWAP, REDUCE: one tape's shock applied to that baseline.
- **Scoring** — annual delta against the baseline → deployment curve → cumulative CO₂
  over 2050–2100.
- **IO table maths** — pure functions on `pymrio.IOSystem` objects.

**The project has a point of view, and it is written down** in
`docs/design/the_conversation.md`: what conversation the game is for, what Red Worlds
contributes to it, and where the project sits between industry outlooks that assume
technology carries the change and academic work that tests that assumption. Read it before
choosing a central value or framing a technology's future. It shapes which questions the
model asks and which views sit side by side; it never licenses tuning the arithmetic (see
§ Modelling discipline, rule 1).

The game plays one tape at a time, and asks the engine one question: how much CO₂ does
this intervention abate, over fifty years, in this region. Because every player-facing
shock is linear in the outcome fraction, each tape is solved **once, offline**, and ships
to the game as a small JSON table. A live server with a job queue is future state — it is
designed in `docs/design/architecture.md` but nothing here builds toward it yet, and you
should not add plumbing that assumes it.

Decisions the game has made that bind this engine — the time window, the scoring metric,
the brick normalisation, per-wing rebound rules, the calling contract, the shape of the
precomputed table — live in **`docs/design/red_carbon_contract.md`**. Where it disagrees
with any other document in this repo, it wins. `docs/backlog.md` holds sequencing and the
open modelling questions; GitHub issues hold implementable units.

---

## Four ways to work here

Most arrivals are doing one of four things. Each has a different entry point.

**1. Answering questions about the model** — someone wants to understand what this
computes and whether to believe it. Start at `docs/design/assumptions.md` (the rationale
for every design choice, including the known limitations) and `docs/references.md` (full
citations). Do not answer from the README alone; it is deliberately a summary. If the
question is about what the game requires rather than what the model does, the contract is
the authority.

**2. Changing code** — read this file, then the module you are touching, then its test.
Tests run without any EXIOBASE download, so you can verify almost everything in seconds.
Keep to the code design principles below; they are what make this readable to the
economists and students who are a real part of the audience.

**3. Running the engine** — see *How to run it*. The one thing to know before you start:
the full EXIOBASE download is ~1.9 GB and building the baseline takes minutes, not
seconds. Check whether a cached world already exists before rebuilding one.

**4. Sizing an idea someone brings** — "how would this run as a tape, how far could it
go?" about an article, a technology or a proposal. Follow `docs/sizing-an-idea.md`: the
mechanism, whether the table can see it, its theoretical maximum in bricks, when the
technology could arrive, how wide the spread is, and what it leaves out, with every number
labelled as a run, a source or arithmetic. An answer is a reply, not a repo change.

---

## Repo structure

```
redworlds/
├── src/redworlds/
│   ├── actions/         ← one tape's shock: build.py, swap.py, reduce.py
│   ├── jobs/            ← reads data, calls engine: build_baseline.py, export_tape_table.py, opening_world.py, prepare_electricity.py, prepare_spending.py, prepare_sector_co2.py, technology_recipes.py, walk_baseline.py, electricity_use.py, electricity_demand.py, electricity_forward.py, country_need.py, fit_electricity_demand.py, fit_road_transport.py, road_transport.py, fit_buildings.py, buildings.py, fit_aviation_shipping.py, aviation_shipping.py, fit_other_fuel.py, other_fuel.py, fuel_supply.py, sector_groups.py, prepare_materials.py, fit_materials.py, materials.py, fit_intensity.py, hindcast_walk.py, hindcast_sectors.py, forward_electricity.py, capture_removal.py, scoreboard.py, sensitivity.py, …
│   ├── engine/          ← pure functions: io_tables.py, balancing.py, capital.py, scoring.py, economy.py, spending.py, electricity.py, need.py, plant_stock.py, materials.py, emission_rates.py, fuel_chain.py, technology.py, currency.py, prices.py, regions.py
│   ├── cli.py           ← thin typer entry point
│   └── config.py        ← loads config/config.toml
├── tests/               ← mirrors src/redworlds/; tests/fixtures/ holds test-world concordances
├── examples/            ← Jupyter notebooks for community users
├── data/
│   ├── concordances/    ← COMMITTED: sector, region, country and source mapping CSVs
│   ├── baseline/        ← COMMITTED: small driver tables for the baseline walk, derived from open data
│   ├── tech_choices/    ← COMMITTED: BUILD/SWAP/REDUCE options
│   ├── exiobase/        ← GITIGNORED: raw EXIOBASE and capital-matrix downloads (~1.9 GB)
│   ├── ceds/            ← GITIGNORED: raw CEDS CO2 by country and sector (the committed sector table is built from it)
│   ├── edgar/           ← GITIGNORED: EDGAR sector emissions; no longer read by any job (CO2 series is NC-ND)
│   ├── ember/           ← GITIGNORED: raw Ember electricity download
│   ├── gcp_cement/, usgs/, owid/ ← GITIGNORED: raw cement, steel, income and population downloads
│   ├── worlds/          ← GITIGNORED: cached baseline worlds as parquet (~117 MB each)
│   └── exports/         ← GITIGNORED: the tape table shipped to the game
├── config/
│   ├── config.example.toml   ← COMMITTED: template
│   └── config.toml           ← GITIGNORED: personal paths
└── docs/
    ├── walkthrough.md   ← how it all fits together, and progress; `just walkthrough` draws it
    ├── backlog.md       ← sequencing + open modelling decisions
    ├── references.md    ← full citations
    ├── ai-guide.md      ← working on this repo with an AI assistant
    ├── sizing-an-idea.md ← sizing an idea brought from outside, as a tape
    ├── plans/           ← numbered implementation plans; see "Plans are closable" below
    └── design/          ← red_carbon_contract.md, assumptions.md, architecture.md, game_mechanics.md, baseline_walk.md, how_we_predict_the_future.md
```

---

## How to run it

```bash
uv sync                    # install (uv is the package manager — not pip, not poetry)
just qa                    # format, lint, type-check, test — run before every commit
just test                  # tests only
just test -m integration   # add the tests that need real EXIOBASE data
just type-check            # ty, on its own
just baseline              # build and cache the 2011 worlds the walk starts from
just prepare-electricity   # rebuild data/baseline/ from the raw Ember download
just prepare-economy       # rebuild data/baseline/economy.csv from the raw World Bank downloads
just prepare-spending      # rebuild the income-elasticity table from the Bjelle et al. 2021 supplement
just hindcast-electricity  # baseline walk: electricity-only run against the cached world
just hindcast-walk         # baseline walk: every built step, against observed CO2
just hindcast-sectors      # baseline walk: where the remaining gap sits, by sector and region
just power-pathways        # what generates each region's electricity in each case, from the rule alone: a second
just walkthrough           # docs/walkthrough.md as a web page, in data/exports/
just prepare-sector-co2    # rebuild data/baseline/sector_co2.csv from the raw CEDS download
just prepare-materials     # rebuild the steel and cement record from the raw downloads
just fit-materials         # baseline walk: fit the steel and cement rule (then re-run fit-intensity)
just fit-electricity-demand  # baseline walk: fit electricity per person against income
just fit-road-transport    # baseline walk: fit road fuel per person against income
just fit-buildings         # baseline walk: fit fuel burnt in buildings per person against income
just fit-aviation-shipping # baseline walk: fit flying against income and freight against world GDP
just fit-other-fuel        # baseline walk: fit industry's fuel per person against income
just fit-intensity         # baseline walk: fit the crude intensity step on 2011-2019, test on 2023
just forward-electricity   # baseline walk: electricity forward at the three solar-and-wind ceilings
just walk-baseline         # baseline walk to 2100: the CO2 curve of three runs, seven cached snapshots
just export-tapes          # solve the tapes on the walked 2050 world; `just export-tapes 2040` for 2040
just scoreboard            # baseline walk: the curve beside CMIP7 Medium and the IEA (after walk-baseline)
just sensitivity           # baseline walk: what each named assumption is worth, low and high, one at a time
just ledger                # baseline walk: check every input table's shape; print steps and named assumptions
just technology-recipes    # print the wind and solar fleet recipes by region and year
just diagnose-intensities  # list region-product cells whose emission intensity looks unreliable
just docs-serve            # live docs at http://localhost:8000
just docs-build            # strict build; fails on broken links
```

**Tests need no data.** The default suite runs against `pymrio.load_test()`, pymrio's
built-in miniature IO world. That is deliberate: anyone can clone this repo and have a
green test run in under a minute.

**Everything else needs the download.** `just baseline`, the integration tests and the
notebooks all read real EXIOBASE. Get the two files as described in `data/README.md`
(EXIOBASE 3.8.2 `IOT_2011_pxp` from Zenodo record 5589597; the Wood & Södersten capital
use matrix from record 7073276), then copy `config/config.example.toml` to
`config/config.toml` and point it at them.

**Orders of magnitude, so you know what you are starting.** Parsing and inverting the
7-region aggregated table takes a few minutes and produces a cached world that reloads in
seconds; each subsequent demand-side shock is then seconds, not minutes. A full-resolution
9800 × 9800 solve is closer to twenty minutes and several GB of memory — do not reach for
one casually, and never inside a test.

---

## Three action types

| Action | What it does | Money | Matrix changed |
|--------|-------------|-------|----------------|
| **BUILD** | Capex injected during the build years; electricity mix shifts after completion | Moved — reallocated into investment | Y (GFCF), then A and S |
| **SWAP** | Shifts a share of one product's demand to a replacement | Kept — the re-spend is a deliberate rebound | Y (later Z) |
| **REDUCE** | Cuts demand for a basket; the economy shrinks in proportion | Removed — it leaves the model, no rebound | Y |

**BUILD moves money, SWAP keeps it, REDUCE removes it.** That one line is the whole
economic design. Capital is endogenised in the baseline (Södersten et al. 2018), so
consumer-demand tapes carry their capital consequences automatically.

Rationale for all three: `docs/design/assumptions.md`.

---

## Code standards

- **Python 3.12+** with type hints on every function signature.
- **Formatter and linter**: ruff, line length 120.
- **Type checker**: ty.
- **Tests**: pytest. Every new function gets a test.
- **Package manager**: uv (`uv sync`, `uv add <package>`).
- **Task runner**: just.

## Code design principles

1. **Pure functions in `engine/`** — no side effects. Pass in an IOSystem, get one back.
   Reading files and config belongs in `jobs/` and `config.py`.
2. **Classes only when state and behaviour genuinely coexist** — a Scenario or Portfolio
   object, say. For plain data, use a dataclass or a TypedDict.
3. **Small, single-responsibility functions** — if a function needs a long docstring to
   explain what it does, it probably does too much.
4. **Readable over clever** — this codebase is read by economists and students, not only
   by software engineers. Explicit names, simple logic, no point-free tricks.
5. **Follow pymrio conventions** — for anything pymrio supports natively (emissions
   extraction, matrix access, recalculation), use its API rather than reimplementing it.
   The pymrio docs are authoritative; check them before writing custom matrix operations.
6. **Leave TODOs with issue refs** — `# TODO: implement — see GitHub issue #N`. No
   orphan TODOs.
7. **EXIOBASE is the primary IO database, but not the only conceivable one** — engine
   functions target EXIOBASE 3.8.2 (pxp). Where code is genuinely EXIOBASE-specific
   (currency constants, region concordance, price markup), mark it `# EXIOBASE-specific`
   so a contributor extending to WIOD, Eora or GLORIA knows what to replace.

## Testing approach

- Default tests use `pymrio.load_test()` — fast, no external data, run in CI.
- Integration tests are marked `@pytest.mark.integration` and skipped by default. Run
  them with `just test -m integration` once `config/config.toml` exists.
- Tests mirror the `src/redworlds/` structure.
- Shared fixtures live in `tests/conftest.py`.

---

## Modelling discipline

This repo makes claims about the world, so a modelling change is not the same kind of
change as a refactor. Four rules:

1. **Do not tune the model to make the game work.** BUILD, SWAP and REDUCE must all be
   viable choices in the game, but that is the game designer's problem, solved on the
   game side. Never adjust model behaviour for balance reasons unless explicitly asked.
   An engine that flatters one wing is worth nothing to anybody.
2. **Simplify freely; document every simplification.** A simplification that makes the
   result more legible without making it misleading is usually right. It goes in
   `docs/design/assumptions.md` the moment it is made, not later.
3. **Cite inline, in short form.** Where a number or an assumption comes from a source,
   name it where it lives in the code or the commit body (`ECB 2011 annual average
   EUR/USD = 1.3917`). Full citations belong in `docs/references.md`.
4. **Open questions are open in writing.** `docs/backlog.md` holds the modelling
   decisions that still need thinking or a model run. When one is settled it graduates
   into `docs/design/assumptions.md`. There is no separate decisions log here — commit
   bodies carry the reasoning trail.
5. **Plans are closable, and a closed plan is not a to-do list.** `docs/plans/` holds
   numbered implementation plans — scaffolding for a bounded piece of work, not a record of
   what is outstanding. Each one opens with a **`Status:`** line, a **designer intent**, its
   **success criteria**, and any **added rigour** an assistant contributed. A closed plan also
   carries a blockquote saying its unticked boxes are history. **Read that header before
   acting on anything in the file.**

   **The intent is the authority, not the document's scope.** Closure is decided by whether
   the designer's intent is met, not by counting boxes — an assistant can always add another
   box, so a box count never terminates. Rigour an assistant adds is subordinate: it serves
   the intent, and when it stops serving it, it is dropped with a reason rather than carried.
   Say plainly and specifically when an intent is *not* met; do not defend a plan's scope
   against the person who set it. Do not try to finish a closed plan, and do not report its unticked
   boxes as open work; `docs/backlog.md` and GitHub issues are the only places that say what
   is actually outstanding.

   **An open plan is workings, and it is run as a task list.** It keeps the history of the
   thinking and is added to, not condensed. A plan too long to read in one go keeps that
   history in companion files beside it (`03-history.md` and the like), moved as written.
   Sessions take tasks from the top of its list; open questions carry a default and do not
   block. The conventions are in `docs/plans/README.md`.

   Closing a plan is three steps, in order: harvest its decisions into
   `docs/design/assumptions.md`, migrate its still-open questions into `docs/backlog.md` or
   an issue, then stamp the header and drop it from the `zensical.toml` nav. **Migrate
   before stamping** — an item that exists only inside a plan is lost the moment the plan
   closes. Closed plans stay where they are rather than moving to an archive directory,
   because these docs are published and moving a file breaks its URL.

6. **The walk's inputs and assumptions are on one page, and it is kept current.**
   `docs/design/how_we_predict_the_future.md` lists every step of the baseline walk that exists,
   what it reads, what it assumes and which way each assumption leans. Change a step, an
   input table or a default, and that page changes in the same commit.

7. **The whole engine is on one short page, and it is kept current too.** `docs/walkthrough.md` says how every part
   fits together, how deep each goes and how far the work has got. A change that alters what a part does, its level, what feeds it
   or what comes next, or that finishes a task, changes that page in the same commit. `just walkthrough` turns it into a
   web page, so the page is also where the picture is edited. A test checks that it can be read.

Stubs use `raise NotImplementedError`, and always come in threes: the stub, a
`# TODO: implement — see GitHub issue #N` (or a pointer to `docs/backlog.md` until the
issue exists), and a skipped test in the mirroring test file.

---

## Sources: cite everything, reproduce only what is open

The model rests on published work and says so. Three rules, which apply to a paper, a
report, a book or a dataset alike:

1. **Cite and acknowledge every source the thinking rests on.** Inline in short form where
   the number, method or argument is used; in full in `docs/references.md`. This covers
   ideas as much as data: a step that follows a paper's equation names the paper and the
   equation. It holds whatever the source's licence. A source that shaped the design is
   credited even if no number of its appears.
2. **Only openly licensed material is reproduced here.** Data is committed only when its
   licence passes the test in `docs/design/baseline_walk.md` § Sources (public domain, CC0,
   CC BY, CC BY-SA), and then as a small derived table with attribution and a job that
   rebuilds it from the original download. Everything else — a paywalled article, a
   non-commercial dataset, a book in copyright — is used as a foundation for thinking and
   cited for a figure, a method or an argument, restated in this repo's own words. Its
   text, tables, figures and data files are not copied in, in whole or in part, and its
   numbers are not transcribed in bulk. When a source's licence is unknown, treat it as not
   open until it has been checked, and record the check.
3. **Write about what a source says and where it says it.** "Cap et al. 2024, Eq. 1";
   "chapter 3 of the report". The documents themselves, and any working notes on them, are
   kept outside this repo and are not described in it. Which source to read for which
   task is in `docs/design/baseline_walk.md` § "What to read for which task"; ask the
   maintainer for access to anything you cannot reach.

---

## This repo is public

Red Worlds is public, CC BY-SA 4.0, and on PyPI. Its git history is permanent: anything
committed here is out for good, including from a branch that is later deleted.

**Never commit:**

- Anything from the game's private repo — story, characters, dialogue, beat sheets,
  the reasons a particular intervention is in the game. The engine's half of the work is
  the mechanism; the game's half is the argument, and it does not cross.
- Player or playtester data of any kind: names, emails, scores, play history, session
  logs.
- Production hostnames, URLs, credentials, API keys.
- `config/config.toml`, `data/exiobase/`, `data/worlds/`, `data/exports/` — all
  gitignored, all either private paths or large licensed data.

**Fine to state in full:** the time window, the scoring metric, the brick normalisation,
the per-wing rebound rules, the calling contract, tape ids with their wings and
mechanisms, research numbers with public sources, and any open modelling question.

The test, when you are unsure: **could a contributor with only this repo understand and
act on what you are about to write?** If it needs the private repo to make sense, it
does not belong here.

When the API is eventually built: authenticate every request, validate at the boundary
rather than inside engine functions, and let `actions/` assume its input is already
valid and authenticated.

---

## Working alongside others

This repo is worked on by a human and by more than one AI tool, sometimes in the same
week. Assume you are arriving mid-thought.

Before editing:

1. Check `git status` and read the relevant diffs. Uncommitted work is normal here.
2. Assume unfinished-looking code is intentional scaffolding until you have checked.
   Search for references to it; look at the backlog; look at the test file beside it.
3. Prefer completing or extending existing scaffolding over replacing it.
4. Look for a nearby pattern before introducing a new one.
5. Keep changes small, local and reviewable.
6. Stage specific paths. Never `git add -A` — other work may be in flight.

Pause and ask before proceeding if the rationale for existing scaffolding is unclear, if
several implementation directions look equally plausible, if the task seems to need an
architectural change, or if it would embed a scientific assumption that is not already
written down. When you ask, first say what you think the existing structure does, what
you would assume, which files you expect to touch, and what you are unsure of.

For small, obvious, reversible edits, just make the minimal diff.

---

## Calibrating corrections

When a correction or a back-and-forth produces a rule that later sessions will re-read,
write it so it does not overshoot. A correction tends to get applied harder and wider than
it was meant, and once written down every later session repeats it. Six rules:

1. **State what to aim for, at its real weight.** Lead with what to do, not with the mistake.
2. **Write the general lesson**, which is often not the mirror image of the mistake.
3. **Give the rule its scope.** Say what it covers and name the nearest thing it does not.
   Reader-facing documents (`docs/design/`, the README) are settled and measured; workings
   (`docs/plans/`) keep the history of the thinking; rules are stated once with their reason.
4. **Make it stand alone, with a way to return "leave it as it is".** Prefer a test over a
   one-way instruction.
5. **Write reader-facing documents for someone who was not in the room.** No
   self-justification, no account of how the document was made. Keep only the provenance a
   reader acts on.
6. **Rules live in the repository.** A working rule goes here or on a page this file points
   to, where the maintainer and every tool can see it. A tool's private memory may hold a
   pointer to a rule, never the rule.

The reasoning, worked examples and how to revise a rule are in
[`docs/calibrating-corrections.md`](docs/calibrating-corrections.md). The guidance is still
being tuned: when a rule misfires, sharpen it there and add the example.

---

## Git commits

Conventional commits: `type(scope): short imperative summary (≤72 chars)`

Types: `feat` · `fix` · `docs` · `refactor` · `test` · `data` · `chore`

**Branches.** While the maintainer is the only person working on the repo, commit straight
to `main`: a branch then adds a merge and nothing else. Use a branch when someone else is
working at the same time, when a change is risky enough that it may be thrown away whole,
or when it is going up for review as a pull request. Pushing is a separate step and is
done when the maintainer asks. (Nathan, 2026-11-15.)

**Body rules:**

1. A body is required whenever a decision could be misread or a scientific assumption is
   embedded. Explain *why*; the diff already shows what.
2. Omit the body for genuinely mechanical changes — typos, formatting, version bumps.
3. Cite sources inline in short form where an assumption rests on one.
4. If the commit updates `docs/design/assumptions.md`, the body can state the conclusion
   briefly and point at the doc for the argument.
5. If an AI tool wrote the majority of the change, credit it on the last line:
   `Co-Authored-By: <model or tool name> <noreply@example.com>`. Use the address the tool
   itself specifies. One line; the point is an honest record of authorship, not a badge.

**Template:**

```
type(scope): short summary

Why this change was made — one paragraph. Explain the decision or the assumption,
not the mechanics. A future contributor should understand the reasoning without
opening the code.

Source: short-form citation if applicable.

Co-Authored-By: ...
```

---

## What not to do

- Do not commit gitignored data or config.
- Do not add side effects to `engine/` functions.
- Do not over-abstract. Three similar lines beat a premature abstraction.
- Do not add error handling for situations that cannot occur in normal use.
- Do not add features nobody asked for. Leave a TODO and an issue instead.
- Do not build toward the live server, the job queue or per-player worlds. They are
  designed, not scheduled.
- Do not present a stub as though it were implemented — in code, in docs, or in an
  answer to a user.

---

## After making changes

Summarise, concisely and tied to the actual diff:

- files changed
- what was implemented
- what you assumed
- what checks you ran (and their result)
- what you did **not** verify
- any risk or follow-up worth knowing about

If you could not run the tests, say so plainly rather than implying they passed.
