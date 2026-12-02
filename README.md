# SauceDemo UI Test Automation Framework

A BDD web UI test automation framework built with **Python, Playwright and Behave (Gherkin)**.
It follows the **Page Object Model**, reports to **Allure**, reads test data from **Excel,
a database (SQLite) and Redis**, and runs on **GitHub Actions** across Chromium, Firefox and
WebKit on Linux and Windows.

System under test: <https://www.saucedemo.com> (a demo e-commerce shop built for test practice).

| Requirement (project brief) | Where it is implemented |
|---|---|
| Web UI automation, several browsers and platforms | Playwright, `-D browser=chromium/firefox/webkit/chrome/msedge`; CI matrix on Ubuntu and Windows |
| Modular, scalable framework | `pages/`, `features/steps/`, `utils/` layers, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Gherkin + BDD tool | Behave, `features/*.feature` |
| Scenario Outline / data-driven | Every feature file; `data_driven.feature` uses external sources |
| Allure reporting with logs and screenshots | `allure-behave` formatter, screenshot on failure, log + trace attachments |
| Excel, Database and Redis data | `utils/data_sources/` (Excel, SQLite, Redis) behind a single interface |
| Page Object Model | `pages/` (+ reusable `components/header.py`) |
| Example tests: login, search, form submission | `login`, `inventory` (sorting + keyword search), `cart`, `checkout` (form) |
| GitHub workflows, tests run on every merge | `.github/workflows/ui-tests.yml` (PR + push to `main`/`develop`) |
| Documentation | This README plus `docs/` |

---

## 1. Tech stack

| Purpose | Tool |
|---|---|
| Language | Python 3.10+ (CI uses 3.12) |
| Browser automation | Playwright (sync API) |
| BDD runner | Behave (Gherkin) |
| Reports | Allure (`allure-behave`) |
| Data | openpyxl (Excel), sqlite3 (DB), redis-py (Redis) |
| Config | YAML + environment variables + `.env` |
| CI/CD | GitHub Actions, GitHub Pages for reports |
| Lint | flake8 |

## 2. Project structure

```
saucedemo-ui-automation/
├── config/
│   ├── config.yaml              # base URL, browser, timeouts, data source settings, environments
│   └── allure/categories.json   # failure categories shown in Allure
├── features/                    # BDD layer
│   ├── login.feature
│   ├── inventory.feature        # listing, sorting, keyword search, product details
│   ├── cart.feature
│   ├── checkout.feature         # form submission + validation
│   ├── data_driven.feature      # Excel / SQLite / Redis driven scenarios
│   ├── environment.py           # hooks: browser lifecycle, screenshots, traces, Allure
│   └── steps/                   # step definitions (thin glue, assertions live here)
├── pages/                       # Page Object Model
│   ├── base_page.py
│   ├── components/header.py     # shared menu + cart icon component
│   ├── login_page.py  inventory_page.py  product_page.py
│   ├── cart_page.py   checkout_pages.py
│   └── __init__.py              # `Pages` lazy factory -> context.pages.login ...
├── utils/
│   ├── config.py                # typed Settings loader
│   ├── logger.py                # logging + per-scenario log capture
│   ├── step_helpers.py
│   └── data_sources/            # DataSource interface + Excel / SQLite / Redis + DataManager
├── test_data/
│   ├── master_data.json         # single source for Excel + Redis data
│   ├── seed.sql                 # schema + rows for the SQLite DB
│   └── test_data.xlsx           # generated workbook (sheets: users, customers)
├── scripts/seed_data.py         # (re)build Excel / SQLite / Redis data
├── run_tests.py                 # cross-platform runner
├── behave.ini  requirements.txt  docker-compose.yml  .flake8  .env.example
├── .github/                     # workflows, composite action, PR + issue templates
└── docs/                        # architecture, writing tests, GitHub guide, task plan
```

## 3. Setup

### Prerequisites
* Python 3.10 or newer, and Git
* Optional: **Docker** (for Redis), **Java 8+** (for the Allure CLI)

### Install

```bash
git clone https://github.com/<your-org>/<your-repo>.git
cd <your-repo>

python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install          # downloads Chromium, Firefox, WebKit
```

### Test data

```bash
docker compose up -d                  # start Redis (optional, only for @redis scenarios)
python scripts/seed_data.py --all     # build Excel + SQLite, seed Redis
```

The SQLite DB is rebuilt automatically from `seed.sql` if it is missing. Redis is auto-seeded
from `master_data.json` the first time a scenario asks for it. If Redis is not running, leave
those scenarios out with `--tags "~@redis"`.

### Allure CLI (to view reports locally)

