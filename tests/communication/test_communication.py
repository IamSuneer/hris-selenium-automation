import allure
import pytest

from pages.modules import communication
from pages.modules.communication import AnnouncementsPage, ChatPage, CompanyDocumentsPage
from tests.helpers import open_page, check_page, smoke_params


@allure.feature("Communication")
class TestCommunication:

    @pytest.mark.smoke
    @smoke_params(communication.PAGES)
    def test_page_loads(self, app, page_cls):
        check_page(app, page_cls)

    @allure.title("Chat lists contacts and has a message box (nothing is sent)")
    def test_chat_contacts(self, app):
        page = open_page(app, ChatPage)
        assert len(page.contact_names()) > 1
        assert page.is_visible(page.SEND)

    @allure.title("Announcements show category filters and items")
    def test_announcements(self, app):
        page = open_page(app, AnnouncementsPage)
        missing = [f for f in page.FILTERS if not page.has_button(f)]
        assert not missing
        assert page.is_visible(page.SEARCH)
        assert page.item_titles()

    @allure.title("Company documents search returns nothing for a nonsense term")
    def test_document_search_no_match(self, app):
        page = open_page(app, CompanyDocumentsPage)
        page.table.wait_loaded()
        page.table.search("zzz-no-such-file-zzz")
        page.wait.until(lambda d: page.table.is_empty())
