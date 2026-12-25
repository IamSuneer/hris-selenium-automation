import allure
import pytest

from pages.modules import payroll
from pages.modules.payroll import SalarySlipPage, TaxCalculatorPage
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Payroll")
class TestPayroll:

    @pytest.mark.smoke
    @smoke_params(payroll.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @pytest.mark.parametrize("tab", ["Reimbursement", "Advance Request", "Payroll"])
    def test_payroll_tabs_update_url(self, app, tab):
        allure.dynamic.title(f"Payroll tab '{tab}' opens and updates the URL")
        page = open_page(app, SalarySlipPage)
        page.tabs.select(tab)
        page.wait.until(lambda d: f"tab={page.TAB_QUERY[tab]}" in d.current_url)


@allure.feature("Payroll")
@allure.story("Tax Calculator")
class TestTaxCalculator:

    @allure.title("Form offers fiscal years, marital status and gender")
    def test_form_options(self, app):
        page = open_page(app, TaxCalculatorPage)
        assert page.select_options(page.FISCAL_YEAR), "no fiscal years"
        assert page.select_options(page.MARITAL_STATUS), "no marital status options"
        assert page.select_options(page.GENDER), "no gender options"

    @allure.title("Calculate without SSF shows a validation message")
    def test_ssf_required(self, app):
        page = open_page(app, TaxCalculatorPage)
        page.type(page.MONTHLY_SALARY, "50000")
        page.type(page.MONTHS, "12")
        page.click(page.CALCULATE)
        page.wait.until(lambda d: page.errors())
        assert any("SSF" in e for e in page.errors()), page.errors()

    @allure.title("Reset clears the entered values")
    def test_reset(self, app):
        page = open_page(app, TaxCalculatorPage)
        page.type(page.MONTHLY_SALARY, "50000")
        page.click(page.RESET)
        page.wait.until(lambda d: page.find(page.MONTHLY_SALARY).get_attribute("value") in ("", "0"))
