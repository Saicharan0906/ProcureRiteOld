# ProcureRite UI Test Tool — Testing Team Guide

A one-command browser regression tool for the ProcureRite VBCS/Redwood app. It logs in,
drives the real screens (data-grid, smart search, drawers, toolbar, dropdowns), and writes a
report listing every test with **status · issue · fix**. Screenshots + page DOM are saved for
every failure so you can hand a developer exactly what broke.

## 1. One-time setup
```
pip install --user selenium
```
Chrome or Edge must be installed (they are, on the dev machines). Selenium 4 auto-downloads the
matching browser driver — nothing else to install.

## 2. Run it
PowerShell:
```
$env:APP_URL="<running app URL>"      # VB Studio Live preview, or the published runtime URL
$env:APP_USER="<idcs user>"           # e.g. a test login valid for THAT app's identity domain
$env:APP_PASS="<password>"
python ui_tests.py
```
bash/cmd:
```
APP_URL="..." APP_USER="..." APP_PASS="..." python ui_tests.py
```

Options (env vars):
| Var | Default | Meaning |
|---|---|---|
| `HEADLESS` | off | `1` = no browser window (CI). Leave off to watch it. |
| `BROWSER` | `edge` | `chrome` to switch. |
| `SLOWMO` | `0.3` | extra pause (s) between UI steps. |

**Important — use the right URL + login:** the URL must be the *running* app, and the login must
be valid for **that URL's identity domain**. The published runtime URL
(`…builder…/live/webApps/vbredwoodapp/`) uses the app's runtime IDCS; the VB Studio design preview
(`…developer…/vbdt/design/…/preview/`) uses the **VB Studio** domain (a different login). The
published runtime only reflects code that has been **re-published** in VB Studio.

## 3. Read the results
- Console prints `PASS`/`FAIL` per test + a summary.
- **`_ui_out/REPORT_latest.md`** — the report table (#, Category, Test, Status, Time, Issue, Fix)
  plus a "Failures — detail" section. Also timestamped `REPORT_<ts>.md` + `results_<ts>.json`.
- **`_ui_out/FAIL_<test>.png` / `.html`** — screenshot + DOM captured for each failure.
- Exit code: `0` all passed · `1` one+ failed · `2` missing env/config.

## 4. What it currently checks (Plan page)
Auth/login, smart-search present, data-grid present, KPI band, **all toolbar buttons present**,
**no 3-dot overflow menu**, Add Line opens the drawer, drawer has the Item field + dropdowns,
**Supplier Email is a dropdown**, Cancel closes the drawer, column-header click sorts.

## 5. Add a test (developers)
In `ui_tests.py` → `build_suite()` append:
```python
TEST("my check", "Category", my_fn, "what to fix if it fails")
```
Write `my_fn(r)` using the helpers (oj-* live in shadow DOM — always use these, not raw CSS):
- `r.wait_deep(css, timeout, desc)` — wait for a visible element (pierces shadow DOM)
- `r.visible_text("label")` — is text visible anywhere
- `r.deep_btn("label")` / `r.click_btn("label")` — find/click an oj-button by label/title
- `r.deep_all("oj-select-single")` — all matching elements across shadow roots
- `r.close_any_drawer()` — robust Cancel→Close→ESC
Raise an exception to fail the test; the message becomes the report "Issue".

## Notes / known harness behaviors
- The tool tests whatever is **deployed at APP_URL** — if a recent fix isn't visible, re-publish in
  VB Studio first.
- Deeper flows (select a project in smart search, type-ahead item search, Save round-trips) are
  added incrementally; the backend behavior those rely on is covered separately by the API/DB
  checks (see `create_procureai_test_data.py` and the REST endpoints).
