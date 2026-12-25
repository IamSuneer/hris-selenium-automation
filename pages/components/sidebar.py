"""Left navigation menu. Groups expand on click; links are real <a href> routes."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage, text_is


class Sidebar(BasePage):
    ROOT = (By.CSS_SELECTOR, "nav.sidebar__nav")
    TOP_ITEMS = (By.CSS_SELECTOR, "ul.sidebar__nav-menu > li.sidebar__nav-item > a .sidebar__nav-text")

    def top_level_names(self) -> list[str]:
        self.find(self.ROOT)
        return [e.get_attribute("textContent").strip() for e in self.driver.find_elements(*self.TOP_ITEMS)]

    def links(self) -> dict[str, str]:
        """All leaf menu entries: {text: href}."""
        self.find(self.ROOT)
        return self.driver.execute_script("""
            const out = {};
            for (const a of document.querySelectorAll('nav.sidebar__nav a.sidebar__nav-link[href^="/"]'))
                out[a.textContent.trim()] = a.getAttribute('href');
            return out;""")

    def _menu_link(self, text):
        return By.XPATH, (f"//nav[contains(@class,'sidebar__nav')]//a[contains(@class,'sidebar__nav-link')]"
                          f"[.//span[{text_is(text)}]]")

    def navigate(self, *path):
        """Click through the menu, e.g. navigate('Attendance & Leaves', 'Leaves', 'My Leaves')."""
        for name in path:
            link = self.wait.until(EC.presence_of_element_located(self._menu_link(name)))
            expanded = link.get_attribute("aria-expanded")
            is_group = link.get_attribute("href") in (None, "javascript:void(0);") or \
                link.get_attribute("href").endswith("javascript:void(0);")
            if is_group and expanded == "true":
                continue
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", link)
        self.wait_ready()
