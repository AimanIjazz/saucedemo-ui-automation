from __future__ import annotations

from playwright.sync_api import Page

from .base_page import BasePage
from .components import HeaderComponent


class ProductDetailsPage(BasePage):
    PATH = "/inventory-item.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.name = page.locator(".inventory_details_name")
        self.description = page.locator(".inventory_details_desc")
        self.price = page.locator(".inventory_details_price")
        self.back_button = self.by_test_id("back-to-products")
        self.add_button = page.get_by_role("button", name="Add to cart")

    def product_name(self) -> str:
        return self.name.inner_text().strip()

    def product_price(self) -> float:
        return float(self.price.inner_text().strip().lstrip("$"))

    def back_to_products(self) -> None:
        self.back_button.click()
