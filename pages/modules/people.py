from selenium.webdriver.common.by import By

from pages.app_page import AppPage


class OrgChartPage(AppPage):
    PATH = "/home/employee"
    HEADING = "Organizational Chart (Hierarchy)"
    MENU = ("People", "Org Chart")


class TeamProfilesPage(AppPage):
    PATH = "/home/lead-employee-master"
    HEADING = "Team Profiles"
    MENU = ("People", "Team Profiles")
    COLUMNS = ("Employee Name", "Email", "Gender", "Group")
    BUTTONS = ("Column", "Export")


class MyHistoryPage(AppPage):
    PATH = "/home/report/employee-event-history"
    HEADING = "My History"
    MENU = ("People", "My History")
    COLUMNS = ("Employee Name", "Activity Type", "Activity Date", "Description")
    BUTTONS = ("Filter", "Column", "Export")


class EventCalendarPage(AppPage):
    PATH = "/home/calendar"
    HEADING = "My Organizational Event Calendar"
    MENU = ("People", "My Event Calendar")
    VIEW_BUTTONS = ("Day", "Week", "Month")
    PERIOD_TITLE = (By.CSS_SELECTOR, "h1,h2,h3,h4,h5")

    def view_buttons(self) -> list[str]:
        return [v for v in self.VIEW_BUTTONS if self.tabs.names().count(v) or self.has_button(v)]


class MyCalendarListPage(AppPage):
    PATH = "/home/report/applicable-details"
    HEADING = "My Organizational Event Calendar (List View)"
    MENU = ("People", "My Calendar")
    COLUMNS = ("Title", "Calendar Type", "Is Holiday", "Start Date", "End Date")
    BUTTONS = ("Filter", "Column", "Export")


class MyContractPage(AppPage):
    PATH = "/home/report/employee-contract-status"
    HEADING = "My Contract"
    MENU = ("People", "My Contract")
    COLUMNS = ("Employee Name", "Join Date", "Contract Type", "Status")
    BUTTONS = ("Filter", "Column", "Export")


class ProfilePage(AppPage):
    PATH = "/home/profile"
    HEADING = "Profile"
    TABS = ("Basic Information", "KYC", "Payroll Details", "Education & Experiences",
            "Family Information", "TDS Self Declaration", "Employee Event History", "Resignation")
    SECTIONS = ("Personal Information", "Contact Information", "Emergency Contact")


PAGES = [OrgChartPage, TeamProfilesPage, MyHistoryPage, EventCalendarPage,
         MyCalendarListPage, MyContractPage, ProfilePage]
