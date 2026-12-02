# Architecture & design decisions

## 1. Layers

```
┌──────────────────────────────────────────────────────────────┐
│  Feature files (Gherkin)          features/*.feature          │  WHAT is tested (business language)
├──────────────────────────────────────────────────────────────┤
│  Step definitions                 features/steps/*.py         │  glue + assertions
├───────────────────────────────┬──────────────────────────────┤
│  Page Objects  pages/*.py     │  Test data  utils/data_sources│  HOW the UI / data is accessed
├───────────────────────────────┴──────────────────────────────┤
│  Core: hooks (environment.py), Settings (utils/config.py),    │  browser lifecycle, config,
│  logging (utils/logger.py), reporting (Allure)                │  evidence collection
├──────────────────────────────────────────────────────────────┤
│  Playwright  →  Chromium / Firefox / WebKit / Chrome / Edge   │
└──────────────────────────────────────────────────────────────┘
```

Each layer only depends on the layer below it. A feature file never knows about selectors, and a
page object never knows which data source supplied its input.

## 2. Execution flow

```
behave
 └─ before_all       load Settings → start Playwright → launch browser once → DataManager
     └─ before_scenario  new BrowserContext (isolated cookies/storage) + Page + tracing
         └─ steps         context.pages.<page>.<action>()  /  context.data.get(...)
         └─ after_step    failed? → screenshot → Allure
     └─ after_scenario   failed? → save trace.zip → Allure; attach log; close context
 └─ after_all        close data sources, browser, Playwright; write Allure environment
```

## 3. Design decisions

### Page Object Model (POM)
* **Why:** SauceDemo screens change independently of business rules. With POM each locator lives
  in exactly one class, so a UI change is fixed in one place, not in every scenario.
* **Rules:** locators only in pages, methods named after user intent (`login`, `add_to_cart`),
  **no assertions in page objects** (they return data or locators; steps decide pass/fail).
* **Components:** the header (burger menu + cart badge) appears on several pages, so it is a
  reusable `HeaderComponent` composed into those pages rather than duplicated.
* **`Pages` factory:** `context.pages.cart` creates page objects lazily per scenario, so steps
  don't build objects manually.

### Behave (BDD)
* Pure-Python Cucumber implementation with full Gherkin support (Background, Scenario Outline,
  multiple tagged `Examples`, data tables).
* A custom `{name:Text}` parameter type (registered in `environment.py`) allows empty strings,
  which the negative-login and form-validation outlines need.
* Action steps use `@step` (keyword-agnostic) so the same sentence works after `Given` in a
  Background and after `When` in a scenario.

### Playwright (sync API)
* Auto-waiting and web-first assertions (`expect(locator).to_have_text(...)`) remove the need for
  sleeps and explicit waits. This is the main source of stability.
* One browser per run (fast) but **one BrowserContext per scenario** (isolated). Scenarios can
  run in any order and never share a session or cart.
* Browser is a run-time option (`-D browser=`), so new browsers need no code changes.
* `data-test` attributes are preferred as locators because they are stable and meant for testing.

### Test data layer: Strategy + Factory
* `DataSource` is an abstract interface (`get`, `get_all`). `ExcelDataSource`,
  `SQLiteDataSource` and `RedisDataSource` are interchangeable strategies.
* `DataManager` is a factory/registry that creates sources lazily by name, with aliases such as
  `database → sqlite`. A step can switch source by changing one word in the Examples table.
* **Adding a source** (CSV, MySQL, REST API) means one new class and one line in `_BUILDERS`.
  No step or feature changes are needed.
* All sources return `dict[str, str]`, so Excel numbers, DB integers and Redis strings compare
  the same way.
* SQLite is built from `seed.sql` (human-readable, diff-able in Git) instead of committing a
  binary `.db`. Excel and Redis share `master_data.json` as the single source of truth.
* Redis is imported lazily and auto-seeds itself, so the framework works without Redis when
  `@redis` scenarios are excluded.

### Configuration
* One typed, immutable `Settings` object instead of scattered `os.getenv` calls.
* Precedence CLI > env var > environment section > defaults. CI, local runs and IDE runs all use
  the same mechanism.

### Reporting & evidence
* Allure was chosen for its step-level timeline, attachments, history, categories and
  environment widget.
* Evidence is collected only where it helps: screenshots on failure, a Playwright trace on
  failure (full replay at trace.playwright.dev), and logs for every scenario.

### CI
* Matrix jobs give browser coverage in parallel. `fail-fast: false` keeps one browser's failure
  from hiding the others' results.
* Windows job proves platform independence (GitHub service containers are Linux-only, so Redis
  examples are excluded there through tags, with no code change).
* Reports are artifacts on every run and are published to GitHub Pages from `main`.

## 4. Scalability checklist

| To add… | Change |
|---|---|
| A new test | new scenario / Examples row in a `.feature` |
| A new screen | one class in `pages/` + property in `Pages` |
| A new browser | `-D browser=<name>` (and a CI matrix entry) |
| A new environment | a block under `environments:` in `config.yaml` |
| A new data source | one `DataSource` subclass + one `_BUILDERS` line |
| Parallel runs | already isolated per scenario; split features across CI jobs/matrix |
