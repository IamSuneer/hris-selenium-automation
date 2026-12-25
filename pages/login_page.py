"""HRIS login page: /auth/login (Angular)."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import Config
from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = "/auth/login"

    USERNAME = (By.ID, "userName")
    PASSWORD = (By.CSS_SELECTOR, "input[name='password'][type='password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "form button[type='submit']")
    SHOW_PASSWORD = (By.CSS_SELECTOR, "form span.passBtn")
    FORGOT_PASSWORD = (By.CSS_SELECTOR, "a[href='/auth/forgotpassword']")
    # Toasts / inline errors. Tighten once the real error markup is known.
    MESSAGES = (By.CSS_SELECTOR,
                ".toast-message, .toast-container .toast, [role='alert'], .alert, .invalid-feedback, .error-message")

    def fill(self, username: str, password: str):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        return self

    def is_login_enabled(self) -> bool:
        return self.find(self.LOGIN_BUTTON).is_enabled()

    def submit(self, timeout: float | None = None) -> str:
        """Click Login and wait for an outcome. Returns 'ok', 'rate_limited' or 'failed'.

        Do not call this directly in tests: go through utils.auth so the login throttle applies.
        """
        self.click(self.LOGIN_BUTTON)
        try:
            WebDriverWait(self.driver, timeout or Config.EXPLICIT_WAIT).until(
                lambda d: self.is_logged_in() or self.is_rate_limited() or self.messages())
        except TimeoutException:
            pass
        if self.is_logged_in():
            return "ok"
        return "rate_limited" if self.is_rate_limited() else "failed"

    def is_logged_in(self) -> bool:
        return "/auth/" not in self.driver.current_url

    def is_rate_limited(self) -> bool:
        text = " ".join(self.messages()).lower()
        try:
            text += " " + self.driver.find_element(By.TAG_NAME, "body").text.lower()
        except Exception:
            pass
        return any(p in text for p in Config.RATE_LIMIT_PATTERNS)

    def messages(self) -> list[str]:
        return [e.text.strip() for e in self.driver.find_elements(*self.MESSAGES)
                if e.is_displayed() and e.text.strip()]

    def open_forgot_password(self):
        self.click(self.FORGOT_PASSWORD)
        self.wait.until(EC.url_contains("/auth/forgotpassword"))
