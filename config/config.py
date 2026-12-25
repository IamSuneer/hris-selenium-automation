"""Central configuration. One codebase, many environments.

Pick the environment with `pytest --env staging` (or TEST_ENV=staging). Settings are merged,
later sources winning:

  1. config/environments/<env>.env   committed: URL, safety flags, rate limits (NO secrets)
  2. .env.<env>                      local, git-ignored: credentials for that environment
  3. OS environment variables        CI/CD secrets, one-off overrides
"""
import os
from pathlib import Path
from urllib.parse import urlparse

from dotenv import dotenv_values

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_DIR = ROOT_DIR / "config" / "environments"
DEFAULT_ENV = "dev"


# ---- LIVE PROTECTION -------------------------------------------------------------------------
# Production hosts. A run whose BASE_URL points at one of these is refused unless it is confirmed
# by typing the host name: `pytest --env live --confirm-live mypeoplehub.com`, or the environment
# variable HRIS_CONFIRM_LIVE=mypeoplehub.com (for CI). The confirmation is deliberately NOT read
# from any .env file, so it can't be left switched on by accident. On these hosts READ_ONLY and
# "no extra logins" are always enforced, whatever the settings files say.
PROTECTED_HOSTS = {"mypeoplehub.com", "www.mypeoplehub.com"}
CONFIRM_ENV_VAR = "HRIS_CONFIRM_LIVE"


class LiveNotConfirmed(RuntimeError):
    pass


def _bool(value) -> bool:
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def available_envs() -> list[str]:
    return sorted(p.stem for p in ENV_DIR.glob("*.env"))


class Config:
    ENV = DEFAULT_ENV
    ROLE = "user"

    @classmethod
    def load(cls, env: str | None = None, role: str | None = None):
        env = (env or os.getenv("TEST_ENV") or DEFAULT_ENV).lower()
        env_file = ENV_DIR / f"{env}.env"
        if not env_file.exists():
            raise ValueError(f"Unknown environment '{env}'. Available: {', '.join(available_envs())} "
                             f"(add config/environments/{env}.env to create one)")
        file_values = {**dotenv_values(env_file), **dotenv_values(ROOT_DIR / f".env.{env}")}
        values = {**file_values, **os.environ}
        get = lambda k, d="": (values.get(k) if values.get(k) not in (None, "") else d)  # noqa: E731

        cls.ENV = env
        cls.LIVE_CONFIRMED = False
        cls.ENV_LABEL = get("ENV_LABEL", env)
        cls.ROLE = (role or get("TEST_ROLE", "user")).lower()
        cls.BASE_URL = get("BASE_URL").rstrip("/")
        cls.BROWSER = get("BROWSER", "chrome").lower()
        cls.HEADLESS = _bool(get("HEADLESS", "false"))
        cls.IMPLICIT_WAIT = int(get("IMPLICIT_WAIT", "0"))
        cls.EXPLICIT_WAIT = int(get("EXPLICIT_WAIT", "15"))

        # Safety. READ_ONLY skips every test marked `writes_data`; live is read-only by default.
        cls.HOST = (urlparse(cls.BASE_URL).hostname or "").lower()
        cls.PROTECTED = cls.HOST in PROTECTED_HOSTS or _bool(get("PROTECTED", "false")) or \
            env in ("live", "prod", "production")
        cls.READ_ONLY = cls.PROTECTED or _bool(get("READ_ONLY", "false"))
        # Tests marked `login_attempt` send extra logins (wrong password, login+logout).
        cls.ALLOW_EXTRA_LOGINS = (not cls.PROTECTED) and _bool(get("ALLOW_EXTRA_LOGINS", "true"))

        # Credentials per role: <ROLE>_USERNAME / <ROLE>_PASSWORD. Roles are discovered from the
        # keys, so adding e.g. HR_USERNAME/HR_PASSWORD creates an "hr" role with no code change.
        # (only from the config files, so unrelated OS variables like DOCKER_USERNAME are ignored)
        roles = {k[:-len("_USERNAME")].lower() for k in file_values if k.endswith("_USERNAME") and k.isupper()}
        roles |= {"admin", "user"}
        cls.USERS = {r: (get(f"{r.upper()}_USERNAME"), get(f"{r.upper()}_PASSWORD")) for r in sorted(roles)}

        # Login rate-limit protection (servers can differ, so these are per environment)
        cls.LOGIN_MIN_INTERVAL = float(get("LOGIN_MIN_INTERVAL", "15"))
        cls.LOGIN_MAX_RETRIES = int(get("LOGIN_MAX_RETRIES", "3"))
        cls.LOGIN_RETRY_BACKOFF = float(get("LOGIN_RETRY_BACKOFF", "60"))
        cls.AUTH_CACHE_TTL_MINUTES = float(get("AUTH_CACHE_TTL_MINUTES", "30"))
        cls.RATE_LIMIT_PATTERNS = [p.strip().lower() for p in get(
            "RATE_LIMIT_PATTERNS", "too many,rate limit,try again later,temporarily locked,429").split(",")
            if p.strip()]

        cls.REPORTS_DIR = ROOT_DIR / "reports" / env
        cls.SCREENSHOTS_DIR = cls.REPORTS_DIR / "screenshots"
        cls.AUTH_DIR = ROOT_DIR / ".auth" / env          # sessions + throttle are per server
        cls.TEST_DATA_DIR = ROOT_DIR / "test_data"
        return cls

    @classmethod
    def validate(cls):
        if not cls.BASE_URL:
            raise ValueError(f"BASE_URL is empty for environment '{cls.ENV}'. "
                             f"Set it in config/environments/{cls.ENV}.env")
        cls.assert_target_allowed()

    @classmethod
    def confirm_live(cls, typed: str | None):
        """Record a live confirmation. It only counts if it names the protected host exactly."""
        typed = (typed or os.environ.get(CONFIRM_ENV_VAR) or "").strip().lower()
        cls.LIVE_CONFIRMED = bool(cls.PROTECTED and typed and typed == cls.HOST)
        return cls.LIVE_CONFIRMED

    @classmethod
    def assert_target_allowed(cls):
        """Raise unless the target is not protected, or the run was explicitly confirmed."""
        if cls.PROTECTED and not cls.LIVE_CONFIRMED:
            raise LiveNotConfirmed(
                f"BLOCKED: '{cls.ENV}' points at the LIVE system ({cls.HOST}). Live runs must be confirmed "
                f"on purpose:\n    pytest --env {cls.ENV} --confirm-live {cls.HOST}\n"
                f"or set the environment variable {CONFIRM_ENV_VAR}={cls.HOST} (for CI). "
                f"Live runs are always read-only.")

    @classmethod
    def credentials(cls, role: str) -> tuple[str, str]:
        if role not in cls.USERS:
            raise KeyError(f"Unknown role '{role}'. Known roles: {', '.join(cls.USERS)}")
        return cls.USERS[role]

    @classmethod
    def has_credentials(cls, role: str) -> bool:
        user, pwd = cls.USERS.get(role, ("", ""))
        return bool(user and pwd)

    @classmethod
    def is_live(cls) -> bool:
        return cls.PROTECTED


Config.load()
