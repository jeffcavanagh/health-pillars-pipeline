# health-pillars-pipeline
[![dbt CI](https://github.com/jeffcavanagh/health-pillars-pipeline/actions/workflows/dbt-ci.yml/badge.svg?event=pull_request)](https://github.com/jeffcavanagh/health-pillars-pipeline/actions/workflows/dbt-ci.yml)
[![dbt CD](https://github.com/jeffcavanagh/health-pillars-pipeline/actions/workflows/dbt-cd.yml/badge.svg?branch=main)](https://github.com/jeffcavanagh/health-pillars-pipeline/actions/workflows/dbt-cd.yml)

An ELT pipeline that turns public CDC NHANES health survey data into a tested, documented dimensional model in Snowflake, built with Python and dbt.

**Live docs:** https://jeffcavanagh.github.io/health-pillars-pipeline/

## 1. Overview

`health-pillars-pipeline` takes raw survey files from the CDC's [National Health and Nutrition Examination Survey (NHANES)](https://www.cdc.gov/nchs/nhanes/) and builds an analytics-ready data model on top of them. It is also a hands-on portfolio project for building my data engineering skills in the open.

**Data flow**

```
CDC NHANES (.XPT files)
        │  Python: download, parse, load          scripts/
        ▼
Snowflake  HEALTH_PILLARS.RAW           raw tables, loaded as-is (not a dbt target)
        │  dbt: clean, rename, decode             dbt/models/staging/
        ▼
Snowflake  HEALTH_PILLARS.STAGING       views: stg_demographics, stg_food_day1/2, stg_supplements_day1/2
        │  dbt: combine food and supplements,     dbt/models/intermediate/
        │       average across recall days
        ▼
Snowflake  HEALTH_PILLARS.INTERMEDIATE  view: int_nutrition_combined
        │  dbt: model for analysis                dbt/models/marts/
        ▼
Snowflake  HEALTH_PILLARS.MARTS         tables: dim_respondent, fct_nutrition
```

In `dev`, dbt writes to personal schemas instead (`DBT_JEFF_STAGING`, `DBT_JEFF_INTERMEDIATE`, `DBT_JEFF_MARTS`). See [Environments](#environments).

**Current scope (NHANES 2011–2012 cycle)**

| Layer | What exists |
|---|---|
| Ingestion | Python scripts load NHANES demographics and dietary files (food and supplement intake, days 1 and 2) into Snowflake using key-pair authentication. Both scripts convert the near-zero floats produced when reading SAS transport files back to true zeros, and missing values stay NULL. |
| Staging | One view per source table (`stg_demographics`, `stg_food_day1`, `stg_food_day2`, `stg_supplements_day1`, `stg_supplements_day2`) that casts, renames, and decodes coded survey values. |
| Intermediate | `int_nutrition_combined` combines food and supplement intake for each recall day and averages nutrients across the two days. |
| Marts | `dim_respondent` is the respondent dimension, with age groups and decoded demographics. `fct_nutrition` holds one row per respondent with average daily nutrient intake, a data availability flag, and a derived omega-6 to omega-3 ratio. |
| Testing | Generic tests (`unique`, `not_null`, `accepted_values`, `relationships`) on sources and models, plus a custom generic test, `value_between`, for range checks. The `dbt_project_evaluator` package is installed to audit project structure and documentation (it runs in dev only). |
| Python tests | A pytest suite for the ingestion scripts, with Snowflake and network calls mocked so it runs offline. Statement coverage is reported on every pull request, and the code is linted and formatted with `ruff`. |
| CI | GitHub Actions on pull requests: lint, unit tests, and a full `dbt build` in isolated per-PR schemas. `main` requires it to pass. See [Testing, CI, and CD](#testing-ci-and-cd). |
| CD | On merge to `main`, a gated GitHub Actions deploy builds prod as a dedicated role and publishes the docs. See [Testing, CI, and CD](#testing-ci-and-cd). |
| Reusable code | Macros `sum_or_null` and `avg_or_null` handle the NULL-aware arithmetic that survey data needs. `generate_schema_name` overrides dbt's default schema naming so dev and prod build into different schemas. |
| Environments | `dev`, `ci`, and `prod` targets, each with its own Snowflake role. See [Environments](#environments). |
| Design decisions | Architecture Decision Records for the modeling choices, in [dbt/docs/decisions/](dbt/docs/decisions). |

**Skills demonstrated**

| Skill | Where to see it |
|---|---|
| Snowflake | Dedicated role, warehouse, database and schemas; service user with key-pair auth; `write_pandas` loading ([scripts/](scripts)) |
| dbt | Sources, layered models, materialization by layer, Jinja macros, custom generic tests, YAML documentation, a docs landing page, the `dbt_project_evaluator` package ([dbt/](dbt)) |
| Multi-environment configuration | Separate `dev`, `ci`, and `prod` targets with a target-aware `generate_schema_name` macro, and a separate Snowflake role for each environment ([generate_schema_name.sql](dbt/macros/generate_schema_name.sql)) |
| SQL | CTE-based models, `CASE` decoding, NULL-safe arithmetic, derived metrics ([int_nutrition_combined.sql](dbt/models/intermediate/int_nutrition_combined.sql), [fct_nutrition.sql](dbt/models/marts/fct_nutrition.sql)) |
| Dimensional modeling | Staging-to-mart layering, a dimension keyed on the NHANES respondent ID, and a fact table at a documented grain ([dim_respondent.sql](dbt/models/marts/dim_respondent.sql), [fct_nutrition.sql](dbt/models/marts/fct_nutrition.sql)) |
| Data quality | Tests at both the source and model layers, plus range validation for nutrient values |
| Design documentation | ADRs that record modeling choices and their tradeoffs ([dbt/docs/decisions/](dbt/docs/decisions)) |
| Python | Download, parse and load scripts with environment-based configuration, covered by pytest unit tests and linted with `ruff` ([scripts/](scripts), [tests/](tests)) |
| CI/CD | GitHub Actions workflows: on pull requests, lint, unit tests, and a full `dbt build` in isolated Snowflake schemas with automatic cleanup and a required status check; on merge, a gated prod deploy under a separate deploy role, with docs published to GitHub Pages ([dbt-ci.yml](.github/workflows/dbt-ci.yml), [dbt-cd.yml](.github/workflows/dbt-cd.yml)) |
| Git | Small, descriptive commits that follow the build order of the project |

**Roadmap**

- [x] Ingestion proof of concept (Python → Snowflake)
- [x] Staging layer with tests
- [x] Respondent dimension and nutrition fact table
- [x] Environments (dev and prod)
- [x] Documentation (dbt docs overview and column descriptions)
- [x] Architecture Decision Records
- [x] CI with GitHub Actions (lint, unit tests, and `dbt build` on pull requests)
- [x] CD with GitHub Actions (production build and docs deploy on merge to `main`)
- [ ] Orchestration with Airflow
- [ ] Health outcome data (body measures, blood pressure, labs, depression screener, mortality linkage)
- [ ] Physical activity and sleep data
- [ ] Additional NHANES cycles

## 2. What makes it more than a tutorial

- **The data is real, and so are the problems.** NHANES uses coded values, top-coded ages and incomes, missing responses, and nutrient data split across separate food and supplement files. This pipeline handles each of those cases instead of working from a clean toy dataset.
- **Quality is checked, not assumed.** Tests run at the source and model layers, and the custom `value_between` test catches out-of-range values. Models are documented in YAML, so the data dictionary lives next to the code, and design decisions are written down as ADRs.
- **The design follows the data warehouse practices that dbt teams use.** It has a clear raw → staging → intermediate → marts separation, views for staging and intermediate models, tables for the marts, separate dev, CI, and prod environments (each with its own role), reusable macros, and no secrets in the repo (key-pair auth and a gitignored `.env`).
- **The domain is health analytics.** Linking demographics to nutrition intake is the kind of cross-file join that population-health, life-sciences, and healthtech analytics teams do routinely.

## 3. Design decisions and limitations

- **Grain.** `dim_respondent` has one row per NHANES respondent. `fct_nutrition` has one row per respondent who appears in the dietary files, holding average daily intake across the available recall days.
- **Food and supplements.** Intake from food and supplements is summed within each recall day, then averaged across the two days. If only one day has a reliable recall, that day stands in for the average, and the `data_availability` column says which case applies.
- **Respondents without nutrition data.** Respondents whose recall was unreliable or not done are kept in the fact table and labeled `No data`. Respondents who have no dietary record at all are absent from it, so use a left join from `dim_respondent` when you need everyone.
- **Top-coded values.** NHANES caps age, income-to-poverty ratio, and family size. The dimension keeps boolean flags that mark capped values.
- **Omega ratio.** The omega-6 to omega-3 ratio uses EPA and DHA only, with linoleic acid as the omega-6 term. It is null when omega-3 intake is zero and heavily right-skewed, because trace omega-3 intake produces very large values that are not errors.
- **Survey weights are not applied.** NHANES oversamples some groups on purpose, and correct national estimates require its survey weights and design-based variance methods. This project does not implement them, so results describe the sample, not the US population. The goal here is the pipeline and the model, not publication-grade inference.
- **Scope.** Dental, environmental exposure, and infectious disease files are excluded because they do not map to the project's behavior and health pillars.

Decisions are recorded as Architecture Decision Records (ADRs) and are not part of the dbt docs site, so browse them on GitHub:

- [0001: Survey weights are not applied](dbt/docs/decisions/0001-survey-weights-not-applied.md)
- [0002: Daily intake combines food and supplements](dbt/docs/decisions/0002-daily-intake-combines-food-and-supplements.md)
- [0003: Usual intake is the average of available recall days](dbt/docs/decisions/0003-usual-intake-is-the-average-of-available-recall-days.md)
- [0004: Recall reliability comes from the NHANES status code](dbt/docs/decisions/0004-recall-reliability-comes-from-the-nhanes-status-code.md)
- [0005: The nutrition fact table keeps unreliable rows and omits respondents with no dietary record](dbt/docs/decisions/0005-nutrition-fact-keeps-unreliable-rows.md)
- [0006: Top-coded values are flagged, not altered](dbt/docs/decisions/0006-top-coded-values-are-flagged-not-altered.md)
- [0007: Missingness is preserved, and SAS zeros are normalized at ingestion](dbt/docs/decisions/0007-missingness-is-preserved-and-sas-zeros-are-normalized.md)
- [0008: Omega-6 to omega-3 ratio definition](dbt/docs/decisions/0008-omega-6-to-omega-3-ratio-definition.md)
- [0009: Variable selection follows the project thesis](dbt/docs/decisions/0009-variable-selection-follows-the-project-thesis.md)

## 4. Setup

### Prerequisites

- Python 3.14
- A Snowflake account. A [free trial](https://signup.snowflake.com/) is enough.
- `openssl` for generating a key pair

### Steps

**1. Clone the repo and create a virtual environment**

```bash
git clone https://github.com/jeffcavanagh/health-pillars-pipeline.git
cd health-pillars-pipeline
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Set up Snowflake** (as `ACCOUNTADMIN` or equivalent). The names below match what the code expects.

```sql
CREATE WAREHOUSE DBT_WH WAREHOUSE_SIZE = XSMALL AUTO_SUSPEND = 60;
CREATE DATABASE HEALTH_PILLARS;
CREATE SCHEMA HEALTH_PILLARS.RAW;
CREATE ROLE DBT_ROLE;
GRANT USAGE, CREATE SCHEMA ON DATABASE HEALTH_PILLARS TO ROLE DBT_ROLE;
GRANT USAGE, CREATE TABLE ON SCHEMA HEALTH_PILLARS.RAW TO ROLE DBT_ROLE;
GRANT USAGE ON WAREHOUSE DBT_WH TO ROLE DBT_ROLE;
CREATE USER DBT_USER DEFAULT_ROLE = DBT_ROLE DEFAULT_WAREHOUSE = DBT_WH;
GRANT ROLE DBT_ROLE TO USER DBT_USER;
```

Only `RAW` is created by hand. dbt creates the dev schemas (`DBT_JEFF_*`) on first run, and the CD workflow creates the prod ones.

**3. Create a key pair for `DBT_USER`**

```bash
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out dbt/dbt_user_key.p8 -nocrypt
openssl rsa -in dbt/dbt_user_key.p8 -pubout -out dbt/dbt_user_key.pub
```

Register the public key (the contents of `dbt_user_key.pub` without the header and footer lines) in Snowflake:

```sql
ALTER USER DBT_USER SET RSA_PUBLIC_KEY = '<public key contents>';
```

`*.p8` and `.env` are gitignored. Never commit the private key.

**4. Configure environment variables.** Create a `.env` file in the project root:

```
SNOWFLAKE_ACCOUNT=<your_org>-<your_account>
SNOWFLAKE_PRIVATE_KEY_PATH=/absolute/path/to/dbt/dbt_user_key.p8
```

**5. Configure the dbt profile** in `~/.dbt/profiles.yml`:

```yaml
health_pillars_pipeline:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: <your_org>-<your_account>
      user: DBT_USER
      private_key_path: /absolute/path/to/dbt/dbt_user_key.p8
      role: DBT_ROLE
      warehouse: DBT_WH
      database: HEALTH_PILLARS
      schema: DBT_JEFF
      threads: 4
```

The `schema` value is only a prefix in dev, because every model sets its own schema. dbt does not build into `RAW`. There is deliberately no `prod` target here, since prod is built only by the CD workflow.

**6. Install packages and verify the connection**

```bash
cd dbt
dbt deps    # installs dbt packages
dbt debug
```

## 5. Running the pipeline

All commands run from the project root with the virtual environment active.

### Step 1: Load raw data into Snowflake

```bash
# Dietary files: downloads DR1TOT_G, DR2TOT_G, DS1TOT_G, DS2TOT_G into data/raw/ and loads them
python scripts/ingest_nutrition.py

# Demographics: reads data/raw/DEMO_G.xpt, so download it first
mkdir -p data/raw
curl -o data/raw/DEMO_G.xpt https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/DEMO_G.XPT
python scripts/ingest_demo.py
```

Each script replaces its raw table on every run, so re-running is safe. Tables land in `HEALTH_PILLARS.RAW`. Downloaded files in `data/raw/` are gitignored.

### Step 2: Build and test the models

```bash
cd dbt
dbt build                          # dev: models and tests in dependency order
```

Useful variations:

```bash
dbt build --select stg_demographics  # build and test one model
dbt build --select +fct_nutrition    # a model and everything upstream of it
dbt test                             # run tests only
dbt test --select source:raw         # test the raw source tables only
```

### Environments

| Target | Schemas | Built by | Role |
|---|---|---|---|
| `dev` (default) | `DBT_JEFF_STAGING`, `DBT_JEFF_INTERMEDIATE`, `DBT_JEFF_MARTS` | You, locally | `DBT_ROLE` |
| `ci` | `CI_PR_<number>` plus `_STAGING`, `_INTERMEDIATE`, `_MARTS` suffixes, dropped after each run | The CI workflow, on pull requests | `DBT_CI_ROLE` |
| `prod` | `STAGING`, `INTERMEDIATE`, `MARTS` | The CD workflow, on merge to `main` | `DBT_CD_ROLE` |

The default target is `dev`, so a bare `dbt build` never writes to prod. Prod is built only by the CD workflow. The prod schemas are owned by `DBT_CD_ROLE`, so a dev role cannot replace their tables even if you point it at the `prod` target. The `generate_schema_name` macro switches on `target.name` to pick the schema names. `RAW` holds only the ingested source tables and is not a dbt build target.

This is separation by role and schema inside one database and one warehouse. A larger team would also separate databases, and often warehouses, per environment.

### Step 3: Explore the results

The queries below read from prod, so run them with a role that can read `MARTS` (for example `ACCOUNTADMIN` in a Snowsight worksheet). To query your own dev build instead, use the `DBT_JEFF_MARTS` schema.

```sql
SELECT age_group, sex, COUNT(*) AS respondents
FROM HEALTH_PILLARS.MARTS.DIM_RESPONDENT
GROUP BY age_group, sex
ORDER BY MIN(age), sex;

SELECT d.age_group, ROUND(AVG(f.kcal)) AS avg_daily_kcal
FROM HEALTH_PILLARS.MARTS.FCT_NUTRITION f
JOIN HEALTH_PILLARS.MARTS.DIM_RESPONDENT d USING (respondent_id)
WHERE f.data_availability <> 'No data'
GROUP BY d.age_group
ORDER BY MIN(d.age);
```

Column names and descriptions are in [fct_nutrition.yml](dbt/models/marts/fct_nutrition.yml).

### Documentation

The CD workflow publishes the docs site to GitHub Pages after every merge to `main`: https://jeffcavanagh.github.io/health-pillars-pipeline/

To generate and view the docs locally (build dev first so its schemas exist):

```bash
cd dbt
dbt docs generate
dbt docs serve
```

The overview page ([overview.md](dbt/models/overview.md)) is the landing page. The ADRs are not rendered by dbt docs.

### Testing, CI, and CD

To run the same checks as CI, use these commands from the project root with the virtual environment active:

```bash
ruff check scripts tests
ruff format --check scripts tests
pytest -m "not network" --cov=scripts --cov-report=term-missing
sqlfluff lint dbt/models
```

The `network` tests make live requests to confirm the CDC download links still work, so they are skipped by default. Run `pytest -m network` to check the links.

On every pull request to `main`, `.github/workflows/dbt-ci.yml` runs these steps, and a failure at any step stops the run:

1. Lint and format-check the Python with `ruff`.
2. Run the pytest suite with coverage.
3. Install the dbt packages and lint the SQL models with `sqlfluff`.
4. Run `dbt build` for every model, seed, and test, into schemas that belong to that pull request (`CI_PR_<number>`, `CI_PR_<number>_STAGING`, and so on).
5. Drop those schemas, even when the build fails.
6. Post a comment on the pull request with the pytest coverage, the number of models built, and the tests passed, failed, or skipped.

CI connects to Snowflake as its own user and role (`DBT_CI_USER` and `DBT_CI_ROLE`) with key-pair authentication. The credentials are GitHub Actions secrets, and the CI dbt profile ([profiles.yml](dbt/ci_profiles/profiles.yml)) reads them from environment variables, so nothing sensitive is in the repo. Branch protection requires the `ci` check to pass before anything merges into `main`.

On every merge to `main`, `.github/workflows/dbt-cd.yml` deploys:

1. Build and test prod with `dbt build --target prod` as `DBT_CD_ROLE`.
2. Save the prod `manifest.json` as a build artifact.
3. Generate the dbt docs and publish them to GitHub Pages.

The job runs in the `production` GitHub environment, which releases the deploy credentials only to runs from `main`. Deploys run one at a time and are never cancelled partway through.

Current limits: the `dbt_project_evaluator` checks run only in dev, because the package is disabled for the CI and prod targets in `dbt_project.yml`.

### CI/CD setup

To run the workflows in your own fork, create two more Snowflake identities, each with its own key pair (the same steps as `DBT_USER` in Setup): `DBT_CI_ROLE` with `DBT_CI_USER` for pull request builds, and `DBT_CD_ROLE` with `DBT_CD_USER` for deploys.

Both roles get the same privileges: compute, the ability to create schemas, and read access to `RAW`. What differs is what they end up owning. The CI role owns the temporary `CI_PR_*` schemas it creates and drops, and the CD role owns the prod schemas. The SQL is shown for the deploy role, so run it again with the CI names for the CI role:

```sql
CREATE ROLE DBT_CD_ROLE;
CREATE USER DBT_CD_USER DEFAULT_ROLE = DBT_CD_ROLE DEFAULT_WAREHOUSE = DBT_WH RSA_PUBLIC_KEY = '<public key contents>';
GRANT ROLE DBT_CD_ROLE TO USER DBT_CD_USER;

GRANT USAGE ON WAREHOUSE DBT_WH TO ROLE DBT_CD_ROLE;
GRANT USAGE, CREATE SCHEMA ON DATABASE HEALTH_PILLARS TO ROLE DBT_CD_ROLE;
GRANT USAGE ON SCHEMA HEALTH_PILLARS.RAW TO ROLE DBT_CD_ROLE;
GRANT SELECT ON ALL TABLES IN SCHEMA HEALTH_PILLARS.RAW TO ROLE DBT_CD_ROLE;
GRANT SELECT ON FUTURE TABLES IN SCHEMA HEALTH_PILLARS.RAW TO ROLE DBT_CD_ROLE;
```

Then configure GitHub:

- Repository secrets: `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_CI_USER`, and `SNOWFLAKE_CI_PRIVATE_KEY`.
- A `production` environment restricted to the `main` branch, with the secrets `SNOWFLAKE_CD_USER` and `SNOWFLAKE_CD_PRIVATE_KEY`.
- GitHub Pages with the source set to GitHub Actions.
- A branch protection rule on `main` that requires the `ci` check.

### Project layout

```
scripts/                  Python ingestion (NHANES → Snowflake RAW) and CI helpers
tests/                    pytest unit tests for scripts/ (no network or Snowflake needed)
dbt/
  models/overview.md      Docs landing page
  models/staging/         Sources and stg_ models (views)
  models/intermediate/    int_nutrition_combined (view)
  models/marts/           dim_respondent, fct_nutrition (tables)
  macros/                 sum_or_null, avg_or_null, value_between (test), generate_schema_name, drop_ci_schemas
  ci_profiles/            dbt profile used by CI (no credentials, reads environment variables)
  cd_profiles/            dbt profile used by the CD workflow (no credentials, reads environment variables)
  docs/decisions/         Architecture Decision Records (ADRs)
  dependencies.yml        Packages (dbt_project_evaluator)
airflow/                  Placeholder for orchestration (planned)
.github/workflows/        dbt-ci.yml (checks on pull requests), dbt-cd.yml (prod deploy and docs on merge)
requirements.txt          Version ranges for dbt, ingestion, testing, and linting
```

### Data source

Data comes from the CDC National Center for Health Statistics [NHANES](https://www.cdc.gov/nchs/nhanes/), which is public-use and de-identified.