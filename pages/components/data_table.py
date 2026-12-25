"""The list/grid used on almost every module page: search box, Filter, Column, Export, pagination."""
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import IN_CONTENT, BasePage, button

EMPTY_TEXTS = ("Record(s) not found", "No Data Found", "No Trainings Created Yet.")


class DataTable(BasePage):
    HEADERS = (By.XPATH, f"//table//thead//th[{IN_CONTENT}]")
    ROWS = (By.XPATH, f"//table/tbody/tr[{IN_CONTENT}]")
    SEARCH = (By.XPATH, f"//input[(@id='searchKeyword' or @id='search' or starts-with(@placeholder,'Search'))"
                        f" and not(@id='typeahead-employee-search') and {IN_CONTENT}]")
    PAGE_SIZE = (By.CSS_SELECTOR, "select[name='mytable_length']")
    COLUMN_BUTTON = button("Column")
    # the checkboxes themselves are styled invisible (opacity 0); their labels are what users see
    COLUMN_MENU = (By.CSS_SELECTOR, ".dropdown-menu.show label")
    EXPORT_BUTTON = button("Export")

    def wait_loaded(self):
        """Headers rendered and the table body present (it may legitimately be empty)."""
        self.wait.until(lambda d: self.find_all_visible(self.HEADERS))
        self.wait.until(lambda d: d.find_elements(By.XPATH, "//table/tbody"))
        return self

    def headers(self) -> list[str]:
        return [h.text.strip() for h in self.find_all_visible(self.HEADERS) if h.text.strip()]

    def rows(self) -> list[list[str]]:
        """Visible data rows as lists of cell texts. Retries if the table re-renders mid-read."""
        for _ in range(3):
            try:
                rows = []
                for tr in self.find_all_visible(self.ROWS):
                    cells = [td.text.strip() for td in tr.find_elements(By.TAG_NAME, "td")]
                    if cells and not any(t in " ".join(cells) for t in EMPTY_TEXTS):
                        rows.append(cells)
                return rows
            except StaleElementReferenceException:
                continue
        return []

    def is_empty(self) -> bool:
        body = self.driver.find_element(By.TAG_NAME, "body").text
        return any(t in body for t in EMPTY_TEXTS) and not self.rows()

    def has_search(self) -> bool:
        return bool(self.find_all_visible(self.SEARCH))

    def search(self, text: str):
        box = self.find(self.SEARCH)
        box.clear()
        box.send_keys(text, Keys.ENTER)
        return self

    def has_button(self, text: str) -> bool:
        return bool(self.find_all_visible(button(text)))

    def column_options(self) -> list[str]:
        """Open the Column chooser and return the available column names (closes it again)."""
        self.click(self.COLUMN_BUTTON)
        self.wait.until(lambda d: self.find_all_visible(self.COLUMN_MENU))
        names = [e.text.strip() for e in self.find_all_visible(self.COLUMN_MENU) if e.text.strip()]
        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        return names
