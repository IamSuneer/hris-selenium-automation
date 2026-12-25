"""Shared helpers used by every module's tests.

Pages are only tested where they exist: if the logged-in role's sidebar (in the chosen
environment) has no link to a page, its tests are SKIPPED, not failed. So the same suite runs on
dev / staging / demo / live and for any role, each one testing what it actually has.
"""
import allure
import pytest

from config.config import Config
from pages.app_page import AppPage
from pages.components.sidebar import Sidebar
from pages.modules.dashboard import DashboardPage


def page_id(page_cls) -> str:
    return page_cls.__name__.removesuffix("Page")


def smoke_params(pages):
    return pytest.mark.parametrize("page_cls", pages, ids=page_id)


def menu_links(driver) -> dict[str, str]:
    """{menu text: href} from this session's sidebar. Read once per browser, then cached."""
    if not hasattr(driver, "_hris_menu"):
        DashboardPage(driver).open()
        driver._hris_menu = Sidebar(driver).links()
    return driver._hris_menu


def is_available(driver, page_cls: type[AppPage]) -> bool:
    if not page_cls.MENU:          # not a sidebar page (profile, settings): always reachable
        return True
    hrefs = set(menu_links(driver).values())
    if "?" in page_cls.PATH:
        return page_cls.PATH in hrefs
    return page_cls.PATH in {h.split("?")[0] for h in hrefs}


def require_available(driver, page_cls):
    if not is_available(driver, page_cls):
        role = getattr(driver, "hris_role", Config.ROLE)
        pytest.skip(f"{page_id(page_cls)} is not in the menu for role '{role}' on {Config.ENV}")


def open_page(driver, page_cls):
    """Skip if the page isn't available here, else open it and wait until it has loaded."""
    require_available(driver, page_cls)
    return page_cls(driver).open()


def check_page(driver, page_cls):
    """Open the page and assert it matches its declaration (heading, tabs, columns, buttons)."""
    allure.dynamic.title(f"{page_id(page_cls)} page loads with expected layout")
    page = open_page(driver, page_cls)
    problems = page.problems()
    assert not problems, f"{page_cls.__name__} ({page_cls.PATH}) on {Config.ENV}:\n  - " + "\n  - ".join(problems)
    return page
