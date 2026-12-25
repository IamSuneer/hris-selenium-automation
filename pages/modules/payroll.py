from selenium.webdriver.common.by import By

from pages.app_page import AppPage
from pages.base_page import button

PAYROLL_TABS = ("Payroll", "Reimbursement", "Advance Request", "Tax Slab Details")


class SalarySlipPage(AppPage):
    PATH = "/home/payroll?tab=payroll"
    HEADING = "My Salary Slip"
    MENU = ("Payroll", "My Salary Slip")
    TABS = PAYROLL_TABS
    COLUMNS = ("Fiscal Year (Start)", "Fiscal Year (End)", "Month", "Payslip")
    BUTTONS = ("Reimbursement Claim", "Advance Request", "Column", "Export")
    # tab name -> ?tab= value in the URL
    TAB_QUERY = {"Payroll": "payroll", "Reimbursement": "reimbursement", "Advance Request": "advance-request"}


class TaxCalculatorPage(AppPage):
    PATH = "/home/tax-calculator"
    HEADING = "My Tax Calculator"
    MENU = ("Payroll", "Tax Calculator")
    BUTTONS = ("Calculate", "Reset")

    FISCAL_YEAR = (By.CSS_SELECTOR, "select[formcontrolname='fiscal_year']")
    MARITAL_STATUS = (By.CSS_SELECTOR, "select[formcontrolname='tax_payer_m_status']")
    GENDER = (By.CSS_SELECTOR, "select[formcontrolname='gender']")
    MONTHLY_SALARY = (By.CSS_SELECTOR, "input[formcontrolname='monthly_salary']")
    MONTHS = (By.CSS_SELECTOR, "input[formcontrolname='nummonths']")
    SSF = (By.CSS_SELECTOR, "input[formcontrolname='annual_ssf_deduction']")
    TOTAL_INCOME = (By.ID, "total-annual-income")
    TOTAL_DEDUCTIONS = (By.ID, "total-annual-deductions")
    CALCULATE = button("Calculate")
    RESET = button("Reset")
    ERRORS = (By.CSS_SELECTOR, ".input-label-invalid, .invalid-feedback")

    def errors(self) -> list[str]:
        return [e.text.strip() for e in self.find_all_visible(self.ERRORS) if e.text.strip()]

    def select_options(self, locator) -> list[str]:
        """Options of a <select>; waits for them because some are loaded from the server."""
        return self.stable_texts((locator[0], locator[1] + " option"))


PAGES = [SalarySlipPage, TaxCalculatorPage]
