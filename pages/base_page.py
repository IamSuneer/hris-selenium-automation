"""Common actions shared by all page objects. Uses explicit waits only."""
import logging

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import Config

log = logging.getLogger(__name__)

# Elements that belong to the page body, not the top header or the left sidebar.
IN_CONTENT = "not(ancestor::header) and not(ancestor::nav[contains(@class,'sidebar')])"


def alternatives(text) -> tuple[str, ...]:
    """A UI text may be given as one string or a tuple of accepted variants (spelling that differs
    between environments, a typo that may get fixed, ...)."""
    return (text,) if isinstance(text, str) else tuple(text)


def text_is(text) -> str:
    """XPath predicate: normalised text equals `text` or any of its alternatives."""
    return "(" + " or ".join(f"normalize-space()={_xpath_str(t)}" for t in alternatives(text)) + ")"


def label(text) -> str:
    return " / ".join(alternatives(text))


def by_text(text, tags: str = "*") -> tuple:
    """Locator for an element in the page body whose text is exactly `text` (or an alternative)."""
    return By.XPATH, f"//{tags}[{text_is(text)} and {IN_CONTENT}]"


def button(text) -> tuple:
    return By.XPATH, (f"//button[{text_is(text)} and {IN_CONTENT}]"
                      f" | //a[@role='button' and {text_is(text)} and {IN_CONTENT}]")


def _xpath_str(s: str) -> str:
    if "'" not in s:
        return f"'{s}'"
    return "concat('" + "', \"'\", '".join(s.split("'")) + "')"


class BasePage:
    PATH = "/"

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)

    def open(self):
        Config.assert_target_allowed()   # second line of defence for scripts that skip pytest
        url = Config.BASE_URL + self.PATH
        log.info("Opening %s", url)
        self.driver.get(url)
        self.wait_ready()
        return self

    def wait_ready(self):
        self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    def find(self, locator, timeout: float | None = None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.visibility_of_element_located(locator))

    def find_all_visible(self, locator) -> list:
        """Visible matches. Retries when Angular re-renders the list while we read it."""
        for _ in range(3):
            try:
                return [e for e in self.driver.find_elements(*locator) if e.is_displayed()]
            except StaleElementReferenceException:
                continue
        return []

    def wait_url_settled(self, quiet: float = 3.0) -> str:
        """Wait until the URL has not changed for `quiet` seconds (client-side redirects)."""
        import time
        last, since, deadline = self.current_url, time.time(), time.time() + Config.EXPLICIT_WAIT
        while time.time() < deadline and time.time() - since < quiet:
            time.sleep(0.3)
            if self.current_url != last:
                last, since = self.current_url, time.time()
        return last

    def stable_texts(self, locator, settle: float = 0.7) -> list[str]:
        """Texts of visible matches once the list stops growing (lists render in chunks)."""
        import time
        self.wait.until(lambda d: self.find_all_visible(locator))
        prev, deadline = None, time.time() + Config.EXPLICIT_WAIT
        while time.time() < deadline:
            cur = [e.text.strip() for e in self.find_all_visible(locator) if e.text.strip()]
            if cur and cur == prev:
                return cur
            prev = cur
            time.sleep(settle)
        return prev or []

    def click(self, locator):
        log.info("Click %s", locator)
        el = self.wait.until(EC.element_to_be_clickable(locator))
        try:
            el.click()
        except Exception:  # noqa: BLE001 - overlapping sticky header etc.
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", el)

    def type(self, locator, text: str):
        log.info("Type into %s", locator)
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def text_of(self, locator) -> str:
        return self.find(locator).text

    def is_visible(self, locator, timeout: float | None = None) -> bool:
        try:
            self.find(locator, timeout)
            return True
        except TimeoutException:
            return False

    @property
    def title(self) -> str:
        return self.driver.title

    @property
    def current_url(self) -> str:
        return self.driver.current_url
