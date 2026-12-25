from pages.app_page import AppPage


class AppraisalsPage(AppPage):
    PATH = "/home/appraisal-list"
    HEADING = "My Appraisals"
    MENU = ("Performance", "Appraisals")
    TABS = ("Appraisal", "KPI Review")
    COLUMNS = ("Employee Name", "Appraisal Type", "Appraisal Date", "Status")
    BUTTONS = ("Apply Filter", "Column", "Export")


class PerformanceReportsPage(AppPage):
    PATH = "/home/report/report-categories"
    HEADING = "All Employees Performance Reports"
    MENU = ("Performance", "Reports", ("Performance Reports", "Performace Reports"))   # dev typo "Performace"


class FeedbackReportsPage(AppPage):
    PATH = "/home/report/feedback"
    HEADING = "My Feedback Reports"
    MENU = ("Performance", "Reports", "Feedback Reports")
    COLUMNS = ("Employee Name", "Calendar Title", "Calendar Type", "Comments")
    BUTTONS = ("Filter", "Column", "Export")


PAGES = [AppraisalsPage, PerformanceReportsPage, FeedbackReportsPage]
