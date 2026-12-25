"""Landing page after login. Add real locators (menu, profile, logout) once explored."""
from pages.base_page import BasePage


class HomePage(BasePage):
    PATH = "/"

    def is_loaded(self) -> bool:
        return "/auth/" not in self.current_url
