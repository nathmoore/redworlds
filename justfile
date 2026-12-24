# Justfile for redworlds

# Show available commands
list:
    @just --list

# Type check the project with ty
type-check:
    uv run --python=3.13 ty check .

# Type check with concise output (one diagnostic per line)
type-check-concise:
    uv run --python=3.13 ty check --output-format=concise .

# Type check in watch mode (rechecks on file changes)
type-check-watch:
    uv run --python=3.13 ty check --watch .

# Run all the formatting, linting, and testing commands
qa:
    uv run --python=3.13 ruff format .
    uv run --python=3.13 ruff check . --fix
    uv run --python=3.13 ruff check --select I --fix .
    uv run --python=3.13 ty check --output-format=concise .
    uv run --python=3.13 pytest .

# Run all the tests for all the supported Python versions
testall:
    uv run --python=3.12 pytest
    uv run --python=3.13 pytest
    uv run --python=3.14 pytest

# Run all the tests, but allow for arguments to be passed
test *ARGS:
    @echo "Running with arg: {{ARGS}}"
    uv run --python=3.13 pytest {{ARGS}}

# Run all the tests, but on failure, drop into the debugger
pdb *ARGS:
    @echo "Running with arg: {{ARGS}}"
    uv run --python=3.13 pytest --pdb --maxfail=10 {{ARGS}}

# Run tests with coverage across all supported Python versions
coverage:
    uv run --python=3.12 coverage run -m pytest
    uv run --python=3.13 coverage run -m pytest
    uv run --python=3.14 coverage run -m pytest
    uv run --python=3.13 coverage combine
    uv run --python=3.13 coverage report
    uv run --python=3.13 coverage html

# Build the baseline world from the configured EXIOBASE download and cache it
# Needs config/config.toml and the EXIOBASE + Kbar downloads. Minutes, not seconds.
baseline:
    uv run --python=3.13 python -m redworlds.jobs.build_baseline

# Rebuild the committed electricity tables in data/baseline/ from the raw Ember download
prepare-electricity:
    uv run --python=3.13 python -m redworlds.jobs.prepare_electricity

# List region-product cells of the baseline whose emission intensity is far from the world's
diagnose-intensities:
    uv run --python=3.13 python -m redworlds.jobs.diagnose_intensities

# Rebuild data/baseline/economy.csv from the raw World Bank downloads
prepare-economy:
    uv run --python=3.13 python -m redworlds.jobs.prepare_economy

# Rebuild the income-elasticity table and product concordance from the Bjelle et al. 2021 supplement
prepare-spending:
    uv run --python=3.13 python -m redworlds.jobs.prepare_spending

# Baseline walk: every built step, one at a time, against observed CO2
hindcast-walk:
    uv run --python=3.13 python -m redworlds.jobs.hindcast_walk

# Baseline walk: where the hindcast's gap sits, by sector and region (reads the committed CEDS table)
hindcast-sectors:
    uv run --python=3.13 python -m redworlds.jobs.hindcast_sectors

# Rebuild data/baseline/sector_co2.csv from the raw CEDS file (CO2 by country and sector)
prepare-sector-co2:
    uv run --python=3.13 python -m redworlds.jobs.prepare_sector_co2

# Rebuild data/baseline/material_history.csv (steel and cement by region) from the raw downloads
prepare-materials:
    uv run --python=3.13 python -m redworlds.jobs.prepare_materials

# Baseline walk: fit the steel and cement rule on country histories, print its tests, write materials.csv
fit-materials:
    uv run --python=3.13 python -m redworlds.jobs.fit_materials

# Baseline walk: fit electricity per person on country histories, print its tests, write electricity_demand.csv
fit-electricity-demand:
    uv run --python=3.13 python -m redworlds.jobs.fit_electricity_demand

# Baseline walk: fit road fuel per person on country histories, print its tests, write road_need.csv
fit-road-transport:
    uv run --python=3.13 python -m redworlds.jobs.fit_road_transport

# Baseline walk: fit fuel burnt in buildings on country histories, print its tests, write buildings_need.csv
fit-buildings:
    uv run --python=3.13 python -m redworlds.jobs.fit_buildings

# Baseline walk: fit flying and freight against income, share out international trips, write aviation_shipping_need.csv
fit-aviation-shipping:
    uv run --python=3.13 python -m redworlds.jobs.fit_aviation_shipping

# Baseline walk: fit industry's fuel against income, test what other fuel follows, write other_fuel_need.csv
fit-other-fuel:
    uv run --python=3.13 python -m redworlds.jobs.fit_other_fuel

