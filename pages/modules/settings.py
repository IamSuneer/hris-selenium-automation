from selenium.webdriver.common.by import By

from pages.app_page import AppPage


class ChangePasswordPage(AppPage):
    """Profile menu > Setting. Tests only inspect this form; they never submit it."""
    PATH = "/home/settings"
    EXPECTED_PATH = "/home/settings/change-password"
    HEADING = "Settings"
    BUTTONS = ("Apply Now", "Cancel")
    OLD_PASSWORD = (By.CSS_SELECTOR, "input[formcontrolname='oldPassword'], input[name='oldPassword'], #oldPassword")
    NEW_PASSWORD = (By.CSS_SELECTOR, "input[formcontrolname='newPassword'], input[name='newPassword'], #newPassword")
    CONFIRM_PASSWORD = (By.CSS_SELECTOR, "input[formcontrolname='confirm_password'], input[name='confirm_password'], #confirm_password")


PAGES = [ChangePasswordPage]
