from __future__ import annotations

from playwright.sync_api import Page

from .base_page import BasePage, exact_text
from .components import HeaderComponent


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.cart_items = page.locator(".cart_item")
        self.checkout_button = self.by_test_id("checkout")
        self.continue_shopping_button = self.by_test_id("continue-shopping")

    def item_names(self) -> list[str]:
        return [n.strip() for n in self.cart_items.locator(".inventory_item_name").all_inner_texts()]

    def remove(self, name: str) -> None:
        self.log.info("Removing '%s' from cart (cart page)", name)
        item = self.cart_items.filter(has=self.page.locator(".inventory_item_name", has_text=exact_text(name)))
        item.get_by_role("button", name="Remove").click()

    def checkout(self) -> None:
        self.checkout_button.click()

    def continue_shopping(self) -> None:
        self.continue_shopping_button.click()
