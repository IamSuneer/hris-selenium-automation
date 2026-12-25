"""Every page object, grouped by module. Used by the Excel test runner and the template builder."""
from pages.modules import (attendance_leaves, communication, facilities, learning, offboarding, payroll,
                           people, performance, recruitment, settings, travel_expenses)
from pages.modules.dashboard import DashboardPage

# Module name (= Excel sheet name) -> page classes
MODULES = {
    "Dashboard": [DashboardPage],
    "People": people.PAGES,
    "Attendance & Leaves": attendance_leaves.PAGES,
    "Payroll": payroll.PAGES,
    "Travel & Expenses": travel_expenses.PAGES,
    "Performance": performance.PAGES,
    "Learning & Development": learning.PAGES,
    "Recruitment & Onboarding": recruitment.PAGES,
    "Offboarding": offboarding.PAGES,
    "Facilities & Inventory": facilities.PAGES,
    "Communication": communication.PAGES,
    "Settings": settings.PAGES,
}


def all_pages() -> list[tuple[str, type]]:
    return [(module, page) for module, pages in MODULES.items() for page in pages]


def find_page(name: str):
    """Page class by its Excel name (case-insensitive), or None."""
    key = " ".join(str(name).split()).lower()
    for _, page in all_pages():
        if page.display_name().lower() == key:
            return page
    return None


def _check_unique():
    names = [p.display_name().lower() for _, p in all_pages()]
    dupes = {n for n in names if names.count(n) > 1}
    assert not dupes, f"Page names must be unique for Excel, duplicates: {dupes}"


_check_unique()
