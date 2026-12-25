"""Sidebar navigation, driven by what the logged-in role actually sees in this environment."""
import warnings

import allure
import pytest

from config.config import Config
from pages.app_page import AppPage
from pages.base_page import BasePage
from pages.health import page_problems
from pages.modules import (attendance_leaves, communication, facilities, learning, offboarding,
                           payroll, people, performance, recruitment, travel_expenses)
from pages.modules.dashboard import DashboardPage
from tests.helpers import menu_links, page_id, require_available

MENU_PAGES = [p for p in (
    [DashboardPage] + people.PAGES + attendance_leaves.PAGES + payroll.PAGES + travel_expenses.PAGES
    + performance.PAGES + learning.PAGES + recruitment.PAGES + offboarding.PAGES + facilities.PAGES
    + communication.PAGES) if p.MENU]


@allure.feature("Navigation")
@pytest.mark.smoke
@allure.title("Sidebar shows at least one module")
def test_sidebar_has_modules(app):
    modules = DashboardPage(app).open().sidebar.top_level_names()
    allure.attach("\n".join(modules), name="modules", attachment_type=allure.attachment_type.TEXT)
    assert modules, "sidebar is empty"


@allure.feature("Navigation")
@pytest.mark.smoke
@allure.title("Every page in the sidebar opens without errors (discovered at runtime)")
def test_every_menu_page_opens(app):
    """No page objects needed: reads this role's sidebar and visits every link. Catches broken
    links, login redirects, blank pages and error messages in any environment."""
    failures = {}
    for text, href in menu_links(app).items():
        with allure.step(f"{text}  ({href})"):
            app.get(Config.BASE_URL + href)
            page = BasePage(app)
            page.wait_ready()
            page.wait_url_settled(quiet=1.5)
            problems = page_problems(app, href)
            if problems:
                failures[f"{text} ({href})"] = problems
    assert not failures, "Pages with problems:\n" + "\n".join(f"  - {k}: {v}" for k, v in failures.items())


@allure.feature("Navigation")
@allure.title("Report sidebar pages that have no page object yet")
def test_menu_coverage(app):
    """Informational: never fails. Lists menu entries that only get the generic health check."""
    uncovered = {t: h for t, h in menu_links(app).items()
                 if not any(is_available_href(p, h) for p in MENU_PAGES)}
    if uncovered:
        msg = "\n".join(f"{t}: {h}" for t, h in uncovered.items())
        allure.attach(msg, name="menu entries without a page object", attachment_type=allure.attachment_type.TEXT)
        warnings.warn(f"{len(uncovered)} menu entries without a page object on {Config.ENV}:\n{msg}")


def is_available_href(page_cls, href) -> bool:
    return page_cls.PATH == href or ("?" not in page_cls.PATH and page_cls.PATH == href.split("?")[0])


@allure.feature("Navigation")
@pytest.mark.parametrize("page_cls", MENU_PAGES, ids=page_id)
def test_menu_navigation(app, page_cls: type[AppPage]):
    allure.dynamic.title(f"Menu click-through: {page_id(page_cls)}")
    require_available(app, page_cls)
    DashboardPage(app).open().sidebar.navigate(*page_cls.MENU)
    page = page_cls(app).wait_loaded()
    expected = page_cls.EXPECTED_PATH or page_cls.PATH
    assert page.current_url.split("://", 1)[-1].split("/", 1)[-1].startswith(expected.lstrip("/"))
