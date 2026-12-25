import re

from selenium.webdriver.common.by import By

from pages.app_page import AppPage


class DashboardPage(AppPage):
    PATH = "/home/dashboard"
    MENU = ("Dashboard",)
    BUTTONS = ("Apply Leave", "Reimbursement Claim", "Advance Request")
    GREETING = (By.XPATH, "//h1[starts-with(normalize-space(),'Good ')] | //h2[starts-with(normalize-space(),'Good ')]"
                          " | //h3[starts-with(normalize-space(),'Good ')] | //h4[starts-with(normalize-space(),'Good ')]")
    WIDGETS = ("Application Status", "Training Overview", "My Leaves", "My Payroll")

    def wait_loaded(self):
        super().wait_loaded()
        self.find(self.GREETING)
        return self

    def greeting(self) -> str:
        return self.text_of(self.GREETING).strip()

    def greeting_ok(self) -> bool:
        return bool(re.match(r"Good (Morning|Afternoon|Evening), \S+", self.greeting()))

    def missing_widgets(self) -> list[str]:
        return [w for w in self.WIDGETS if not self.is_visible(self.heading_locator(w), timeout=2)]