* Windows: `scoop install allure`, or `npm install -g allure-commandline`
* macOS: `brew install allure`
* Linux: `npm install -g allure-commandline` (needs Java)

## 4. Running tests

```bash
python run_tests.py                                  # everything, chromium, headless
python run_tests.py --browser firefox                # another browser
python run_tests.py --browser webkit --tags @smoke   # smoke tests on WebKit
python run_tests.py --tags @checkout --headed --slow-mo 400   # watch it run
python run_tests.py --tags "~@redis"                 # skip Redis-backed tests
python run_tests.py --feature features/login.feature
python run_tests.py --env staging                    # another environment from config.yaml
python run_tests.py --report                         # run, then generate + open Allure
```

You can also call behave directly:

```bash
behave -D browser=firefox -D headless=false --tags=@smoke
behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results -f pretty
```

### Tags

| Tag | Meaning |
|---|---|
| `@smoke` | Fast critical-path checks |
| `@regression` | Full regression set |
| `@e2e` | End-to-end purchase flows |
| `@negative`, `@validation` | Error and validation cases |
| `@login` `@inventory` `@search` `@cart` `@checkout` `@data` | Functional area |
| `@excel` `@database` `@redis` | Test data source used |

### Configuration precedence

`-D key=value` (behave userdata) **>** environment variable / `.env` **>** `environments.<env>` in
`config.yaml` **>** `defaults` in `config.yaml`.

| Key (`-D`) | Env var | Default |
|---|---|---|
| `browser` | `BROWSER` | `chromium` |
| `headless` | `HEADLESS` | `true` |
| `slow_mo` | `SLOW_MO` | `0` |
| `timeout_ms` | `TIMEOUT_MS` | `10000` |
| `base_url` | `BASE_URL` | `https://www.saucedemo.com` |
| `env` | `TEST_ENV` | `qa` |
| `redis_host` / `redis_port` | `REDIS_HOST` / `REDIS_PORT` | `localhost` / `6379` |

## 5. Reports

Each run writes raw results to `reports/allure-results/`.

```bash
allure serve reports/allure-results          # temporary server
# or
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

The report includes:
* pass/fail/broken status per scenario and step, grouped by feature and tag
* a **full-page screenshot** of the failing step
* the **execution log** of every scenario
* a **Playwright trace** (`.zip`) for failed scenarios. Open it at <https://trace.playwright.dev>
  to replay the run step by step with DOM snapshots.
* environment details (browser, base URL, platform) and failure **categories**

In CI the HTML report of every job is uploaded as an artifact. On `main` the reports are also
published to **GitHub Pages** (`https://<user>.github.io/<repo>/`).

## 6. Test data sources

All sources return the same shape: a *dataset* (sheet, table or Redis prefix) of records, each
with a unique `key`.

| Source name in steps | Backed by | Dataset = |
|---|---|---|
| `excel` | `test_data/test_data.xlsx` | worksheet |
| `sqlite` / `database` / `db` | `test_data/test_data.db` (from `seed.sql`) | table |
| `redis` | Redis server | hashes `users:<key>` + index set `users:keys` |

```gherkin
Given I load the "locked" user from the "excel" data source
And I fill the checkout information with the "karachi" customer from the "database" data source
```

In Python: `context.data.get("redis", "users", "standard")` or `context.data.get_all("sqlite", "customers")`.

## 7. CI/CD (GitHub Actions)

`.github/workflows/ui-tests.yml` runs on **every pull request** and **every merge/push** to
`main` and `develop`. It can also be started manually with a tag filter.

1. **lint**: flake8 plus `behave --dry-run`, which catches undefined steps
2. **ui-tests-linux**: matrix of chromium, firefox and webkit, with a Redis service container
3. **ui-tests-windows**: chromium on Windows, without `@redis`, as the cross-platform check
4. **publish-report**: on `main` only, deploys all Allure reports to GitHub Pages

See [docs/GITHUB_GUIDE.md](docs/GITHUB_GUIDE.md) for branch protection, PR and issue workflow.

## 8. More documentation

* [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): layers, design decisions and patterns
* [docs/WRITING_TESTS.md](docs/WRITING_TESTS.md): how to add features, steps, pages and data sources
* [docs/GITHUB_GUIDE.md](docs/GITHUB_GUIDE.md): branching, pull requests, issues, CI
* [docs/TASKS.md](docs/TASKS.md): task breakdown between the two group members

## 9. Note on "search"

SauceDemo has no search box. The *search* scenarios (`@search` in `inventory.feature`) filter
the product catalogue by keyword, case-insensitive, which is how client-side search behaves.
Sorting covers the shop's built-in catalogue controls.
