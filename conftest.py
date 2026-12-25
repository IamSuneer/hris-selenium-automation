"""Pytest fixtures and hooks.

Command-line options
  --env dev|staging|demo|live   which environment to test (default: TEST_ENV or dev)
  --role user|admin|...         which role the module tests run as (default: user)
  --browser chrome|firefox|edge, --headless, --fresh-login

Fixtures
  app                 ONE logged-in browser (as --role) shared by all tests in a test file
  user_app/admin_app  same, for a fixed role
  driver              fresh anonymous browser per test
  login_as(role)      factory: makes `driver` logged in as role (throttled + cached)

Markers with environment safety
  writes_data     creates/changes records -> skipped where READ_ONLY=true (live, demo)
  login_attempt   sends extra logins      -> skipped where ALLOW_EXTRA_LOGINS=false (live)
"""
import base64
from datetime import datetime

import allure
import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from config.config import Config, LiveNotConfirmed, available_envs
from utils import auth
from utils import excel_cases
from utils.sessions import logged_in_driver, new_driver


def pytest_addoption(parser):
    parser.addoption("--env", action="store", default=None,
                     help=f"environment to test: {' | '.join(available_envs())} (default: TEST_ENV or dev)")
    parser.addoption("--role", action="store", default=None,
                     help="role the module tests run as, e.g. user | admin (default: TEST_ROLE or user)")
    parser.addoption("--browser", action="store", default=None,
                     help="chrome | firefox | edge (overrides BROWSER)")
    parser.addoption("--headless", action="store_true", default=False, help="Run the browser headless")
    parser.addoption("--confirm-live", action="store", default=None, metavar="HOST",
                     help="required to run against live: type the live host, e.g. --confirm-live mypeoplehub.com")
    parser.addoption("--excel", action="store", default=None,
                     help="Excel test-case workbook to run (default: test_data/<env>/expected_results.xlsx)")
    parser.addoption("--fresh-login", action="store_true", default=False,
                     help="Ignore cached sessions for this environment and log in again")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    try:
        Config.load(config.getoption("--env"), config.getoption("--role"))
        Config.confirm_live(config.getoption("--confirm-live"))
        Config.validate()
    except (ValueError, LiveNotConfirmed) as e:
        raise pytest.UsageError(str(e)) from None
    if config.getoption("--excel"):
        from pathlib import Path
        excel_cases.OVERRIDE_PATH = Path(config.getoption("--excel")).resolve()
        if not excel_cases.OVERRIDE_PATH.exists():
            raise pytest.UsageError(f"--excel file not found: {excel_cases.OVERRIDE_PATH}")
    # Keep each environment's results apart: reports/<env>/...
    if getattr(config.option, "htmlpath", None):
        config.option.htmlpath = str(Config.REPORTS_DIR / "report.html")
    if getattr(config.option, "allure_report_dir", None):
        config.option.allure_report_dir = str(Config.REPORTS_DIR / "allure-results")
    if hasattr(config, "stash"):
        try:
            from pytest_metadata.plugin import metadata_key
            config.stash[metadata_key].update(
                {"Environment": Config.ENV_LABEL, "Base URL": Config.BASE_URL, "Role": Config.ROLE,
                 "Read only": str(Config.READ_ONLY)})
        except Exception:  # noqa: BLE001 - metadata is nice-to-have
            pass


def pytest_report_header(config):
    lines = [f"HRIS environment: {Config.ENV_LABEL} ({Config.ENV})  {Config.BASE_URL}",
             f"role: {Config.ROLE}   read-only: {Config.READ_ONLY}   extra logins: {Config.ALLOW_EXTRA_LOGINS}"]
    if Config.is_live():
        lines.insert(0, f"!!! LIVE RUN CONFIRMED ({Config.HOST}): read-only, no extra logins !!!")
    return lines


def pytest_sessionstart(session):
    if hasattr(session.config, "workerinput"):
        return
    if session.config.getoption("--fresh-login"):
        auth.clear_cached_session()
    allure_dir = Config.REPORTS_DIR / "allure-results"
    allure_dir.mkdir(parents=True, exist_ok=True)
    (allure_dir / "environment.properties").write_text(
        f"Environment={Config.ENV_LABEL}\nBase.URL={Config.BASE_URL}\nRole={Config.ROLE}\n"
        f"Read.only={Config.READ_ONLY}\n", encoding="utf-8")


