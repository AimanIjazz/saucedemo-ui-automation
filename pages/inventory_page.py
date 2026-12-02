from __future__ import annotations

from playwright.sync_api import Locator, Page

from .base_page import BasePage, exact_text
from .components import HeaderComponent


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    #: visible label in the sort dropdown -> option value used by the site
    SORT_OPTIONS = {
        "Name (A to Z)": "az",
        "Name (Z to A)": "za",
        "Price (low to high)": "lohi",
        "Price (high to low)": "hilo",
    }

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.items = page.locator(".inventory_item")
        self.item_names = page.locator(".inventory_item_name")
        self.item_prices = page.locator(".inventory_item_price")
        self.sort_dropdown = self.by_test_id("product-sort-container")

    # ---------------------------------------------------------------- queries
    def item(self, name: str) -> Locator:
        """The product card whose name matches ``name`` exactly."""
        return self.items.filter(has=self.page.locator(".inventory_item_name", has_text=exact_text(name)))

    def product_names(self) -> list[str]:
        return [n.strip() for n in self.item_names.all_inner_texts()]

    def product_prices(self) -> list[float]:
        return [float(p.strip().lstrip("$")) for p in self.item_prices.all_inner_texts()]

    def price_of(self, name: str) -> float:
        return float(self.item(name).locator(".inventory_item_price").inner_text().strip().lstrip("$"))

    def search(self, term: str) -> list[str]:
        """SauceDemo has no search box, so this filters the visible catalogue by text
        (case-insensitive) - the same behaviour a client-side search would have."""
        return [n for n in self.product_names() if term.lower() in n.lower()]

    # ---------------------------------------------------------------- actions
    def sort_by(self, label: str) -> None:
        if label not in self.SORT_OPTIONS:
            raise ValueError(f"Unknown sort option '{label}'. Use one of {list(self.SORT_OPTIONS)}")
        self.log.info("Sorting products by '%s'", label)
        self.sort_dropdown.select_option(self.SORT_OPTIONS[label])

    def add_to_cart(self, name: str) -> None:
        self.log.info("Adding '%s' to cart", name)
        self.item(name).get_by_role("button", name="Add to cart").click()

    def remove_from_cart(self, name: str) -> None:
        self.log.info("Removing '%s' from cart (inventory page)", name)
        self.item(name).get_by_role("button", name="Remove").click()

    def open_product(self, name: str) -> None:
        self.item(name).locator(".inventory_item_name").click()
