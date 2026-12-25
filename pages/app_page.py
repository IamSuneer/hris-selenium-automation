"""Base for every page behind login. Subclasses only declare what the page should look like."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage, button, label, text_is
from pages.components.data_table import DataTable
from pages.components.header import Header
from pages.components.sidebar import Sidebar
from pages.components.tabs import Tabs


def _present(text, found: list[str]) -> bool:
    from pages.base_page import alternatives
    return any(t in found for t in alternatives(text))


class AppPage(BasePage):
    PATH = "/home/dashboard"
    # Any text below may be a string or a tuple of accepted variants, e.g. ("My Absenteeism", "My Absenteesim").
    HEADING = ""            # visible page heading (h1-h5)
    MENU = ()               # sidebar click path, e.g. ("Payroll", "My Salary Slip")
    TABS = ()               # expected tab names
    COLUMNS = ()            # key table columns that must be visible by default
    BUTTONS = ()            # toolbar/action buttons that must be present
    EXPECTED_PATH = None    # where the app lands if it differs from PATH (redirects, default ?tab=)

    NAME = ""               # name QA uses in Excel; default: last menu entry, else heading

    @classmethod
    def display_name(cls) -> str:
        from pages.base_page import alternatives
        for source in (cls.NAME, cls.MENU[-1] if cls.MENU else "", cls.HEADING):
            if source:
                return alternatives(source)[0]
        return cls.__name__.removesuffix("Page")

    def __init__(self, driver):
        super().__init__(driver)
        self.header = Header(driver)
        self.sidebar = Sidebar(driver)
        self.tabs = Tabs(driver)
        self.table = DataTable(driver)

    def heading_locator(self, text=None):
        text = text or self.HEADING
        return By.XPATH, (f"//*[self::h1 or self::h2 or self::h3 or self::h4 or self::h5]"
                          f"[{text_is(text)} and not(ancestor::nav)]")

    def open(self):
        super().open()
        self.wait_loaded()
        return self

    def wait_loaded(self):
        self.wait.until(lambda d: "/auth/" not in d.current_url and "/home/" in d.current_url)
        if self.EXPECTED_PATH:
            self.wait.until(lambda d: self.EXPECTED_PATH in d.current_url)
        if self.HEADING:
            self.find(self.heading_locator())
        return self

    def has_button(self, text) -> bool:
        return bool(self.find_all_visible(button(text)))

    def problems(self) -> list[str]:
        """Everything that differs from what the page class declares. Empty list = page is OK."""
        issues = []
        path = self.current_url.split(".com", 1)[-1]
        expected = self.EXPECTED_PATH or self.PATH
        if not path.startswith(expected):
            issues.append(f"URL is {path}, expected {expected}")
        if self.HEADING and not self.is_visible(self.heading_locator(), timeout=1):
            issues.append(f"heading '{label(self.HEADING)}' not visible")
        if self.TABS:
            got = self.tabs.names()
            missing = [label(t) for t in self.TABS if not _present(t, got)]
            if missing:
                issues.append(f"missing tabs {missing}; found {got}")
        if self.COLUMNS:
            self.table.wait_loaded()
            try:  # header cells can render after the first one
                self.wait.until(lambda d: all(_present(c, self.table.headers()) for c in self.COLUMNS))
            except TimeoutException:
                pass
            got = self.table.headers()
            missing = [label(c) for c in self.COLUMNS if not _present(c, got)]
            if missing:
                issues.append(f"missing columns {missing}; found {got}")
        missing = [label(b) for b in self.BUTTONS if not self.has_button(b)]
        if missing:
            issues.append(f"missing buttons {missing}")
        return issues