def pytest_collection_modifyitems(config, items):
    for item in items:
        case = getattr(getattr(item, "callspec", None), "params", {}).get("case")
        if case is not None:
            item.user_properties.append(("excel_ref", case.ref))
        if Config.READ_ONLY and item.get_closest_marker("writes_data"):
            item.add_marker(pytest.mark.skip(reason=f"{Config.ENV} is read-only (READ_ONLY=true)"))
        if not Config.ALLOW_EXTRA_LOGINS and item.get_closest_marker("login_attempt"):
            item.add_marker(pytest.mark.skip(reason=f"extra logins disabled on {Config.ENV}"))


_new_driver = new_driver


def _require(role):
    if not Config.has_credentials(role):
        pytest.skip(f"No credentials for role '{role}' in {Config.ENV} "
                    f"(set {role.upper()}_USERNAME/{role.upper()}_PASSWORD in .env.{Config.ENV})")


@pytest.fixture
def driver(request):
    drv = _new_driver(request.config)
    yield drv
    drv.quit()


@pytest.fixture
def login_as(driver):
    """Factory: login_as("admin") -> driver logged in as that role."""
    def _login(role: str):
        _require(role)
        return auth.login_as(driver, role)
    return _login


@pytest.fixture
def admin_driver(login_as):
    return login_as("admin")


@pytest.fixture
def user_driver(login_as):
    return login_as("user")


def _shared_session(request, role):
    _require(role)
    return logged_in_driver(request.config, role)


@pytest.fixture(scope="module")
def app(request):
    """Logged-in browser for the role chosen with --role (default user)."""
    drv = _shared_session(request, Config.ROLE)
    yield drv
    drv.quit()


@pytest.fixture(scope="module")
def user_app(request):
    drv = _shared_session(request, "user")
    yield drv
    drv.quit()


@pytest.fixture(scope="module")
def admin_app(request):
    drv = _shared_session(request, "admin")
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return
    drv = next((v for v in getattr(item, "funcargs", {}).values() if isinstance(v, WebDriver)), None)
    if drv is None:
        return

    try:
        png = drv.get_screenshot_as_png()
    except Exception:  # noqa: BLE001 - browser may already be gone
        return
    Config.SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in item.name)[:120]
    (Config.SCREENSHOTS_DIR / f"{safe}_{stamp}.png").write_bytes(png)

    allure.attach(png, name=item.name, attachment_type=allure.attachment_type.PNG)
    html_plugin = item.config.pluginmanager.getplugin("html")
    if html_plugin is not None:
        extras = getattr(report, "extras", [])
        extras.append(html_plugin.extras.png(base64.b64encode(png).decode()))
        report.extras = extras


# ---------- Excel test case results ----------

def pytest_runtest_logreport(report):
    props = dict(report.user_properties)
    ref = props.get("excel_ref")
    if not ref or report.outcome == "rerun":
        return
    actual, details = props.get("excel_actual", ""), props.get("excel_details", "")
    if report.skipped and report.when in ("setup", "call"):
        reason = report.longrepr[2] if isinstance(report.longrepr, tuple) else str(report.longrepr)
        excel_cases.record(ref, "SKIPPED", actual, reason.removeprefix("Skipped: "))
    elif report.failed:
        crash = getattr(getattr(report, "longrepr", None), "reprcrash", None)
        msg = details or (crash.message if crash else str(report.longrepr)[-600:])
        excel_cases.record(ref, "FAILED" if report.when == "call" else "ERROR", actual, msg)
    elif report.when == "call" and report.passed:
        excel_cases.record(ref, "PASSED", actual, "")


def pytest_sessionfinish(session):
    if hasattr(session.config, "workerinput"):
        return
    session.config._excel_result = excel_cases.write_results()


def pytest_terminal_summary(terminalreporter, config):
    out = getattr(config, "_excel_result", None)
    if out:
        terminalreporter.write_sep("-", f"Excel results: {out}")
