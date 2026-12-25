from pages.app_page import AppPage
from pages.modules.payroll import PAYROLL_TABS

G = "Facilities & Inventory"


class SalaryAdvancesPage(AppPage):
    PATH = "/home/payroll?tab=advance-request"
    HEADING = "My Salary Slip"   # shared payroll screen
    MENU = (G, "My Salary Advances")
    TABS = PAYROLL_TABS
    COLUMNS = ("Request Date", "Amount", "Paid", "Status", "Installment Count")
    BUTTONS = ("Advance Request", "Apply Filter", "Column")


class InsuranceClaimsPage(AppPage):
    PATH = "/home/insurance-claim"
    HEADING = "My Insurance Claims"
    MENU = (G, "My Insurance Claims")
    COLUMNS = ("Employee Name", "Patient Name", "Nature Of Illness", "Hospital Name", "Total Claim Amount")
    BUTTONS = ("Create Insurance Claim", "Column", "Export")


class InsuranceBalancePage(AppPage):
    PATH = "/home/report/insurance-claimable-balance"
    HEADING = "My Insurance Balance"
    MENU = (G, "My Insurance Balance")
    COLUMNS = ("Employee Name", "Policy Type", "Coverage Amount", "Claimed Amount", "Available Balance")
    BUTTONS = ("Apply Filter", "Column", "Export")


class AssignedFacilitiesPage(AppPage):
    """Profile menu > Facilities. For this user it currently redirects to the dashboard."""
    PATH = "/home/verify-assigned-facilities?ref=menu"


PAGES = [SalaryAdvancesPage, InsuranceClaimsPage, InsuranceBalancePage]
