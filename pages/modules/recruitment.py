from pages.app_page import AppPage

G = "Recruitment & Onboarding"


class VacancyRequestsPage(AppPage):
    PATH = "/home/vacancy-request"
    HEADING = "My Vacancy Requests"
    MENU = (G, "Vacancy Requests")
    COLUMNS = ("Job Title", "No. of Vacancies", "Required Date", "Application Deadline", "Status")
    BUTTONS = ("Create New Vacancy", "Apply Filter", "Column", "Export")


class OnboardingCandidatesPage(AppPage):
    PATH = "/home/onboarding-candidates"
    HEADING = "My Onboarding Candidates"
    MENU = (G, "Reports", "Onboarding Candidates")
    COLUMNS = ("Designation", "Candidate Name", "Job Title", "Email", "Status")
    BUTTONS = ("Filter", "Column", "Export")


PAGES = [VacancyRequestsPage, OnboardingCandidatesPage]
