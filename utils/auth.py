"""Rate-limit-aware login with per-role session caching.

- Every real login attempt passes through a cross-process throttle (works with pytest-xdist):
  at least LOGIN_MIN_INTERVAL seconds between any two attempts.
- If the server says we are rate limited, wait LOGIN_RETRY_BACKOFF seconds (doubling) and retry.
- After a successful login the session (cookies + localStorage + sessionStorage) is saved to
  .auth/<role>.json and restored into later browsers, so a run logs in ~once per role.
"""
import json
import logging
import time

from filelock import FileLock
from selenium.webdriver.remote.webdriver import WebDriver

from config.config import Config
from pages.login_page import LoginPage

log = logging.getLogger(__name__)


class RateLimitedError(RuntimeError):
    pass


class LoginFailedError(RuntimeError):
    pass


def _auth_dir():
    Config.AUTH_DIR.mkdir(parents=True, exist_ok=True)
    return Config.AUTH_DIR


# ---------- throttle ----------

def throttle():
    """Block until it is safe to send another login attempt. Shared by all workers."""
    stamp_file = _auth_dir() / "last_login_attempt"
    with FileLock(str(stamp_file) + ".lock"):
        try:
            last = float(stamp_file.read_text())
        except (FileNotFoundError, ValueError):
            last = 0.0
        wait = Config.LOGIN_MIN_INTERVAL - (time.time() - last)
        if wait > 0:
            log.info("Login throttle: waiting %.1fs", wait)
            time.sleep(wait)
        stamp_file.write_text(str(time.time()))


def ui_login(driver: WebDriver, username: str, password: str) -> str:
    """One throttled login attempt through the UI. Returns 'ok' | 'failed' | 'rate_limited'."""
    Config.assert_target_allowed()
    throttle()
    page = LoginPage(driver).open()
    page.fill(username, password)
    return page.submit()


# ---------- session cache ----------

def _state_file(role):
    return _auth_dir() / f"{role}.json"


def _save_state(driver: WebDriver, role: str):
    state = {
        "saved_at": time.time(),
        "url": driver.current_url,
        "cookies": driver.get_cookies(),
        "local": driver.execute_script("return Object.assign({}, window.localStorage);"),
        "session": driver.execute_script("return Object.assign({}, window.sessionStorage);"),
    }
    _state_file(role).write_text(json.dumps(state), encoding="utf-8")


def _load_state(role: str):
    path = _state_file(role)
    if Config.AUTH_CACHE_TTL_MINUTES <= 0 or not path.exists():
        return None
    state = json.loads(path.read_text(encoding="utf-8"))
    if time.time() - state["saved_at"] > Config.AUTH_CACHE_TTL_MINUTES * 60:
        return None
    return state


def _restore_state(driver: WebDriver, state) -> bool:
    Config.assert_target_allowed()
    driver.get(Config.BASE_URL + LoginPage.PATH)  # must be on the domain before setting storage
    for c in state["cookies"]:
        if c.get("sameSite") not in ("Strict", "Lax", "None"):
            c.pop("sameSite", None)
        try:
            driver.add_cookie(c)
        except Exception as e:  # noqa: BLE001 - a bad cookie should not stop the restore
            log.debug("Skip cookie %s: %s", c.get("name"), e)
    driver.execute_script(
        "for (const [k,v] of Object.entries(arguments[0])) localStorage.setItem(k,v);"
        "for (const [k,v] of Object.entries(arguments[1])) sessionStorage.setItem(k,v);",
        state["local"], state["session"])
    driver.get(state["url"])
    time.sleep(1)  # let the SPA route guard run
    return LoginPage(driver).is_logged_in()


def clear_cached_session(role: str | None = None):
    for p in ([_state_file(role)] if role else _auth_dir().glob("*.json")):
        p.unlink(missing_ok=True)


# ---------- public API ----------

def login_as(driver: WebDriver, role: str, use_cache: bool = True, save: bool = True) -> WebDriver:
    """Make `driver` logged in as `role`, reusing a cached session when possible.

    save=False keeps this login out of the cache (use it before logging out, so the shared
    cached session is not the one that gets invalidated).
    """
    username, password = Config.credentials(role)
    if not (username and password):
        raise LoginFailedError(f"No credentials for role '{role}'. Set {role.upper()}_USERNAME/"
                               f"{role.upper()}_PASSWORD in .env")

    # One lock per role so parallel workers don't all log in the same user at once.
    with FileLock(str(_state_file(role)) + ".lock"):
        if use_cache:
            state = _load_state(role)
            if state and _restore_state(driver, state):
                log.info("Reused cached session for role '%s'", role)
                return driver
            if state:
                log.info("Cached session for '%s' is no longer valid", role)

        backoff = Config.LOGIN_RETRY_BACKOFF
        for attempt in range(Config.LOGIN_MAX_RETRIES + 1):
            log.info("UI login as '%s' (attempt %d)", role, attempt + 1)
            result = ui_login(driver, username, password)
            if result == "ok":
                if save:
                    _save_state(driver, role)
                return driver
            if result == "failed":
                raise LoginFailedError(f"Login failed for role '{role}': "
                                       f"{LoginPage(driver).messages() or 'no error shown'}")
            if attempt < Config.LOGIN_MAX_RETRIES:
                log.warning("Rate limited; waiting %.0fs before retrying", backoff)
                time.sleep(backoff)
                backoff *= 2
        raise RateLimitedError(f"Still rate limited after {Config.LOGIN_MAX_RETRIES} retries")
