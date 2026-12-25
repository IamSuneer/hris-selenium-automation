# HRIS Selenium Automation

Automated browser tests for the HRIS web application, for **dev, staging, demo and live**.

- **QA testers** write test cases and expected results in **Excel**. No coding needed.
- **Ready-made tests** check every module: pages open with the right layout, menus work, forms validate, and logins behave.
- **Live is locked** so it can't be tested by mistake, and the tests never change data there.

Built with Python, Selenium and pytest. Results are HTML, Excel and (optionally) Allure reports.

**Contents:** [Getting started](#1-getting-started-one-time-setup) · [Running tests](#2-running-tests) · [VS Code](#running-from-vs-code) ·
[Excel test cases](#3-qa-test-cases-in-excel) · [Reports](#4-reading-the-results) · [Environments & live lock](#5-environments-and-the-live-lock) ·
[Login rate limit](#6-login-rate-limit) · [Troubleshooting](#7-troubleshooting) · [For developers](#8-for-developers) ·
[Handover: open items](#handover-open-items) · [Known app issues](#9-known-issues-found-in-the-app)

---

## 1. Getting started (one-time setup)

### What you need
- **Windows PC** with **Google Chrome** (Edge or Firefox also work).
- **Python 3.10 or newer** from https://www.python.org/downloads/. During installation, tick **"Add python.exe to PATH"**.
- Optional: **Allure CLI** (needs Java), only if you want Allure reports.

The browser driver is downloaded automatically, so no separate driver install is needed.

### Install
Open **PowerShell** in the project folder and run:
```powershell
cd D:\Aava\hris-selenium-automation
python -m venv .venv                      # creates a private Python for this project
.\.venv\Scripts\Activate.ps1              # switch to it (do this every time you open a new PowerShell)
pip install -r requirements.txt           # installs Selenium, pytest, Excel support, ...
```
When the environment is active, the prompt starts with `(.venv)`.

If PowerShell says running scripts is disabled, run this once and try again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### Add your login details
Usernames and passwords are **different for each environment** and are stored in one file per environment:

| file | used for |
|---|---|
| `.env.dev` | dev |
| `.env.staging` | staging |
| `.env.demo` | demo |
| `.env.live` | live |

If a file doesn't exist yet (for example on a fresh copy of the project), create it from the template:
```powershell
Copy-Item .env.example .env.staging
```
Open it and fill in the account(s) for that environment:
```
USER_USERNAME=someone@company.com
USER_PASSWORD=...
ADMIN_USERNAME=
ADMIN_PASSWORD=
```
- **Never committed:** these files are never added to git, and they must never be shared or sent by email or chat.
- **Leave a role blank** if you don't have an account for it. Tests for that role are skipped with a message saying which file to fill in.
- **More roles:** any `<ROLE>_USERNAME` / `<ROLE>_PASSWORD` pair becomes a role, e.g. `HR_USERNAME` creates the role `hr`.

### Check that everything works
```powershell
pytest tests/unit                                 # no browser, takes seconds
pytest tests/auth --env dev                       # opens Chrome, checks the login page and logs in
```

---

## 2. Running tests

Activate the environment first (`.\.venv\Scripts\Activate.ps1`), then use `pytest`.

### Choose the environment
```powershell
pytest --env dev                  # default if --env is left out
pytest --env staging
pytest --env demo                 # read-only
pytest --env live --confirm-live mypeoplehub.com     # live must be confirmed (see section 5)
```

### Choose what to run
```powershell
pytest --env staging                                  # everything (about 10 minutes)
pytest tests/payroll --env staging                    # one module
pytest tests/attendance_leaves/test_leaves.py --env staging   # one part of a module
pytest --env staging -k TaxCalculator                 # tests whose name contains a word
pytest --env staging -k "Payroll and not Tax"         # combine words with and / or / not
pytest --env staging -m smoke                         # quick check: every page opens correctly
pytest tests/navigation --env staging                 # every sidebar link opens without errors
pytest tests/excel --env staging                      # the QA Excel test cases (section 3)
```

Module folders in `tests/`:

| folder | module |
|---|---|
| `dashboard` | Dashboard, header, profile menu |
| `people` | Org Chart, Team Profiles, My History, Event Calendar, My Calendar, My Contract, Profile |
| `attendance_leaves` | Attendance, Leaves, Over Time & Substitutes, attendance reports |
| `payroll` | Salary Slip, Tax Calculator |
| `travel_expenses` | Travel Requests, Travel Claims |
| `performance` | Appraisals, Performance and Feedback reports |
| `learning` | Trainings |
| `recruitment` | Vacancy Requests, Onboarding Candidates |
| `offboarding` | My Offboarding |
| `facilities` | Salary Advances, Insurance Claims and Balance |
| `communication` | Chat, Announcements, Notifications, Company Documents |
| `settings` | Change Password screen |
| `auth` | Login and logout |
| `navigation` | Sidebar: every link, for the logged-in role |
| `excel` | QA test cases from the Excel workbook |
| `unit` | Internal checks (no browser) |

### Useful options
| option | what it does |
|---|---|
| `--env staging` | environment: `dev`, `staging`, `demo`, `live` |
| `--role admin` | log in as this role (default `user`). Pages the role can't see are skipped |
| `--headless` | run without showing the browser window (faster; good for servers) |
| `-n 3` | run 3 browsers in parallel (faster; 3 is a good value) |
| `--browser edge` | use Edge or Firefox instead of Chrome |
| `--excel C:\path\file.xlsx` | run a different Excel workbook, e.g. a draft |
| `--fresh-login` | forget saved logins and log in again |
| `-m "not login_attempt"` | skip the tests that send extra logins (wrong password, logout) |
| `--confirm-live mypeoplehub.com` | required for live runs |

Examples:
```powershell
pytest --env staging --headless -n 3                  # full run, fast
pytest --env staging --role admin tests/people        # People module as admin
pytest tests/excel --env demo -k "Payroll"            # Excel cases of one sheet on demo
```

### Without activating the environment
`.\.venv\Scripts\python -m pytest ...` works the same as `pytest ...` after activating.

### What the result words mean
| result | meaning |
|---|---|
| **passed** | as expected |
| **failed** | something differs from what was expected. See the report for details and a screenshot |
| **skipped** | not run, with a reason, e.g. no credentials, page not in this role's menu, or a data-changing test on a read-only environment |
| **xfailed** | a known app bug (section 9) still happens. Expected, not a new problem |
| **xpassed** | a known bug seems fixed. Tell the developers so the test can be updated |
| **rerun** | a browser hiccup; the test was retried once automatically |

---

## Running from VS Code

Everything above can also be done from **Visual Studio Code**. The project ships with ready-made VS Code settings in the `.vscode/` folder.

### First time
1. Install VS Code and open the project: **File > Open Folder... >** `D:\Aava\hris-selenium-automation`. Open the folder itself, not a single file.
2. When VS Code offers the **recommended extensions** (Python, Python Debugger), click **Install**.
3. If the `.venv` folder doesn't exist yet: **Terminal > Run Task... > HRIS: Setup (create .venv and install)**.
4. Make sure VS Code uses the project's Python: **Ctrl+Shift+P > Python: Select Interpreter >** the one in `.venv`. It is usually picked automatically.
5. Fill in your credentials in `.env.<env>` (section 1). You can edit these files in VS Code; never commit them.

### Option 1: tasks (recommended for QA)
**Terminal > Run Task...** (or **Ctrl+Shift+P > Tasks: Run Task**), then pick one:

| task | what it does |
|---|---|
| **HRIS: Run tests** | asks for the environment, what to run (everything, quick check, Excel cases, sidebar, one module, ...) and how (fast hidden browsers, or a visible browser to watch) |
| **HRIS: Run tests matching a name** | type part of a test name or an Excel Case ID, e.g. `TaxCalculator`, `PAY-101` |
| **HRIS: Run Excel cases of one sheet** | pick a sheet (module) of the Excel workbook |
| **HRIS: Run tests on LIVE (confirmation required)** | read-only live run; you must type `mypeoplehub.com` to confirm |
| **HRIS: Open HTML report** | opens `reports/<env>/report.html` in your browser |
| **HRIS: Open results folder** | opens `reports/<env>/` (Excel results, screenshots) in Explorer |
| **HRIS: Create / refresh Excel workbooks** | updates the dropdowns; keeps your rows |
| **HRIS: Setup (create .venv and install)** | one-time installation |

The output appears in VS Code's terminal panel. "Run tests" is also the default test task: **Ctrl+Shift+P > Tasks: Run Test Task**.

### Option 2: the Testing panel
Click the **flask icon** in the left bar. VS Code lists every test, grouped by folder, file and test, and each **Excel row** appears as its own test under `tests/excel`.
- **Run** one test, a file or a whole module with the ▷ button next to it. Right-click > **Debug Test** runs it step by step.
- A green tick or red cross shows the result. Click a failed test to see why.
- **Environment:** the Testing panel uses **dev**. To change it, edit `.vscode/settings.json`:
  ```json
  "python.testing.pytestArgs": ["--env=staging"]
  ```
  then click **Refresh Tests** (the circular arrow at the top of the panel).
- **After editing the Excel workbook**, save it and click **Refresh Tests** so new rows appear.
- **Live** can't be run from the Testing panel on purpose. Use the LIVE task.
- Tests run one at a time with a visible browser here. For a fast full run, use the **HRIS: Run tests** task.

### Option 3: the terminal
**Terminal > New Terminal** (or **Ctrl+`**) opens PowerShell with the project's Python already active. Every `pytest ...` command from section 2 works there as-is.

### Debugging (for developers)
**Run and Debug** panel (**Ctrl+Shift+D**):
- **Debug: current test file**: runs the open test file; asks for the environment.
- **Debug: Excel case by ID**: runs one Excel row, e.g. `PAY-101`.

Click left of a line number to set a breakpoint. Execution pauses there, so you can inspect values while the browser stays open.

---

## 3. QA test cases in Excel

QA testers write test cases and expected results in an Excel workbook. **No coding needed.**

**Where:** `test_data/<env>/expected_results.xlsx`, one workbook per environment, because each environment has different data (employees, balances, ...).

### The workbook
| sheet | contents |
|---|---|
| **How to use** | the full guide, inside Excel |
| one sheet per module | Dashboard, People, Attendance & Leaves, Payroll, ... Each row is one test case |
| **Pages** | every screen you can use, with its tabs, columns and buttons |

New workbooks start with a "Page loads" row for every screen. The dev workbook also has worked examples (Description column, "example" in Notes). Hover over a column header in Excel to see what to write there.

### Writing a test case
Each row is run in this order:
**open Page → select Tab → Search → click Open → fill Fill Fields → click Click → run the Check**

| column | what to write | example |
|---|---|---|
| Run | Y to run, N to skip | Y |
| Case ID | your unique ID | PAY-010 |
| Description | what it checks | Annual income is salary x months |
| Role | which login (empty = user) | admin |
| Page | screen name from the dropdown (or a URL path) | Tax Calculator |
| Tab | tab to select (optional) | Leave Balance |
| Search | text for the search box (optional) | Sick |
| Open | button to click first, e.g. to open a form (optional) | Apply Leave |
| Fill Fields | `Label=Value` pairs, label as shown on screen | Monthly Salary=50000; No of Months=12 |
| Click | button(s) to click after filling (optional) | Calculate |
| Check | what to verify (dropdown) | Field value |
| Target | which row or field the check is about | Total Annual Income |
| Expected | the expected result | 600,000 |
| Changes Data | Y if the case creates or changes data | N |

**Check types**

| Check | Target | Expected |
|---|---|---|
| Page loads | | (empty): screen opens without login redirect, blank page or error |
| Text visible / Text not visible | | the text |
| Heading | | the heading |
| Columns / Tabs / Buttons | | `Name; Name; Name` |
| Row exists | which row: `Leave Type=Sick Leave; Start Date=2026-12-31` | values in that row (optional): `Status=Approved` |
| Row not exists | which row: `Status=Rejected` | (empty) |
| Row count | which rows (optional): `Status=Approved` | `>=1` |
| Field value | field label: `Total Annual Income` | `600,000` |
| Message | | `Total annual SSF amount must be greater than 0` |
| URL contains | | `tab=leave-balance` |

**Writing Expected values**

| you write | it passes when the screen shows |
|---|---|
| `600,000` or `600000` | that value (numbers are compared as numbers; upper/lower case is ignored) |
| `>=1`  `>5`  `<10`  `<=3` | a number in that range |
| `!= Rejected` | anything except that |
| `contains: Approved` | text containing it |
| `starts with: 2026` | text starting with it |
| `any` / `empty` | some value / no value |

Several items go in one cell separated by `;`.

### Running the Excel cases
**Save the workbook first.** Then:
```powershell
pytest tests/excel --env staging                      # all cases
pytest tests/excel --env staging -k "Payroll"         # one sheet
pytest tests/excel --env staging -k "PAY-010"         # one case
pytest tests/excel --env staging --excel C:\Users\me\draft.xlsx   # try a draft file
```

### Results
After the run, a **copy of the workbook with results** is saved as
`reports/<env>/expected_results_RESULT_<date>_<time>.xlsx`:
- **Summary sheet:** counts per module (passed / failed / skipped).
- **Result** column on every row: green = PASSED, red = FAILED, grey = SKIPPED or NOT RUN.
- **Actual** column: what the screen showed. **Details**: why it failed, e.g. `'Total Annual Income': expected '700,000', got '600,000'`.

Your own workbook is never changed.

### Rules to know
- **Data-changing rows:** on live and demo, rows with **Changes Data = Y** are skipped automatically, and so are rows that click Save / Submit / Apply Now / Create / Delete / Approve / Reject / Send / Update. On dev and staging they run, so only use them with a test account.
- **Missing screens:** if the row's role can't see the page in its menu, the row is skipped, not failed.
- **New screens:** a screen not in the **Pages** list can be given as a URL path, e.g. `/home/leave`.
- **Date fields:** the app's date pickers are custom, so filling dates is best-effort.
- **Mistakes in a row** (unknown page or check, duplicate Case ID, missing `=`) show up as FAILED with a plain explanation.

### Creating or updating workbooks
```powershell
python -m tools.excel_template --env staging            # create test_data/staging/expected_results.xlsx
python -m tools.excel_template --env staging --refresh  # update dropdowns + Pages sheet, keeps your rows
python -m tools.excel_template --all --refresh          # every environment
```
Run `--refresh` after developers add new screens, so the dropdowns include them.

---

## 4. Reading the results

Each environment has its own results folder, `reports/<env>/`:

| file | what |
|---|---|
| `report.html` | open in a browser. Every test with pass/fail, the environment, URL and role, and a screenshot for each failure |
| `expected_results_RESULT_*.xlsx` | Excel cases with results (section 3) |
| `screenshots/` | a screenshot of the screen at the moment each test failed |
| `allure-results/` | data for Allure: `allure serve reports/staging/allure-results` |

Each run overwrites `report.html`. The Excel result files keep a date and time in their names, so older ones are kept.

---

## 5. Environments and the live lock

| env | URL | rules |
|---|---|---|
| dev | https://hrisdevfev2.ndplhrm.com | everything allowed |
| staging | https://hrisstagefev2.ndplhrm.com | everything allowed |
| demo | https://demo.mypeoplehub.com | **read-only** (clients see this data) |
| live | https://mypeoplehub.com | **locked**: must be confirmed; always read-only; no extra logins |

**Read-only** means tests that would create or change data are skipped. All built-in tests are read-only anyway; this matters for Excel rows with Changes Data = Y.

### Live is locked
Nobody can run tests against live by mistake. Without confirmation, a live run stops immediately:
```
ERROR: BLOCKED: 'live' points at the LIVE system (mypeoplehub.com). Live runs must be confirmed on purpose
```
To run on live, type the live host name:
```powershell
pytest --env live --confirm-live mypeoplehub.com --headless
```
For automated pipelines (CI), set the variable `HRIS_CONFIRM_LIVE=mypeoplehub.com` as a pipeline secret.

- **Checks the real address:** pointing dev or staging at the live URL is blocked too.
- **Never saved in files:** the confirmation is not read from any `.env` file, so it can't be left switched on.
- **Fixed rules:** on live, read-only and no extra logins are always on, whatever the settings files say.
- **Covers scripts:** the lock is also inside the login and page-opening code, so scripts that bypass pytest are blocked.
- **Protected hosts** are listed in `PROTECTED_HOSTS` in `config/config.py`. `tests/unit/test_live_guard.py` fails if the lock ever stops working.

### Where settings come from
Later sources win:
1. `config/environments/<env>.env`: URL, rules and login limits. Shared in git; **no passwords here.**
2. `.env.<env>`: your credentials for that environment. Private, not in git.
3. Windows or pipeline environment variables, e.g. `TEST_ENV=staging`, `TEST_ROLE=admin`, `USER_PASSWORD=...` (handy for CI secrets).

Settings in `config/environments/<env>.env`:

| setting | meaning |
|---|---|
| `BASE_URL` | address of the environment |
| `READ_ONLY` | `true` = skip data-changing tests |
| `ALLOW_EXTRA_LOGINS` | `false` = skip the wrong-password and logout tests |
| `PROTECTED` | `true` = needs live confirmation (always on for live) |
| `HEADLESS`, `BROWSER`, `EXPLICIT_WAIT` | browser defaults; `EXPLICIT_WAIT` is the seconds to wait for a screen element |
| `LOGIN_MIN_INTERVAL`, `LOGIN_MAX_RETRIES`, `LOGIN_RETRY_BACKOFF`, `AUTH_CACHE_TTL_MINUTES` | login rate-limit protection (section 6) |

**Adding an environment:** copy `config/environments/staging.env` to `config/environments/<name>.env`, set `BASE_URL`, create `.env.<name>` with credentials, and run `python -m tools.excel_template --env <name>`. Then use `pytest --env <name>`.

---

## 6. Login rate limit

The server limits how often you can log in, so the tests are careful:
- **Login once, reuse it:** after a successful login, the session is saved in `.auth/<env>/<role>.json` and reused for 30 minutes. A full run normally logs in **once per role**.
- **Spacing:** at least 15 seconds between login attempts (30 on live), even with `-n 3`.
- **Backoff:** if the server says "too many attempts", the tests wait 60 s, then 120 s, then 240 s, and retry.
- **Extra logins:** only the `login_attempt` tests send them (one wrong-password check, one login and logout). Skip them with `-m "not login_attempt"`. They never run on live.
- **New credentials:** if you change credentials or a saved login stops working, run once with `--fresh-login`.

---

## 7. Troubleshooting

| problem | fix |
|---|---|
| `pytest` is not recognized | activate the environment: `.\.venv\Scripts\Activate.ps1` |
| "running scripts is disabled" | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Everything is **skipped** with "No credentials for role" | fill in `.env.<env>` (section 1) |
| `ERROR: BLOCKED ... LIVE system` | expected: add `--confirm-live mypeoplehub.com` if you really mean live |
| `ERROR: BASE_URL is empty` | set `BASE_URL` in `config/environments/<env>.env` |
| `Unknown environment 'x'` | use `dev`, `staging`, `demo` or `live`, or add an environment (section 5) |
| Login fails | check username and password in `.env.<env>`, then run with `--fresh-login` |
| Waits a long time at login | the rate-limit backoff is working. Wait, or try again later |
| Chrome opens and closes immediately / driver errors | update Chrome; the matching driver is downloaded automatically (needs internet) |
| Random timeouts with `-n 4` or more | use `-n 3` or fewer; each worker is a full browser |
| An Excel row says "No field labelled ..." | use the label exactly as shown on screen, without the `*` |
| An Excel row says "Unknown page" | pick the name from the **Pages** sheet, or use a URL path like `/home/leave` |
| Excel changes not picked up | save the workbook before running. In the VS Code Testing panel, also click **Refresh Tests** |
| VS Code Testing panel is empty | select the `.venv` interpreter (Ctrl+Shift+P > Python: Select Interpreter), then Refresh Tests. Errors are shown in **Output > Python Test Log** |
| VS Code Testing panel shows **BLOCKED** | `python.testing.pytestArgs` in `.vscode/settings.json` points at live. Set it back to dev or staging and use the LIVE task instead |
| VS Code task fails with "python.exe not found" | run the task **HRIS: Setup (create .venv and install)** first |

---

## 8. For developers

### Project layout
```
config/
  config.py                   settings per environment, credentials, LIVE LOCK (PROTECTED_HOSTS)
  environments/<env>.env      URL + rules per environment (no secrets)
.env.<env>                    credentials (git-ignored)
pages/
  base_page.py                waits, click/type, text locators (texts may be tuples of variants)
  app_page.py                 base for logged-in pages; declares HEADING/MENU/TABS/COLUMNS/BUTTONS; problems()
  components/                 sidebar, header, tabs, data_table: shared by all modules
  modules/<module>.py         one file per sidebar module, one class per screen, PAGES list
  registry.py                 all pages by module; names used in Excel
  generic.py                  generic actions: fill by label, click by text, read table as rows
  health.py                   generic page health: login redirect, blank page, error messages
  login_page.py
tests/
  <module>/                   module tests (smoke + functional)
  navigation/                 sidebar discovery and click-through
  excel/                      runs the Excel workbook
  auth/                       login and logout
  unit/                       no-browser tests (Excel rules, live lock)
  helpers.py                  open_page(), check_page(): skip pages not in the role's menu
test_data/<env>/expected_results.xlsx    QA test cases
tools/excel_template.py       builds/refreshes the workbooks
utils/
  auth.py                     throttled, cached, rate-limit-aware login (all logins go through here)
  excel_cases.py              reads cases, compares expected/actual, writes result workbook
  sessions.py, driver_factory.py, data_reader.py
conftest.py                   options (--env, --role, --confirm-live, --excel, ...), fixtures, safety gates, reports
.vscode/                      shared VS Code setup: Testing panel, tasks, debug configurations
```

### Design rules
- **Never hardcode** an environment, URL or account. Use `Config` and `--env` / `--role`.
- **All logins go through `utils/auth.py`** (throttle + cache). Never log in directly in a test.
- **Open pages with `open_page(app, PageClass)`**, so pages missing from a role's menu are skipped.
- **Mark data-changing tests** with `@pytest.mark.writes_data`, and tests that send extra logins with `@pytest.mark.login_attempt`.
- **Check structure, not company data** (exact leave types, names), unless the test is an Excel case for a specific environment.
- **Shared browser:** the `app` fixture is one logged-in browser shared by all tests in a file. Use `driver` for a fresh anonymous one.

### Adding a screen
1. Add a class in `pages/modules/<module>.py` with `PATH`, `HEADING`, `MENU` and, where relevant, `TABS`, `COLUMNS`, `BUTTONS`. Add it to the file's `PAGES` list. Any text can be a tuple of accepted spellings, e.g. `("My Absenteeism", "My Absenteesim")`.
2. That alone gives it a smoke test and a menu test. Add functional tests in `tests/<module>/`.
3. Run `python -m tools.excel_template --all --refresh` so QA can pick it in Excel.

### Markers
| marker | meaning |
|---|---|
| `smoke` | quick checks: pages open with the right layout |
| `excel` | test case from the Excel workbook |
| `writes_data` | changes data: skipped where `READ_ONLY=true` |
| `login_attempt` | sends extra logins: skipped where `ALLOW_EXTRA_LOGINS=false` |

---

## Handover: open items

Status at handover:
- **Tested:** all of this was built and tested on **dev** with a user-role account; that account has since been removed.
- **Not yet run:** staging, demo and live.
- **Credentials:** all `.env.*` files are empty.

To do, in this order:
1. **Credentials:** fill in `.env.staging` (and the other environments) with test accounts: user, and admin if available.
2. **First staging run:** `pytest --env staging --headless -n 3`. Expect some failures where staging differs from dev (headings, menus, data). Adjust the page definitions in `pages/modules/` or the Excel rows.
3. **Dev Excel examples:** the rows marked "example" in `test_data/dev/expected_results.xlsx` use the old account's data (e.g. Sick Leave on 2026-12-31 approved). Update them for the new account, or delete them.
4. **Admin role:** run `pytest --env staging --role admin tests/navigation`. Its menu-coverage test lists admin screens that have no page definition yet. Add them (section 8, "Adding a screen"), then run `python -m tools.excel_template --all --refresh`.
5. **Data-creating tests** (apply leave, approve, ...): agree on a disposable test account first, and mark such tests `writes_data` / Excel "Changes Data = Y".
6. **Version control:** the folder is not a git repository yet. `.gitignore` already keeps credentials (`.env.*`), saved logins (`.auth/`) and reports out.
7. **Optional:**
   - support filling date pickers from Excel;
   - test Edge and Firefox;
   - pin library versions in `requirements.txt`;
   - schedule nightly runs in CI (use the `HRIS_CONFIRM_LIVE` variable only for an approved live job);
   - report the app issues below to the developers.

## 9. Known issues found in the app

Found on dev with the user role. Tests for these are marked "xfail" and report **xpassed** once a bug is fixed.
- **My Leaves search** does not filter the list (Enter or Apply Filter). Search on Company Documents works.
- **After logout**, opening a protected page shows a blank page at `/` instead of the login form. No data is shown; `app_state` is left in the browser's storage.
- **Profile menu > Facilities** redirects to the Dashboard about a second after opening. This may be intended when nothing is assigned.
- **Typos:** heading "My Absenteesim", menu "Performace Reports", button "Save Pre-approved OT Configuartion".
- **Tab accessibility:** on some tab strips (e.g. My Leaves), `aria-selected` stays on the previous tab.
- **Forced password change:** after login, the dev test account landed on Settings > Change Password.
