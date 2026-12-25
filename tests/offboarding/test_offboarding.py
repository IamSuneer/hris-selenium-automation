import allure
import pytest

from pages.modules import offboarding
from tests.helpers import check_page, smoke_params


@allure.feature("Offboarding")
class TestOffboarding:

    @pytest.mark.smoke
    @smoke_params(offboarding.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)
