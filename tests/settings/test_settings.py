import allure
import pytest

from pages.modules.settings import ChangePasswordPage
from tests.helpers import open_page, check_page


@allure.feature("Settings")
class TestSettings:

    @pytest.mark.smoke
    def test_settings_loads(self, app):
        check_page(app, ChangePasswordPage)

    @allure.title("Change password form has old/new/confirm fields, masked")
    def test_change_password_fields(self, app):
        page = open_page(app, ChangePasswordPage)
        for loc in (page.OLD_PASSWORD, page.NEW_PASSWORD, page.CONFIRM_PASSWORD):
            assert page.find(loc).get_attribute("type") == "password"
