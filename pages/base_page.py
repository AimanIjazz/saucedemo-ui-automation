"""Base class for all Page Objects.

Rules followed by every page object in this framework:
  * locators live in the page class only (never in step definitions),
  * methods describe *user intent* (``login``, ``add_to_cart``) not clicks,
  * page objects return data / other page objects; **assertions stay in steps**.
"""
from __future__ import annotations

import re

from playwright.sync_api import Locator, Page

from utils.logger import get_logger


def exact_text(text: str) -> re.Pattern:
    """Regex for an exact (whole-text) match - avoids 'T-Shirt' also matching 'Bolt T-Shirt'."""
    return re.compile(rf"^\s*{re.escape(text)}\s*$")


class BasePage:
    #: path relative to ``base_url`` (the browser context is created with base_url)
    PATH: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger(f"page.{type(self).__name__}")

    # ---------------------------------------------------------------- common
    def open(self) -> "BasePage":
        self.log.info("Opening %s", self.PATH)
        self.page.goto(self.PATH)
        return self

    @property
    def title(self) -> Locator:
        """Secondary header shown on every logged-in SauceDemo page ("Products", "Your Cart" ...)."""
        return self.page.locator(".title")

    def title_text(self) -> str:
        return self.title.inner_text().strip()

    @property
    def url(self) -> str:
        return self.page.url

    def by_test_id(self, value: str) -> Locator:
        """SauceDemo uses ``data-test`` attributes - the most stable locators available."""
        return self.page.locator(f'[data-test="{value}"]')
