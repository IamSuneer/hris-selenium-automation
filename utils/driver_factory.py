"""Creates WebDriver instances. Selenium Manager (Selenium 4.6+) downloads drivers automatically."""
from selenium import webdriver

from config.config import Config


def create_driver(browser: str | None = None, headless: bool | None = None):
    browser = (browser or Config.BROWSER).lower()
    headless = Config.HEADLESS if headless is None else headless

    if browser == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-notifications")
        driver = webdriver.Chrome(options=options)
    elif browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
        driver.set_window_size(1920, 1080)
    elif browser == "edge":
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        driver = webdriver.Edge(options=options)
    else:
        raise ValueError(f"Unsupported browser: {browser}")

    driver.implicitly_wait(Config.IMPLICIT_WAIT)
    return driver