# Baseline walk: fit the crude intensity step on 2011-2019, test on 2023, print the path to 2100
fit-intensity:
    uv run --python=3.13 python -m redworlds.jobs.fit_intensity

# Baseline walk: the electricity steps forward to 2100 at the three ceilings on solar and wind
forward-electricity:
    uv run --python=3.13 python -m redworlds.jobs.forward_electricity

# Five named pathways for electricity side by side, by region, from the rule alone: seconds
power-pathways:
    uv run --python=3.13 python -m redworlds.jobs.power_pathways

# How much of the need solar and wind can meet by hours of battery, from Ember's atlas (data/README.md says how to get it)
prepare-usable-solar-wind:
    uv run --python=3.13 --with pyarrow python -m redworlds.jobs.prepare_usable_solar_wind

# Baseline walk to 2100: write the CO2 curve of the three runs (walk, fallback GDP, growth only), cache seven snapshots
walk-baseline:
    uv run --python=3.13 python -m redworlds.jobs.walk_baseline

# Baseline walk: print the scoreboard, the walk's curve beside the published figures (run walk-baseline first)
scoreboard:
    uv run --python=3.13 python -m redworlds.jobs.scoreboard

# Baseline walk: what each named assumption is worth, low and high, one at a time (a few minutes)
sensitivity:
    uv run --python=3.13 python -m redworlds.jobs.sensitivity

# Baseline walk: check the shape of every input table and print what each step and named assumption holds
ledger:
    uv run --python=3.13 python -m redworlds.jobs.ledger

# Print the wind and solar fleet recipes by region and year
technology-recipes:
    uv run --python=3.13 python -m redworlds.jobs.technology_recipes

# Baseline walk, Milestone A: walk only the electricity mix to each checkpoint year
hindcast-electricity:
    uv run --python=3.13 python -m redworlds.jobs.hindcast_electricity

# What a TWh from a plant that runs all year replaces, by region, from Ember's hourly model (fetched, not committed)
prepare-plant-worth:
    uv run --python=3.13 python -m redworlds.jobs.prepare_plant_worth

# The power-station tapes solved twice: one TWh for one, and by the hourly model
plant-worth opening="2040":
    uv run --python=3.13 python -m redworlds.jobs.plant_worth_report {{opening}}

# Solve every tape on the walked world of the year the game opens in, 2040 (or 2050 if asked), and write the game's table
export-tapes opening="2040":
    uv run --python=3.13 python -m redworlds.jobs.export_tape_table {{opening}}

# The walkthrough (docs/walkthrough.md) as a web page: data/exports/walkthrough.html
walkthrough:
    uv run --python=3.13 python -m redworlds.jobs.walkthrough_page

# What homes use energy for, by fuel: a small table from Eurostat's household survey (data/README.md says how to get it)
prepare-home-energy:
    uv run --python=3.13 python -m redworlds.jobs.prepare_home_energy

# Reproduce the Region 3 road and home-gas shares used to apportion household direct emissions
derive-direct-emissions:
    uv run --python=3.13 python -m redworlds.jobs.derive_direct_emissions

# Serve docs locally with live reload
docs-serve:
    -lsof -ti :8000 | xargs kill
    uv run --group docs zensical serve

# Build docs (strict mode, fails on warnings)
docs-build:
    uv run --group docs zensical build --clean

# Build the project, useful for checking that packaging is correct
build:
    rm -rf build
    rm -rf dist
    uv build

VERSION := `grep -m1 '^version' pyproject.toml | sed -E 's/version = "(.*)"/\1/'`

# Print the current version of the project
version:
    @echo "Current version is {{VERSION}}"

# Tag the current version in git and put to github
tag:
    echo "Tagging version v{{VERSION}}"
    git tag -a v{{VERSION}} -m "Creating version v{{VERSION}}"
    git push origin v{{VERSION}}

# remove all build, test, coverage and Python artifacts
clean:
	clean-build
	clean-pyc
	clean-test

# remove build artifacts
clean-build:
	rm -fr build/
	rm -fr dist/
	rm -fr .eggs/
	find . -name '*.egg-info' -exec rm -fr {} +
	find . -name '*.egg' -exec rm -f {} +

# remove Python file artifacts
clean-pyc:
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +

# remove test and coverage artifacts
clean-test:
	rm -f .coverage
	rm -f .coverage.*
	rm -fr htmlcov/
	rm -fr .pytest_cache

# Publish to PyPI (manual alternative to GitHub Actions)
publish:
    uv build
    uv publish
