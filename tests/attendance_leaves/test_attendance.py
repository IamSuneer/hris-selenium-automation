import allure
import pytest

from pages.modules import attendance_leaves as al
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Attendance & Leaves")
@allure.story("Attendance")
class TestAttendance:

    @pytest.mark.smoke
    @smoke_params(al.ATTENDANCE_PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @pytest.mark.parametrize("tab", ["Adjustment", "Attendance Summary", "Attendance"])
    def test_attendance_tabs(self, app, tab):
        allure.dynamic.title(f"My Attendance tab '{tab}'")
        page = open_page(app, al.MyAttendancePage)
        page.tabs.select(tab)
        assert page.tabs.active() == tab
