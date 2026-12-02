# Writing and running tests

## 1. Write a scenario with existing steps

Most new tests need no Python at all. Reuse the steps that already exist:

```gherkin
@ui @cart @regression
Scenario: Cart keeps products after visiting product details
  Given I am logged in as "standard_user"
  When I add "Sauce Labs Onesie" to the cart
  And I open the product "Sauce Labs Backpack"
  Then the cart badge should show "1"
```

To list every available step with its file and line:

```bash
behave --dry-run --format=steps
```

## 2. Data-driven tests with Scenario Outline

```gherkin
Scenario Outline: Checkout form validation - <case>
  When I fill the checkout information with first name "<first>", last name "<last>" and postal code "<postal>"
  And I continue the checkout
  Then I should see the checkout error "<error>"

  Examples:
    | case               | first | last | postal | error                         |
    | missing first name |       | Raza | 54000  | Error: First Name is required |
```

* Every row runs as a separate test and appears separately in Allure.
* Several `Examples:` blocks can carry their own tags (`@excel`, `@redis`) so they can be
  filtered independently.
* Use `{name:Text}` in a step pattern when a value may be **empty**.

### Using external data (Excel / DB / Redis)

1. Add a row with a unique `key`:
   * Excel/Redis: edit `test_data/master_data.json`, then run `python scripts/seed_data.py --excel --redis`
   * SQLite: add an `INSERT` to `test_data/seed.sql`, then run `python scripts/seed_data.py --sqlite`
2. Reference it from Gherkin:

```gherkin
Given I load the "performance" user from the "database" data source
When I log in with the loaded user
Then the login result should match the expected result
```

## 3. Add a new step

Put it in the step file for its area (`features/steps/<area>_steps.py`):

```python
from behave import step, then
from playwright.sync_api import expect


@step('I reset the app state')
def step_reset(context):
    context.pages.inventory.header.reset_app_state()       # action -> page object


@then('the cart badge should not be displayed')
def step_no_badge(context):
    expect(context.pages.inventory.header.cart_badge).to_have_count(0)   # assertion -> step
```

Guidelines:
* Write steps in **business language** ("I add X to the cart", not "I click button #3").
* Use `@step` for actions (usable after Given/When/And), `@then` for checks.
* Prefer Playwright `expect(...)` assertions: they auto-retry until the timeout.
* Share values between steps through `context.scenario_data` (reset every scenario).
* Never put selectors in a step. Add a locator or method to a page object instead.

## 4. Add a page object

```python
# pages/about_page.py
from .base_page import BasePage


class AboutPage(BasePage):
    PATH = "/about.html"

    def __init__(self, page):
        super().__init__(page)
        self.heading = self.by_test_id("about-heading")

    def heading_text(self) -> str:
        return self.heading.inner_text().strip()
```

Then expose it in `pages/__init__.py`:

```python
@cached_property
def about(self) -> AboutPage:
    return AboutPage(self.page)
```

## 5. Add a data source

```python
# utils/data_sources/csv_source.py
import csv
from .base import DataSource

class CsvDataSource(DataSource):
    name = "csv"
    def __init__(self, folder): self.folder = folder
    def get_all(self, dataset):
        with open(self.folder / f"{dataset}.csv", newline="", encoding="utf-8") as f:
            return [self.normalise(r) for r in csv.DictReader(f)]
```

Register it in `utils/data_sources/__init__.py`:

```python
_BUILDERS["csv"] = lambda s: CsvDataSource(ROOT_DIR / "test_data" / "csv")
```

`... from the "csv" data source` now works in every existing step.

## 6. Running and debugging

| Goal | Command |
|---|---|
| One feature | `python run_tests.py --feature features/cart.feature` |
| One scenario by line | `behave features/cart.feature:22` |
| By name | `behave -n "Remove a product"` |
| See the browser | `python run_tests.py --headed --slow-mo 500` |
| Stop at first failure | `behave --stop` |
| Combine tags (AND) | `python run_tests.py --tags @regression --tags ~@redis` |
| Either tag (OR) | `python run_tests.py --tags @smoke,@e2e` |
| Replay a failure | open `reports/artifacts/trace_*.zip` at <https://trace.playwright.dev> |
| Playwright inspector | `PWDEBUG=1 python run_tests.py --headed` (Windows: `set PWDEBUG=1`) |
