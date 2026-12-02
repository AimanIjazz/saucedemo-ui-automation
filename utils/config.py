"""Central configuration loader.

Reads ``config/config.yaml`` and merges it with environment variables and
behave ``-D`` userdata so that every run-time option has exactly one source
of truth (see the precedence notes at the top of config.yaml).
"""
from __future__ import annotations

import copy
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping

import yaml

try:  # optional: allow a local .env file
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

ROOT_DIR = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT_DIR / "config" / "config.yaml"

SUPPORTED_BROWSERS = ("chromium", "firefox", "webkit", "chrome", "msedge")


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "on"}


def _deep_merge(base: dict, override: Mapping) -> dict:
    result = copy.deepcopy(base)
    for key, value in (override or {}).items():
        if isinstance(value, Mapping) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result


@dataclass(frozen=True)
class Settings:
    env: str
    base_url: str
    browser: str
    headless: bool
    slow_mo: int
    timeout_ms: int
    viewport_width: int
    viewport_height: int
    trace_on_failure: bool
    allure_results_dir: Path
    excel_path: Path
    sqlite_path: Path
    sqlite_seed: Path
    master_data: Path
    redis_host: str
    redis_port: int
    redis_db: int
    redis_auto_seed: bool

    @property
    def browser_engine(self) -> str:
        """Playwright engine to launch (chrome/msedge are Chromium channels)."""
        return "chromium" if self.browser in ("chrome", "msedge") else self.browser

    @property
    def browser_channel(self) -> str | None:
        return self.browser if self.browser in ("chrome", "msedge") else None


def load_settings(userdata: Mapping[str, str] | None = None) -> Settings:
    """Build a :class:`Settings` object.

    ``userdata`` is behave's ``context.config.userdata`` (values from ``-D``).
    """
    userdata = dict(userdata or {})
    raw = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {}

    env = userdata.get("env") or os.getenv("TEST_ENV") or raw.get("default_env", "qa")
    environments = raw.get("environments", {})
    if env not in environments:
        raise ValueError(f"Unknown environment '{env}'. Available: {sorted(environments)}")
    cfg = _deep_merge(raw.get("defaults", {}), environments[env])
    data = cfg.get("data", {})
    redis_cfg = data.get("redis", {})

    def pick(key: str, env_var: str, default: Any) -> Any:
        if key in userdata and userdata[key] != "":
            return userdata[key]
        if os.getenv(env_var) not in (None, ""):
            return os.getenv(env_var)
        return default

    browser = str(pick("browser", "BROWSER", cfg.get("browser", "chromium"))).lower()
    if browser not in SUPPORTED_BROWSERS:
        raise ValueError(f"Unsupported browser '{browser}'. Use one of {SUPPORTED_BROWSERS}")

    viewport = cfg.get("viewport", {})
    return Settings(
        env=env,
        base_url=str(pick("base_url", "BASE_URL", cfg["base_url"])).rstrip("/"),
        browser=browser,
        headless=_to_bool(pick("headless", "HEADLESS", cfg.get("headless", True))),
        slow_mo=int(pick("slow_mo", "SLOW_MO", cfg.get("slow_mo", 0))),
        timeout_ms=int(pick("timeout_ms", "TIMEOUT_MS", cfg.get("timeout_ms", 10000))),
        viewport_width=int(viewport.get("width", 1366)),
        viewport_height=int(viewport.get("height", 768)),
        trace_on_failure=_to_bool(
            pick("trace_on_failure", "TRACE_ON_FAILURE", cfg.get("trace_on_failure", True))
        ),
        allure_results_dir=ROOT_DIR
        / pick("allure_results_dir", "ALLURE_RESULTS_DIR", cfg.get("allure_results_dir", "reports/allure-results")),
        excel_path=ROOT_DIR / data.get("excel_path", "test_data/test_data.xlsx"),
        sqlite_path=ROOT_DIR / data.get("sqlite_path", "test_data/test_data.db"),
        sqlite_seed=ROOT_DIR / data.get("sqlite_seed", "test_data/seed.sql"),
        master_data=ROOT_DIR / data.get("master_data", "test_data/master_data.json"),
        redis_host=str(pick("redis_host", "REDIS_HOST", redis_cfg.get("host", "localhost"))),
        redis_port=int(pick("redis_port", "REDIS_PORT", redis_cfg.get("port", 6379))),
        redis_db=int(pick("redis_db", "REDIS_DB", redis_cfg.get("db", 0))),
        redis_auto_seed=_to_bool(redis_cfg.get("auto_seed", True)),
    )
