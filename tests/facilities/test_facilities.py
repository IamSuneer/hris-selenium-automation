import allure
import pytest

from pages.modules import facilities
from pages.modules.facilities import AssignedFacilitiesPage
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Facilities & Inventory")
class TestFacilities:

    @pytest.mark.smoke
    @smoke_params(facilities.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @pytest.mark.xfail(reason="Known issue: profile menu 'Facilities' redirects to the dashboard ~1s after opening "
                              "(may be intended when no facilities are assigned)", strict=False)
    @allure.title("Profile menu > Facilities opens the assigned facilities page")
    def test_assigned_facilities(self, app):
        page = open_page(app, AssignedFacilitiesPage)
        page.wait_url_settled()
        assert "/verify-assigned-facilities" in page.current_url
