"""Top header: employee search, language, notifications and the profile menu (logout)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class Header(BasePage):
    ROOT = (By.ID, "header")
    BRAND = (By.CSS_SELECTOR, "#header .brand-name")
    EMPLOYEE_SEARCH = (By.ID, "typeahead-employee-search")
    SEARCH_RESULTS = (By.CSS_SELECTOR, "ngb-typeahead-window .dropdown-item, ngb-typeahead-window button")
    PROFILE_TOGGLE = (By.ID, "dropdownBasic1")
    PROFILE_MENU = (By.CSS_SELECTOR, ".profile-dropdown-menu.show")
    PROFILE_NAME = (By.CSS_SELECTOR, ".profile-dropdown-menu .user-info__detail .title")
    PROFILE_ROLE = (By.CSS_SELECTOR, ".profile-dropdown-menu .user-info__detail .subtitle")
    MENU_ITEMS = (By.CSS_SELECTOR, ".profile-dropdown-menu .dropdown-item")
    LOGOUT = (By.XPATH, "//div[contains(@class,'profile-dropdown-menu')]//button[normalize-space()='Logout']")
    LANGUAGE = (By.CSS_SELECTOR, "#header .language-menu .dropdown-toggle")

    def brand(self) -> str:
        return self.text_of(self.BRAND)

    def open_profile_menu(self):
        if not self.is_visible(self.PROFILE_MENU, timeout=0.5):
            self.click(self.PROFILE_TOGGLE)
        self.find(self.PROFILE_MENU)
        return self

    def profile_name(self) -> str:
        self.open_profile_menu()
        return self.text_of(self.PROFILE_NAME).strip()

    def profile_menu_items(self) -> list[str]:
        self.open_profile_menu()
        return [e.text.strip() for e in self.find_all_visible(self.MENU_ITEMS) if e.text.strip()]

    def logout(self):
        self.open_profile_menu()
        self.click(self.LOGOUT)
        self.wait.until(EC.url_contains("/auth/login"))

    def search_employee(self, text: str) -> list[str]:
        self.type(self.EMPLOYEE_SEARCH, text)
        try:
            self.wait.until(lambda d: self.find_all_visible(self.SEARCH_RESULTS))
        except Exception:  # noqa: BLE001
            return []
        return [e.text.strip() for e in self.find_all_visible(self.SEARCH_RESULTS)]
