import allure
import pytest

from pages.modules import travel_expenses
from tests.helpers import check_page, smoke_params


@allure.feature("Travel & Expenses")
class TestTravelExpenses:

    @pytest.mark.smoke
    @smoke_params(travel_expenses.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)
