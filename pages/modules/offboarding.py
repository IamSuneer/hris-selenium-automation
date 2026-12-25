from pages.app_page import AppPage


class MyOffboardingPage(AppPage):
    PATH = "/home/offboarding"
    HEADING = "My Offboarding"
    MENU = ("Offboarding", "My Offboarding")
    COLUMNS = ("Employee ID", "Employee Name", "Type", "Request Submitted On", "Status")
    BUTTONS = ("Filter", "Column", "Export")


PAGES = [MyOffboardingPage]
