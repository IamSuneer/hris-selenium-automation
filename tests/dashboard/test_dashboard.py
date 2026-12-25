import allure
import pytest

from pages.components.header import Header
from pages.modules.dashboard import DashboardPage
from tests.helpers import open_page, check_page


@allure.feature("Dashboard")
class TestDashboard:

    @pytest.mark.smoke
    def test_dashboard_loads(self, app):
        check_page(app, DashboardPage)

    @allure.title("Greeting shows time of day and the user's name")
    def test_greeting(self, app):
        page = open_page(app, DashboardPage)
        assert page.greeting_ok(), page.greeting()
        assert Header(app).profile_name() in page.greeting()

    @allure.title("Dashboard widgets are shown")
    def test_widgets(self, app):
        page = open_page(app, DashboardPage)
        assert not page.missing_widgets()


@allure.feature("Header")
class TestHeader:

    @allure.title("Profile menu shows user info and account links")
    def test_profile_menu(self, app):
        open_page(app, DashboardPage)
        items = Header(app).profile_menu_items()
        for expected in ("My Profile", "Logout"):   # other entries vary by role/environment
            assert any(expected in i for i in items), f"'{expected}' not in {items}"

    @allure.title("Employee search suggests matching employees")
    def test_employee_search(self, app):
        open_page(app, DashboardPage)
        header = Header(app)
        name = header.profile_name().split()[0]
        app.find_element("tag name", "body").send_keys("\ue00c")  # Esc closes the menu
        results = header.search_employee(name)
        assert any(name.lower() in r.lower() for r in results), results
