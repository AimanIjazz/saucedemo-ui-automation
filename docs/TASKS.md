# Task breakdown (group of two)

Create one GitHub issue per row (use the *Task* template), assign it, and link the PR that
closes it. This creates the task-tracking history that the GitHub Usage criterion looks for.

| # | Task | Owner | Branch | Depends on |
|---|---|---|---|---|
| 1 | Repo setup: private repo, collaborators, branch protection, labels, project board | Member 1 | `main` | – |
| 2 | Framework skeleton: folder structure, `requirements.txt`, `config.yaml`, `utils/config.py`, logger | Member 1 | `feature/framework-core` | 1 |
| 3 | Behave hooks: browser lifecycle, context per scenario, screenshots, traces (`environment.py`) | Member 1 | `feature/hooks` | 2 |
| 4 | Base page, header component, login page + `login.feature` | Member 2 | `feature/login-tests` | 3 |
| 5 | Inventory + product pages, sorting & search scenarios | Member 2 | `feature/inventory-tests` | 4 |
| 6 | Cart page + `cart.feature` | Member 1 | `feature/cart-tests` | 4 |
| 7 | Checkout pages + `checkout.feature` (form submission & validation) | Member 2 | `feature/checkout-tests` | 6 |
| 8 | Data layer: `DataSource` interface, Excel + SQLite sources, seed script | Member 1 | `feature/data-excel-sqlite` | 2 |
| 9 | Redis source, docker-compose, `data_driven.feature` | Member 2 | `feature/data-redis` | 8 |
| 10 | Allure integration: formatter, environment, categories, run script | Member 1 | `feature/allure` | 3 |
| 11 | GitHub Actions: lint, browser matrix, Windows job, Pages publishing | Member 2 | `ci/github-actions` | 10 |
| 12 | Documentation: README, architecture, writing tests, GitHub guide | Both | `docs/*` | all |
| 13 | Final run on `main`, verify Pages report, tag `v1.0.0` release | Both | `main` | all |

## Suggested timeline

| Day | Member 1 | Member 2 |
|---|---|---|
| 1 | #1, #2 | read Playwright/Behave docs, draft feature files |
| 2 | #3, #8 | #4 |
| 3 | #6, #10 | #5, #9 |
| 4 | review PRs | #7, #11 |
| 5 | #12, #13 together | #12, #13 together |
