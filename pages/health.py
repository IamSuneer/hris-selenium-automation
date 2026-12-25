"""Generic page health check: works on any page without knowing anything about it."""
from selenium.webdriver.common.by import By

ERROR_SELECTORS = ".toast-error, .ngx-toastr.toast-error, .alert-danger, .swal2-icon-error"
ERROR_TEXTS = ("Internal Server Error", "Something went wrong", "Page not found", "404 Not Found",
               "502 Bad Gateway", "503 Service", "Unauthorized", "Access Denied")


def content_text(driver) -> str:
    """Visible text of the page body, without the top header and the sidebar."""
    return driver.execute_script("""
        const root = document.querySelector('#ava-main .main-layout') || document.body;
        let text = root.innerText || '';
        for (const sel of ['header', 'nav.sidebar__nav', '.header-sticky'])
            for (const e of root.querySelectorAll(sel)) text = text.replace(e.innerText || '', '');
        return text.trim();""")


def wait_for_content(driver, timeout: float | None = None) -> str:
    """Wait until the page body has some text (pages fill in after their API calls)."""
    from selenium.common.exceptions import TimeoutException
    from selenium.webdriver.support.ui import WebDriverWait

    from config.config import Config
    try:
        WebDriverWait(driver, timeout or Config.EXPLICIT_WAIT).until(
            lambda d: "/auth/" in d.current_url or len(content_text(d)) >= 5)
    except TimeoutException:
        pass
    return content_text(driver)


def page_problems(driver, expected_path: str | None = None) -> list[str]:
    issues = []
    url = driver.current_url
    path = "/" + url.split("://", 1)[-1].split("/", 1)[-1]
    if "/auth/" in path:
        issues.append(f"redirected to login ({path})")
        return issues
    if expected_path and not path.startswith(expected_path.split("?")[0]):
        issues.append(f"redirected to {path}")
    text = wait_for_content(driver)
    if len(text) < 5:
        issues.append("page is blank")
    errors = [e.text.strip() for e in driver.find_elements(By.CSS_SELECTOR, ERROR_SELECTORS)
              if e.is_displayed() and e.text.strip()]
    if errors:
        issues.append(f"error message shown: {errors[:3]}")
    hits = [t for t in ERROR_TEXTS if t.lower() in text.lower()]
    if hits:
        issues.append(f"error text on page: {hits}")
    return issues
