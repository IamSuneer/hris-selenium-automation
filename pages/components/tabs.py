"""Tab strips inside the page content. Covers Bootstrap `.nav-link` tabs and `role=tab` buttons."""
from selenium.webdriver.common.by import By

from pages.base_page import IN_CONTENT, BasePage, alternatives, text_is

_TAB = ("(contains(concat(' ',normalize-space(@class),' '),' nav-link ') or @role='tab')"
        f" and {IN_CONTENT}")


class Tabs(BasePage):
    TAB = (By.XPATH, f"//*[{_TAB}]")

    def names(self) -> list[str]:
        return [e.text.strip() for e in self.find_all_visible(self.TAB) if e.text.strip()]

    def active(self) -> str:
        """Name of the selected tab. The `active` class wins: some tabs in the app leave
        aria-selected="true" on the previously selected tab (see README known issues)."""
        tabs = [e for e in self.find_all_visible(self.TAB) if e.text.strip()]
        for e in tabs:
            if "active" in (e.get_attribute("class") or "").split():
                return e.text.strip()
        for e in tabs:
            if e.get_attribute("aria-selected") == "true":
                return e.text.strip()
        return ""

    def select(self, name):
        """Click a tab (name may be a tuple of accepted variants) and wait until it is active."""
        self.click((By.XPATH, f"//*[{_TAB} and {text_is(name)}]"))
        self.wait.until(lambda d: self.active() in alternatives(name))
        return self
