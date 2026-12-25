import allure
import pytest

from config.config import Config
from pages.components.header import Header
from pages.modules.dashboard import DashboardPage
from utils import auth


@allure.feature("Login")
@pytest.mark.login_attempt
@allure.title("User can log out and can no longer open protected pages")
def test_logout(driver):
    if not Config.has_credentials("user"):
        pytest.skip("No user credentials")
    # Fresh login that is NOT cached, so logging out doesn't kill the shared session other tests use.
    auth.login_as(driver, "user", use_cache=False, save=False)
    DashboardPage(driver).open()
    Header(driver).logout()
    assert "/auth/login" in driver.current_url
    stored = driver.execute_script("return Object.keys(localStorage).filter(k => /currentUser|loggedInUser/.test(k))")
    assert not stored, f"user data left in localStorage after logout: {stored}"

    driver.get(Config.BASE_URL + DashboardPage.PATH)
    page = DashboardPage(driver)
    page.wait.until(lambda d: "/home/" not in d.current_url)
    assert not page.is_visible(page.GREETING, timeout=3), "dashboard content visible after logout"

    if "/auth/login" not in driver.current_url:
        pytest.xfail(f"Known issue: after logout, protected pages go to a blank page "
                     f"({driver.current_url}) instead of the login form")
