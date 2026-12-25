import allure
import pytest

from pages.modules.attendance_leaves import MyLeavesPage
from tests.helpers import open_page, check_page


@allure.feature("Attendance & Leaves")
@allure.story("Leaves")
class TestLeaves:

    @pytest.mark.smoke
    def test_my_leaves_loads(self, app):
        check_page(app, MyLeavesPage)

    @allure.title("Leave Balance tab shows balances and updates the URL")
    def test_leave_balance_tab(self, app):
        page = open_page(app, MyLeavesPage)
        page.tabs.select("Leave Balance")
        page.wait.until(lambda d: "tab=leave-balance" in d.current_url)
        headers = page.table.headers()
        missing = [c for c in page.BALANCE_COLUMNS if c not in headers]
        assert not missing, headers

    @pytest.mark.xfail(reason="Known issue: My Leaves search box does not filter the list "
                              "(Enter or Apply Filter); Company Documents search works", strict=False)
    @allure.title("Search filters the leave list")
    def test_search(self, app):
        page = open_page(app, MyLeavesPage)
        page.table.wait_loaded()
        if not page.table.rows():
            pytest.skip("No leave records to search")
        page.table.search("zzz-no-such-leave-zzz")
        page.click(page.APPLY_FILTER)
        page.wait.until(lambda d: page.table.is_empty())

    @allure.title("Column chooser lists optional columns")
    def test_column_chooser(self, app):
        page = open_page(app, MyLeavesPage)
        options = page.table.column_options()
        assert "Leave Type" in options and len(options) > 5, options

    @allure.title("Apply Leave form opens with required fields, and Cancel closes it (nothing submitted)")
    def test_apply_leave_form(self, app):
        page = open_page(app, MyLeavesPage).open_apply_leave()
        assert page.is_visible(page.LEAVE_TYPE)
        assert page.is_visible(page.LEAVE_URGENCY)
        assert page.is_visible(page.LEAVE_FROM)
        # categories are configured per company/environment: just require some choice to exist
        assert page.leave_categories(), "no leave categories offered"
        assert page.is_visible(page.FORM_SUBMIT)
        page.cancel_apply_leave()
