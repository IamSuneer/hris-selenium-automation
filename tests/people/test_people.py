import allure
import pytest

from pages.modules import people
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("People")
class TestPeople:

    @pytest.mark.smoke
    @smoke_params(people.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @allure.title("Profile shows personal, contact and emergency sections")
    def test_profile_sections(self, app):
        page = open_page(app, people.ProfilePage)
        missing = [s for s in page.SECTIONS if not page.is_visible(page.heading_locator(s), timeout=2)]
        assert not missing

    @pytest.mark.parametrize("tab", ["KYC", "Payroll Details", "Family Information", "Basic Information"])
    def test_profile_tabs_switch(self, app, tab):
        allure.dynamic.title(f"Profile tab '{tab}' can be opened")
        page = open_page(app, people.ProfilePage)
        page.tabs.select(tab)
        assert page.tabs.active() == tab

    @allure.title("Event calendar offers Day / Week / Month views")
    def test_calendar_views(self, app):
        page = open_page(app, people.EventCalendarPage)
        assert page.view_buttons() == list(page.VIEW_BUTTONS)
