"""Top-level menu items: Chat, Announcements, Notifications, Company Document."""
from selenium.webdriver.common.by import By

from pages.app_page import AppPage
from pages.base_page import button


class ChatPage(AppPage):
    PATH = "/home/chat"
    MENU = ("Chat",)
    MESSAGE_BOX = (By.NAME, "chat_msg")
    SEND = button("Send")
    CONTACTS = (By.CSS_SELECTOR, ".chat-user-wrapper h5")

    def wait_loaded(self):
        super().wait_loaded()
        self.find(self.MESSAGE_BOX)
        return self

    def contact_names(self) -> list[str]:
        return self.stable_texts(self.CONTACTS)


class AnnouncementsPage(AppPage):
    PATH = "/home/announcement"
    HEADING = "Announcements"
    MENU = ("Announcements",)
    FILTERS = ("all", "Notice(s)", "Training(s)")
    SEARCH = (By.CSS_SELECTOR, "input[placeholder='Search announcement...']")
    ITEM_TITLES = (By.CSS_SELECTOR, ".announcement-card h4")

    def item_titles(self) -> list[str]:
        return self.stable_texts(self.ITEM_TITLES)


class NotificationsPage(AppPage):
    PATH = "/home/notification"
    HEADING = "Notifications"
    MENU = ("Notifications",)
    COLUMNS = ("To User", "From User", "Subject", "Message", "Status")
    BUTTONS = ("Column", "Export")


class CompanyDocumentsPage(AppPage):
    PATH = "/home/document-upload"
    HEADING = "Company Documents"
    MENU = ("Company Document",)
    COLUMNS = ("File Names", "Folder", "Date Uploaded", "Uploaded By")
    BUTTONS = ("Folder: All", "Search", "Clear all", "Column")


PAGES = [ChatPage, AnnouncementsPage, NotificationsPage, CompanyDocumentsPage]
