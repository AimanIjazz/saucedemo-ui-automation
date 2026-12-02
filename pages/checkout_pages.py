"""The three steps of the SauceDemo checkout flow."""
from __future__ import annotations

import re

from playwright.sync_api import Page

from .base_page import BasePage

_MONEY = re.compile(r"\$([0-9]+(?:\.[0-9]+)?)")


def _money(text: str) -> float:
    match = _MONEY.search(text)
    if not match:
        raise ValueError(f"No amount found in '{text}'")
    return float(match.group(1))


class CheckoutInformationPage(BasePage):
    """Step one: customer information form."""

    PATH = "/checkout-step-one.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.first_name_input = self.by_test_id("firstName")
        self.last_name_input = self.by_test_id("lastName")
        self.postal_code_input = self.by_test_id("postalCode")
        self.continue_button = self.by_test_id("continue")
        self.cancel_button = self.by_test_id("cancel")
        self.error_message = self.by_test_id("error")

    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.log.info("Filling checkout form: %s %s, %s", first_name, last_name, postal_code)
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        self.postal_code_input.fill(postal_code)

    def continue_checkout(self) -> None:
        self.continue_button.click()

    def error_text(self) -> str:
        return self.error_message.inner_text().strip()


class CheckoutOverviewPage(BasePage):
    """Step two: order summary with totals."""

    PATH = "/checkout-step-two.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.cart_items = page.locator(".cart_item")
        self.item_prices = page.locator(".cart_item .inventory_item_price")
        self.subtotal_label = page.locator(".summary_subtotal_label")
        self.tax_label = page.locator(".summary_tax_label")
        self.total_label = page.locator(".summary_total_label")
        self.finish_button = self.by_test_id("finish")

    def item_names(self) -> list[str]:
        return [n.strip() for n in self.cart_items.locator(".inventory_item_name").all_inner_texts()]

    def prices(self) -> list[float]:
        return [_money(p) for p in self.item_prices.all_inner_texts()]

    def subtotal(self) -> float:
        return _money(self.subtotal_label.inner_text())

    def tax(self) -> float:
        return _money(self.tax_label.inner_text())

    def total(self) -> float:
        return _money(self.total_label.inner_text())

    def finish(self) -> None:
        self.finish_button.click()


class CheckoutCompletePage(BasePage):
    """Step three: confirmation."""

    PATH = "/checkout-complete.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.complete_header = page.locator(".complete-header")
        self.back_home_button = self.by_test_id("back-to-products")

    def confirmation_text(self) -> str:
        return self.complete_header.inner_text().strip()

    def back_home(self) -> None:
        self.back_home_button.click()
