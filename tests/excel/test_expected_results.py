"""Runs the QA test cases written in Excel: test_data/<env>/expected_results.xlsx.

One Excel row = one test. Steps run in this order:
  open Page -> select Tab -> Search -> click Open buttons -> Fill Fields -> click Click buttons -> Check
"""
import time

import allure
import pytest

from config.config import Config
from pages.base_page import BasePage, button
from pages.components.tabs import Tabs
from pages.generic import FieldNotFound, GenericPage
from pages.health import page_problems
from pages.registry import find_page
from tests.helpers import require_available
from utils import excel_cases as xl
from utils.sessions import logged_in_driver


def pytest_generate_tests(metafunc):
    if "case" not in metafunc.fixturenames:
        return
    params = []
    for c in xl.load_cases():
        marks = [pytest.mark.excel]
        if not c.run:
            marks.append(pytest.mark.skip(reason="Run = N in Excel"))
        if c.writes_data:
            marks.append(pytest.mark.writes_data)
        params.append(pytest.param(c, id=c.test_id, marks=marks))
    if not params:
        params = [pytest.param(None, id="no-test-cases", marks=pytest.mark.skip(
            reason=f"No Excel test cases at {xl.workbook_path()}. "
                   f"Create the workbook with: python -m tools.excel_template --env {Config.ENV}"))]
    metafunc.parametrize("case", params)


@pytest.fixture(scope="module")
def sessions(request):
    """One logged-in browser per role, created when a row first needs it."""
    drivers = {}

    def get(role):
        if role not in drivers:
            if not Config.has_credentials(role):
                pytest.skip(f"No credentials for role '{role}' in {Config.ENV}")
            drivers[role] = logged_in_driver(request.config, role)
        return drivers[role]

    yield get
    for d in drivers.values():
        d.quit()


@pytest.fixture
def case_driver(case, sessions):
    return sessions(case.role or Config.ROLE)


def _poll(fn, timeout=None, interval=0.5):
    """Re-evaluate fn() until it returns (True, ...) or time runs out; returns the last result."""
    deadline = time.time() + (Config.EXPLICIT_WAIT if timeout is None else timeout)
    while True:
        result = fn()
        if result[0] or time.time() >= deadline:
            return result
        time.sleep(interval)


def test_excel_case(case, case_driver, request):
    allure.dynamic.feature(case.sheet)
    allure.dynamic.title(f"{case.case_id}: {case.description or case.check}")
    if case.problems:
        pytest.fail("Excel row needs fixing: " + "; ".join(case.problems), pytrace=False)

    driver, g = case_driver, GenericPage(case_driver)

    def note(actual="", details=""):
        request.node.user_properties.append(("excel_actual", str(actual)[:500]))
        if details:
            request.node.user_properties.append(("excel_details", str(details)[:1000]))

    def fail(msg, actual=""):
        note(actual, msg)
        pytest.fail(msg, pytrace=False)

    # ---- steps ----
    page_cls = find_page(case.page)
    try:
        with allure.step(f"Open '{case.page}'"):
            if page_cls:
                require_available(driver, page_cls)
                page_cls(driver).open()
            elif case.page.startswith("/"):
                driver.get(Config.BASE_URL + case.page)
            else:
                fail(f"Unknown page '{case.page}'. Use a name from the 'Pages' sheet, or a URL path like /home/leave")
            g.settle()
        if case.tab:
            with allure.step(f"Tab '{case.tab}'"):
                Tabs(driver).select(case.tab)
                g.settle()
        if case.search:
            with allure.step(f"Search '{case.search}'"):
                g.search(case.search)
        for b in xl.split_list(case.open):
            with allure.step(f"Click '{b}'"):
                g.click_button(b)
        for label, value in xl.split_pairs(case.fill):
            with allure.step(f"Fill '{label}' = '{value}'"):
                g.fill(label, value)
        for b in xl.split_list(case.click):
            with allure.step(f"Click '{b}'"):
                g.click_button(b)
    except FieldNotFound as e:
        fail(str(e))
    except ValueError as e:
        fail(f"Excel format: {e}")
    except Exception as e:  # noqa: BLE001 - report step failures in plain words
        if isinstance(e, (pytest.skip.Exception, pytest.fail.Exception)):
            raise
        fail(f"Step failed: {type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}")

    # ---- check ----
    with allure.step(f"Check '{case.check}' {case.target} -> {case.expected}"):
        ok, actual, details = CHECK_FUNCS[case.check](g, case, page_cls)
    note(actual, "" if ok else details)
    if not ok:
        pytest.fail(details, pytrace=False)


# ---------- checks: each returns (ok, actual, details) ----------

def _page_loads(g, case, page_cls):
    expected = (page_cls.EXPECTED_PATH or page_cls.PATH) if page_cls else case.page
    problems = page_problems(g.driver, expected)
    return (not problems, "; ".join(problems) or "opened OK", "; ".join(problems))


def _text_visible(g, case, _):
    want = case.expected or case.target
    ok, text = _poll(lambda: (xl._norm(want) in xl._norm(g.body_text()), None))
    return ok, "found" if ok else "not found", f"text '{want}' not found on the screen"


