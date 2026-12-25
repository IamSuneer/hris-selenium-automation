import allure
import pytest

from config.config import Config
from pages.home_page import HomePage
from pages.login_page import LoginPage
from utils import auth
from utils.data_reader import load_json


@allure.feature("Login")
class TestLoginPage:
    """UI checks that never submit the form, so they don't count against the login rate limit."""

    @pytest.mark.smoke
    @allure.title("Login page shows username, password and a disabled Login button")
    def test_login_page_elements(self, driver):
        page = LoginPage(driver).open()
        assert page.is_visible(page.USERNAME)
        assert page.is_visible(page.PASSWORD)
        assert not page.is_login_enabled(), "Login should be disabled while the form is empty"

    @allure.title("Login button enables once both fields are filled")
    def test_login_button_enables(self, driver):
        page = LoginPage(driver).open()
        page.fill("someone@example.com", "Password123")
        assert page.is_login_enabled()

    @allure.title("Forgot password link opens the reset page")
    def test_forgot_password_link(self, driver):
        page = LoginPage(driver).open()
        page.open_forgot_password()
        assert "/auth/forgotpassword" in page.current_url

    @allure.title("Root URL redirects anonymous users to the login page")
    def test_root_redirects_to_login(self, driver):
        driver.get(Config.BASE_URL + "/")
        LoginPage(driver).find(LoginPage.USERNAME)
        assert "/auth/login" in driver.current_url


@allure.feature("Login")
class TestAuthentication:
    """These hit the real login endpoint. They go through the throttle in utils/auth.py."""

    @pytest.mark.smoke
    @pytest.mark.parametrize("role", list(Config.USERS))
    def test_role_can_log_in(self, login_as, role):
        allure.dynamic.title(f"'{role}' can log in")
        driver = login_as(role)
        assert HomePage(driver).is_loaded(), f"Still on {driver.current_url}"

    @pytest.mark.login_attempt
    @pytest.mark.parametrize("data", load_json("login_data.json"), ids=lambda d: d["case"])
    def test_invalid_login(self, driver, data):
        allure.dynamic.title(f"Invalid login: {data['case']}")
        result = auth.ui_login(driver, data["username"], data["password"])
        if result == "rate_limited":
            pytest.skip("Server is rate limiting logins; rerun later")
        assert result == "failed"
        assert "/auth/login" in driver.current_url
        if data.get("expected"):
            assert any(data["expected"].lower() in m.lower() for m in LoginPage(driver).messages())
