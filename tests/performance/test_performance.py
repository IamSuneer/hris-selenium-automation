import allure
import pytest

from pages.modules import performance
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Performance")
class TestPerformance:

    @pytest.mark.smoke
    @smoke_params(performance.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @pytest.mark.parametrize("tab", ["KPI Review", "Appraisal"])
    def test_appraisal_tabs(self, app, tab):
        allure.dynamic.title(f"Appraisals tab '{tab}'")
        page = open_page(app, performance.AppraisalsPage)
        page.tabs.select(tab)
        assert page.tabs.active() == tab
