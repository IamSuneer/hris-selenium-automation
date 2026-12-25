"""The live system must never be tested by mistake. No browser, no network."""
import pytest

from config.config import Config, LiveNotConfirmed


@pytest.fixture(autouse=True)
def restore_config():
    saved = (Config.ENV, Config.ROLE, Config.LIVE_CONFIRMED)
    yield
    Config.load(saved[0], saved[1])
    Config.LIVE_CONFIRMED = saved[2]


def test_live_is_blocked_without_confirmation():
    Config.load("live")
    with pytest.raises(LiveNotConfirmed):
        Config.validate()


@pytest.mark.parametrize("typed", ["yes", "live", "true", "mypeoplehub", "demo.mypeoplehub.com", ""])
def test_wrong_confirmation_is_rejected(typed, monkeypatch):
    monkeypatch.delenv("HRIS_CONFIRM_LIVE", raising=False)
    Config.load("live")
    assert not Config.confirm_live(typed)
    with pytest.raises(LiveNotConfirmed):
        Config.validate()


def test_exact_host_confirms():
    Config.load("live")
    assert Config.confirm_live("mypeoplehub.com")
    Config.validate()


@pytest.mark.parametrize("env", ["dev", "staging", "demo"])
@pytest.mark.parametrize("url", ["https://mypeoplehub.com", "https://www.mypeoplehub.com/home"])
def test_live_url_under_another_env_name_is_blocked(env, url, monkeypatch):
    monkeypatch.setenv("BASE_URL", url)
    Config.load(env)
    with pytest.raises(LiveNotConfirmed):
        Config.validate()


def test_live_is_always_read_only(monkeypatch):
    monkeypatch.setenv("READ_ONLY", "false")
    monkeypatch.setenv("ALLOW_EXTRA_LOGINS", "true")
    Config.load("live")
    assert Config.READ_ONLY and not Config.ALLOW_EXTRA_LOGINS


@pytest.mark.parametrize("env", ["dev", "staging", "demo"])
def test_other_environments_are_not_blocked(env, monkeypatch):
    monkeypatch.delenv("BASE_URL", raising=False)
    Config.load(env)
    assert not Config.PROTECTED
    Config.validate()


def test_login_code_refuses_live_without_confirmation():
    from utils import auth
    Config.load("live")
    with pytest.raises(LiveNotConfirmed):
        auth.ui_login(None, "x", "y")
