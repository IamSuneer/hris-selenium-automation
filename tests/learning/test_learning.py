import allure
import pytest

from pages.modules import learning
from tests.helpers import check_page, smoke_params


@allure.feature("Learning & Development")
class TestLearning:

    @pytest.mark.smoke
    @smoke_params(learning.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)
