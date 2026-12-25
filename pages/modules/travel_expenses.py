from pages.app_page import AppPage
from pages.modules.payroll import PAYROLL_TABS


class TravelRequestsPage(AppPage):
    PATH = "/home/travel-request"
    HEADING = "My Travel Requests"
    MENU = ("Travel & Expenses", "My Travel Requests")
    COLUMNS = ("Employee Name", "Request Date", "Purpose", "Start Date", "End Date", "Status")
    BUTTONS = ("Create New Travel Request", "Apply Filter", "Column", "Export")


class TravelClaimsPage(AppPage):
    """Lives on the payroll screen, Reimbursement tab."""
    PATH = "/home/payroll?tab=reimbursement"
    HEADING = "My Salary Slip"   # the payroll screen keeps its title on every tab
    MENU = ("Travel & Expenses", "My Travel Claims")
    TABS = PAYROLL_TABS
    COLUMNS = ("Claim Type", "Claim Date", "Amount", "Status")
    BUTTONS = ("Reimbursement Claim", "Apply Filter", "Column", "Export")


PAGES = [TravelRequestsPage, TravelClaimsPage]
