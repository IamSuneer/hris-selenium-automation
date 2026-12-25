from selenium.webdriver.common.by import By

from pages.app_page import AppPage
from pages.base_page import button

G = "Attendance & Leaves"


# ---- Attendance ----
class MyAttendancePage(AppPage):
    PATH = "/home/attendance"
    EXPECTED_PATH = "/home/attendance?tab=attendance"
    HEADING = "My Attendance"
    MENU = (G, "Attendance", "My Attendance")
    TABS = ("Attendance", "Adjustment", "Attendance Summary")
    COLUMNS = ("Employee Name", "Date", "Check In Time", "Check Out Time")
    BUTTONS = ("Request Attendance Adjustment", "Apply Filter", "Column", "Export")


class LateInEarlyOutRequestsPage(AppPage):
    PATH = "/home/late-arrival-notes"
    HEADING = "Late In / Early Out Requests"
    MENU = (G, "Attendance", "My Late In / Early Out Requests")
    COLUMNS = ("Employee", "Date", "Remarks", "Status")
    BUTTONS = ("Filter", "Column", "Export")


class WebAttendancePage(AppPage):
    PATH = "/home/web-attendance"
    HEADING = "My Web Attendance Requests"
    MENU = (G, "Attendance", "My Web Attendance")
    COLUMNS = ("Employee Name", "Date", "In Time", "Out Time", "Status")
    BUTTONS = ("Filter", "Column", "Export")


# ---- Leaves ----
class MyLeavesPage(AppPage):
    PATH = "/home/leave"
    EXPECTED_PATH = "/home/leave?tab=leave"
    HEADING = "My Leaves"
    MENU = (G, "Leaves", "My Leaves")
    TABS = ("Leave", "Leave Balance")
    COLUMNS = ("Employee Name", "Leave Type", "Start Date", "End Date", "Status")
    BUTTONS = ("Apply Leave", "Apply Filter", "Column", "Export")
    BALANCE_COLUMNS = ("Leave Type", "Total Allocation Unit", "Leave Taken", "Balance", "Pending")

    # Apply Leave side panel
    APPLY_LEAVE = button("Apply Leave")
    APPLY_FILTER = button("Apply Filter")
    LEAVE_FORM = (By.XPATH, "//form[.//*[@id='leave-type']]")
    LEAVE_TYPE = (By.ID, "leave-type")
    LEAVE_URGENCY = (By.ID, "leave-urgency-type")
    LEAVE_FROM = (By.ID, "start_datetime")
    LEAVE_CATEGORIES = (By.CSS_SELECTOR, "input[name='leave_category_id'] + label")
    FORM_CANCEL = (By.XPATH, "//form[.//*[@id='leave-type']]//button[normalize-space()='Cancel']")
    FORM_SUBMIT = (By.XPATH, "//form[.//*[@id='leave-type']]//button[normalize-space()='Apply Now']")

    def open_apply_leave(self):
        self.click(self.APPLY_LEAVE)
        self.find(self.LEAVE_FORM)
        return self

    def leave_categories(self) -> list[str]:
        return self.stable_texts(self.LEAVE_CATEGORIES)

    def cancel_apply_leave(self):
        self.click(self.FORM_CANCEL)
        self.wait.until(lambda d: not self.find_all_visible(self.LEAVE_FORM))


# ---- Over Time & Substitutes ----
class OtSubstituteRequestsPage(AppPage):
    PATH = "/home/substitute-leave-ot-list"
    HEADING = "My Over Time (OT) & Substitutes Requests"
    MENU = (G, "Over Time & Substitutes", "My Over Time & Substitute Requests")
    COLUMNS = ("Employee Name", "In Date", "Out Date", "Global Approval Status")
    BUTTONS = ("Filter", "Column", "Export")


class OtDetailsPage(AppPage):
    PATH = "/home/report/ot"
    HEADING = "My Over Time (OT) Details"
    MENU = (G, "Over Time & Substitutes", "My Over Time Details")
    COLUMNS = ("Employee Name", "Start Date", "End Date", "Status")
    BUTTONS = ("Filter", "Column", "Export")


class SubstituteDetailsPage(AppPage):
    PATH = "/home/report/substitute-inventory"
    HEADING = "My Substitute Details"
    MENU = (G, "Over Time & Substitutes", "My Substitute Details")
    COLUMNS = ("Employee Name", "Granted Date", "Expiry Date", "Applied Days")
    BUTTONS = ("Filter", "Column", "Export")


class AdvanceOtSettingsPage(AppPage):
    PATH = "/home/lead-pre-approved-ot"
    HEADING = "Advance Over Time (OT) Settings"
    MENU = (G, "Over Time & Substitutes", "Settings", "Advance Over Time Settings")
    COLUMNS = ("Employee", "Date", "Check In", "Check Out")
    # dev has the typo "Configuartion"
    BUTTONS = (("Save Pre-approved OT Configuration", "Save Pre-approved OT Configuartion"),)


# ---- Reports ----
class PresenceReportPage(AppPage):
    PATH = "/home/report/present-employee"
    HEADING = "My Presence"
    MENU = (G, "Reports", "My Presence")
    COLUMNS = ("Employee Name", "Date", "Check In Time", "Check Out Time")
    BUTTONS = ("Filter", "Column", "Export")


class AbsenteeismReportPage(AppPage):
    PATH = "/home/report/absent-employee"
    HEADING = ("My Absenteeism", "My Absenteesim")   # dev has the typo "Absenteesim"
    MENU = (G, "Reports", "My Absenteeism")
    COLUMNS = ("Employee Name", "Date", "Check In Time", "Check Out Time")
    BUTTONS = ("Filter", "Column", "Export")


class PrePostLeaveReportPage(AppPage):
    PATH = "/home/report/pre-post-leave-request"
    HEADING = "My Pre-Post Leave Requests"
    MENU = (G, "Reports", "My Pre-Post Leave Requests")
    TABS = ("Summary", "Post-Leave Request", "Same Day Leave Request", "Pre-Leave Request")
    COLUMNS = ("Year", "Month", "Employee Name", "Pre-Post Status", "Request Count")
    BUTTONS = ("Apply Filter", "Column", "Export")


class LateInEarlyOutReportPage(AppPage):
    PATH = "/home/report/late-in-early-out"
    HEADING = "My Late In / Early Out Report"
    MENU = (G, "Reports", "Late In / Early Out Report")
    TABS = ("Summary", "Late In", "Early Out")
    COLUMNS = ("Department", "Employee Name", "Year", "Month", "Early / Late Status")
    BUTTONS = ("Apply Filter", "Column", "Export")


ATTENDANCE_PAGES = [MyAttendancePage, LateInEarlyOutRequestsPage, WebAttendancePage]
LEAVE_PAGES = [MyLeavesPage]
OT_PAGES = [OtSubstituteRequestsPage, OtDetailsPage, SubstituteDetailsPage, AdvanceOtSettingsPage]
REPORT_PAGES = [PresenceReportPage, AbsenteeismReportPage, PrePostLeaveReportPage, LateInEarlyOutReportPage]
PAGES = ATTENDANCE_PAGES + LEAVE_PAGES + OT_PAGES + REPORT_PAGES
