import allure
import pytest

from pages.modules import attendance_leaves as al
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Attendance & Leaves")
@allure.story("Reports")
class TestAttendanceReports:

    @pytest.mark.smoke
    @smoke_params(al.REPORT_PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @pytest.mark.parametrize("tab", ["Late In", "Early Out", "Summary"])
    def test_late_in_early_out_tabs(self, app, tab):
        allure.dynamic.title(f"Late In / Early Out report tab '{tab}'")
        page = open_page(app, al.LateInEarlyOutReportPage)
        page.tabs.select(tab)
        assert page.tabs.active() == tab
