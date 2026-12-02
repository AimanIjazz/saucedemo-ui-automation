"""Reusable header component (burger menu + cart icon) shared by logged-in pages."""
from __future__ import annotations

from playwright.sync_api import Locator, Page

from utils.logger import get_logger


class HeaderComponent:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.log = get_logger("component.Header")
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")
        self.reset_link = page.locator("#reset_sidebar_link")
        self.all_items_link = page.locator("#inventory_sidebar_link")
        self.close_menu_button = page.locator("#react-burger-cross-btn")
        self.cart_link = page.locator(".shopping_cart_link")
        self.cart_badge: Locator = page.locator(".shopping_cart_badge")

    def open_menu(self) -> None:
        self.menu_button.click()

    def logout(self) -> None:
        self.log.info("Logging out")
        self.open_menu()
        self.logout_link.click()

    def reset_app_state(self) -> None:
        self.open_menu()
        self.reset_link.click()
        self.close_menu_button.click()

    def open_cart(self) -> None:
        self.cart_link.click()

    def cart_count(self) -> int:
        """Number shown on the cart badge (0 when the badge is hidden)."""
        if self.cart_badge.count() == 0:
            return 0
        return int(self.cart_badge.inner_text())
