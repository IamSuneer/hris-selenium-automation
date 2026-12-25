import allure
import pytest

from pages.modules import recruitment
from tests.helpers import check_page, smoke_params


@allure.feature("Recruitment & Onboarding")
class TestRecruitment:

    @pytest.mark.smoke
    @smoke_params(recruitment.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)
