import allure
import pytest

from pages.modules import attendance_leaves as al
from tests.helpers import check_page, smoke_params


@allure.feature("Attendance & Leaves")
@allure.story("Over Time & Substitutes")
class TestOverTime:

    @pytest.mark.smoke
    @smoke_params(al.OT_PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)