def _text_not_visible(g, case, _):
    want = case.expected or case.target
    found = xl._norm(want) in xl._norm(g.body_text())
    return not found, "found" if found else "not found", f"text '{want}' is on the screen but should not be"


def _heading(g, case, _):
    def look():
        heads = [e.text.strip() for e in g.find_all_visible(("css selector", "h1,h2,h3,h4,h5")) if e.text.strip()]
        return any(xl.matches(h, case.expected) for h in heads), heads
    ok, heads = _poll(look)
    return ok, " | ".join(heads[:6]), f"heading '{case.expected}' not found; headings: {heads[:6]}"


def _list_check(kind):
    def check(g, case, _):
        wanted = xl.split_list(case.expected)

        def look():
            if kind == "Columns":
                t = g.table()
                have = t["headers"] if t else []
            elif kind == "Tabs":
                have = Tabs(g.driver).names()
            else:
                have = [w for w in wanted if g.find_all_visible(button(w))]
            missing = [w for w in wanted if not any(xl._norm(w) == xl._norm(h) for h in have)]
            return not missing, (have, missing)
        ok, (have, missing) = _poll(look)
        actual = "; ".join(have) if kind != "Buttons" else f"missing: {'; '.join(missing)}" if missing else "all present"
        return ok, actual, f"missing {kind.lower()}: {missing}" + (f"; found: {have}" if kind != "Buttons" else "")
    return check


def _filtered_rows(g, case):
    g.show_all_rows()
    t = g.table()
    if t is None:
        raise AssertionError("no table on this screen")
    criteria = xl.split_pairs(case.target) if case.target else []
    rows = [r for r in t["rows"] if all(xl.matches(xl.column(r, k), v) for k, v in criteria)]
    return t, rows


def _row_exists(g, case, _):
    try:
        t, rows = _filtered_rows(g, case)
    except (AssertionError, KeyError, ValueError) as e:
        return False, "", str(e).strip("'\"")
    if not rows:
        sample = [" | ".join(f"{k}: {v}" for k, v in list(r.items())[:4]) for r in t["rows"][:3]]
        return False, f"{len(t['rows'])} rows, none match", f"no row with {case.target}. First rows: {sample}"
    if not case.expected:
        return True, f"{len(rows)} matching row(s)", ""
    try:
        wanted = xl.split_pairs(case.expected)
        row = rows[0]
        diffs = [f"{k}: expected '{v}', got '{xl.column(row, k)}'" for k, v in wanted if not xl.matches(xl.column(row, k), v)]
    except (KeyError, ValueError) as e:
        return False, "", str(e).strip("'\"")
    actual = "; ".join(f"{k}={xl.column(row, k)}" for k, _ in wanted)
    return not diffs, actual, "; ".join(diffs)


def _row_not_exists(g, case, _):
    try:
        _, rows = _filtered_rows(g, case)
    except (AssertionError, KeyError, ValueError) as e:
        return False, "", str(e).strip("'\"")
    return not rows, f"{len(rows)} matching row(s)", f"{len(rows)} row(s) match {case.target}, expected none"


def _row_count(g, case, _):
    try:
        _, rows = _filtered_rows(g, case)
    except (AssertionError, KeyError, ValueError) as e:
        if "no table" in str(e) and xl.matches(0, case.expected):
            return True, "0", ""
        return False, "", str(e).strip("'\"")
    n = len(rows)
    return xl.matches(n, case.expected), str(n), f"expected {case.expected} rows, got {n}"


def _field_value(g, case, _):
    try:
        ok, value = _poll(lambda: (xl.matches(g.field_value(case.target), case.expected), g.field_value(case.target)), 5)
    except FieldNotFound as e:
        return False, "", str(e)
    return ok, value, f"'{case.target}': expected '{case.expected}', got '{value}'"


def _message(g, case, _):
    exp = case.expected if any(case.expected.lower().startswith(p) for p in ("contains", "starts with", "=")) \
        else f"contains: {case.expected}"
    ok, msgs = _poll(lambda: (any(xl.matches(m, exp) for m in g.messages()), g.messages()))
    return ok, " | ".join(msgs[:5]) or "no message", f"message '{case.expected}' not shown; messages: {msgs[:5]}"


def _url_contains(g, case, _):
    ok, url = _poll(lambda: (case.expected.lower() in g.current_url.lower(), g.current_url))
    return ok, url, f"URL '{url}' does not contain '{case.expected}'"


CHECK_FUNCS = {
    "Page loads": _page_loads, "Text visible": _text_visible, "Text not visible": _text_not_visible,
    "Heading": _heading, "Columns": _list_check("Columns"), "Tabs": _list_check("Tabs"),
    "Buttons": _list_check("Buttons"), "Row exists": _row_exists, "Row not exists": _row_not_exists,
    "Row count": _row_count, "Field value": _field_value, "Message": _message, "URL contains": _url_contains,
}
assert set(CHECK_FUNCS) == set(xl.CHECKS), "every Check type needs an implementation"
_ = BasePage  # (kept for type hints in future checks)
