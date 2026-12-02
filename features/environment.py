"""Behave hooks - the framework's runtime engine.

Lifecycle
---------
before_all       start Playwright, launch ONE browser for the whole run, build DataManager
before_scenario  new isolated BrowserContext + Page per scenario (clean cookies/storage)
after_step       on failure: attach a full-page screenshot to Allure
after_scenario   attach logs (+ Playwright trace on failure), close the context
after_all        close browser, write Allure environment/categories files
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import parse  # noqa: E402  (bundled with behave)
from behave import register_type  # noqa: E402
from behave.model_core import Status  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from pages import Pages  # noqa: E402
from utils.config import load_settings  # noqa: E402
from utils.data_sources import DataManager  # noqa: E402
from utils.logger import ScenarioLogCapture, get_logger  # noqa: E402

try:
    import allure
    from allure_commons.types import AttachmentType
except ImportError:  # the framework still runs without the Allure formatter
    allure = None
    AttachmentType = None

log = get_logger("hooks")
ARTIFACTS_DIR = ROOT / "reports" / "artifacts"


# ---------------------------------------------------------------- custom types
@parse.with_pattern(r'[^"]*')
def _parse_text(text: str) -> str:
    """Like {} but also matches an EMPTY string - needed for "" in Examples tables."""
    return text


register_type(Text=_parse_text)


# ---------------------------------------------------------------- helpers
def _attach(body, name: str, kind) -> None:
    if allure is None:
        return
    try:
        allure.attach(body, name=name, attachment_type=kind)
    except Exception as exc:  # noqa: BLE001 - reporting must never break a run
        log.warning("Could not attach '%s' to Allure: %s", name, exc)


def _safe_name(text: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in text)[:80]


# ---------------------------------------------------------------- hooks
def before_all(context):
    context.settings = settings = load_settings(context.config.userdata)
    log.info("Env=%s | browser=%s | headless=%s | base_url=%s",
             settings.env, settings.browser, settings.headless, settings.base_url)

    context.playwright = sync_playwright().start()
    browser_type = getattr(context.playwright, settings.browser_engine)
    launch_args = {"headless": settings.headless, "slow_mo": settings.slow_mo}
    if settings.browser_channel:
        launch_args["channel"] = settings.browser_channel
    context.browser = browser_type.launch(**launch_args)
    context.data = DataManager(settings)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def before_feature(context, feature):
    log.info("=== Feature: %s", feature.name)


def before_scenario(context, scenario):
    context.log_capture = ScenarioLogCapture()
    context.log_capture.start()
    log.info("--- Scenario: %s", scenario.name)

    s = context.settings
    context.browser_context = context.browser.new_context(
        base_url=s.base_url,
        viewport={"width": s.viewport_width, "height": s.viewport_height},
        record_video_dir=str(ARTIFACTS_DIR / "videos"),
        record_video_size={"width": s.viewport_width, "height": s.viewport_height},
    )
    context.browser_context.set_default_timeout(s.timeout_ms)
    if s.trace_on_failure:
        context.browser_context.tracing.start(screenshots=True, snapshots=True, sources=False)

    context.page = context.browser_context.new_page()
    context.pages = Pages(context.page)
    context.scenario_data = {}  # scratch space shared between steps of one scenario

    if allure is not None:
        try:  # label every result with the browser so the Allure report can be filtered by it
            allure.dynamic.tag(s.browser)
            allure.dynamic.parameter("browser", s.browser)
        except Exception:  # noqa: BLE001 - no active Allure test case (e.g. plain 'pretty' run)
            pass


def after_step(context, step):
    if getattr(context, "page", None):
        try:
            context.page.wait_for_load_state("domcontentloaded")
            png = context.page.screenshot(full_page=True)
            label = "Screenshot - " if step.status == Status.passed else "Failed screenshot - "
            _attach(png, f"{label}{step.name}", AttachmentType.PNG if AttachmentType else None)
        except Exception as exc:  # noqa: BLE001
            log.warning("Screenshot failed: %s", exc)


def after_scenario(context, scenario):
    failed = scenario.status == Status.failed
    s = context.settings

    if getattr(context, "browser_context", None):
        video = getattr(context.page, "video", None)
        if s.trace_on_failure:
            if failed:
                trace = ARTIFACTS_DIR / f"trace_{s.browser}_{_safe_name(scenario.name)}.zip"
                context.browser_context.tracing.stop(path=str(trace))
                if allure is not None:
                    allure.attach.file(str(trace), name="Playwright trace (trace.playwright.dev)",
                                       extension="zip")
                log.info("Trace saved: %s", trace.relative_to(ROOT))
            else:
                context.browser_context.tracing.stop()
        if failed:
            log.info("Final URL: %s", context.page.url)
        context.browser_context.close()
        if video is not None:
            try:
                source = Path(video.path())
                videos_dir = ARTIFACTS_DIR / "videos"
                videos_dir.mkdir(parents=True, exist_ok=True)
                destination = videos_dir / f"{s.browser}_{_safe_name(scenario.name)}.webm"
                if source.exists():
                    shutil.move(str(source), str(destination))
                    if allure is not None:
                        allure.attach.file(str(destination), name="Scenario video",
                                           attachment_type="video/webm")
                    log.info("Video saved: %s", destination.relative_to(ROOT))
            except Exception as exc:  # noqa: BLE001
                log.warning("Could not save scenario video: %s", exc)

    log.info("--- Result: %s", scenario.status.name.upper())
    logs = context.log_capture.stop()
    _attach(logs, "Execution log", AttachmentType.TEXT if AttachmentType else None)


def after_all(context):
    if getattr(context, "data", None):
        context.data.close_all()
    if getattr(context, "browser", None):
        context.browser.close()
    if getattr(context, "playwright", None):
        context.playwright.stop()
    _write_allure_metadata(context)


def _write_allure_metadata(context) -> None:
    """environment.properties + categories.json make the Allure overview page useful."""
    results = context.settings.allure_results_dir
    if not results.exists():
        return
    s = context.settings
    props = {
        "Environment": s.env,
        "Base.URL": s.base_url,
        "Browser": s.browser,
        "Headless": s.headless,
        "Python": sys.version.split()[0],
        "Platform": sys.platform,
    }
    (results / "environment.properties").write_text(
        "\n".join(f"{k}={v}" for k, v in props.items()), encoding="utf-8")
    categories = ROOT / "config" / "allure" / "categories.json"
    if categories.exists():
        shutil.copy(categories, results / "categories.json")
