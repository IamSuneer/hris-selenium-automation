"""Creating browsers, shared by conftest fixtures and the Excel runner."""
from utils import auth
from utils.driver_factory import create_driver


def new_driver(config):
    headless = True if config.getoption("--headless") else None
    return create_driver(config.getoption("--browser"), headless)


def logged_in_driver(config, role: str):
    drv = new_driver(config)
    try:
        auth.login_as(drv, role)
    except Exception:
        drv.quit()
        raise
    drv.hris_role = role
    return drv
