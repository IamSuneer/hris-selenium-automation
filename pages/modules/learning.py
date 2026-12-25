from pages.app_page import AppPage


class TrainingsPage(AppPage):
    PATH = "/home/training"
    HEADING = "My Trainings"
    MENU = ("Learning & Development", "My Trainings")
    COLUMNS = ("Title", "Training Date", "Trainer", "Attendee")
    BUTTONS = ("Filter", "Column", "Export")


PAGES = [TrainingsPage]
