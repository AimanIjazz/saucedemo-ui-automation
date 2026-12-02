# GitHub repository management guide

## 1. Repository setup (one time)

1. Create a **private** repository and add your group partner under
   *Settings → Collaborators* with **Write** access.
2. Push the code:
   ```bash
   git init
   git add .
   git commit -m "chore: initial framework skeleton"
   git branch -M main
   git remote add origin https://github.com/<user>/<repo>.git
   git push -u origin main
   git checkout -b develop && git push -u origin develop
   ```
3. **Branch protection** (*Settings → Branches → Add rule*) for `main` and `develop`:
   * Require a pull request before merging, with 1 approval
   * Require status checks to pass: `Lint & dry-run`, `Linux - chromium`, `Linux - firefox`,
     `Linux - webkit`, `Windows - chromium`
   * Require branches to be up to date before merging
4. **GitHub Pages** (*Settings → Pages*): Source = *Deploy from a branch*, branch `gh-pages`, `/`.
   The branch is created by the first successful run on `main`.
5. **Actions permissions** (*Settings → Actions → General*): Workflow permissions =
   *Read and write* (needed to push the report to `gh-pages`).
6. Create labels: `task`, `bug`, `tests`, `framework`, `ci`, `docs`, `member-1`, `member-2`.
7. Create a **Project** board (*Projects → New → Board*) with columns
   *Backlog → In progress → In review → Done* and link it to the repo.

## 2. Branching strategy

```
main      ← stable, release-ready; every merge runs full CI and publishes the report
  └── develop   ← integration branch
        ├── feature/login-tests
        ├── feature/redis-data-source
        ├── fix/cart-badge-locator
        └── docs/architecture
```

* Branch names: `feature/<short-name>`, `fix/<short-name>`, `docs/<short-name>`, `ci/<short-name>`.
* Work is merged `feature/* → develop` through a PR. When develop is stable, open a PR
  `develop → main`.

## 3. Commit messages (Conventional Commits)

```
feat(cart): add scenario for removing items inside the cart
fix(pages): use exact text match for product names
test(checkout): add postal-code validation example
docs: explain data source architecture
ci: add webkit to browser matrix
refactor(data): extract DataSource base class
```

## 4. Issue → branch → PR → merge workflow

1. **Issue:** open one from a template (*Task* or *Bug*). Assign it to a member, add labels and
   add it to the project board.
2. **Branch:** `git checkout develop && git pull && git checkout -b feature/checkout-tests`
3. **Commit** small, focused changes. Run locally before pushing:
   ```bash
   flake8 . && python -m behave --dry-run && python run_tests.py --tags @checkout
   ```
4. **Push** and open a **Pull Request** into `develop`. The PR template asks for the linked
   issue (`Closes #7`), the test command and a checklist.
5. **CI** runs automatically on the PR. Fix it until all checks are green.
6. **Review:** the other member reviews, comments and approves. Use *Request changes* when needed.
7. **Merge** with *Squash and merge*. The push to `develop`/`main` triggers the test workflow
   again, and on `main` the Allure report is published.
8. The linked issue closes automatically and the card moves to *Done*.

## 5. CI workflow summary

| Trigger | Jobs |
|---|---|
| Pull request to `main`/`develop` | lint → Linux × 3 browsers + Windows |
| Push/merge to `develop` | same |
| Push/merge to `main` | same + publish Allure reports to GitHub Pages |
| Manual (*Actions → UI Tests → Run workflow*) | same, with an optional tag filter |

Where to find results:
* **Actions run page** shows the job status and the console output of behave.
* **Artifacts** (bottom of the run page): `allure-report-<os>-<browser>` (HTML),
  `allure-results-*` (raw), `traces-*` (Playwright traces of failures).
* **GitHub Pages:** `https://<user>.github.io/<repo>/`

## 6. Releases (optional)

Tag milestones so the history shows progress:

```bash
git tag -a v1.0.0 -m "Phase 2 submission" && git push origin v1.0.0
```

Then create a *Release* from the tag and attach a zipped Allure report as the example report.
