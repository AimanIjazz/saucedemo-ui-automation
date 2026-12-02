"""Page Object Model package.

``Pages`` is a tiny lazy factory attached to ``context.pages`` in every
scenario, so steps can write ``context.pages.login.login(...)`` without
creating page objects by hand.
"""
from __future__ import annotations

from functools import cached_property

from playwright.sync_api import Page

from .base_page import BasePage
from .cart_page import CartPage
from .checkout_pages import (CheckoutCompletePage, CheckoutInformationPage,
                             CheckoutOverviewPage)
from .inventory_page import InventoryPage
from .login_page import LoginPage
from .product_page import ProductDetailsPage

__all__ = [
    "Pages", "BasePage", "LoginPage", "InventoryPage", "ProductDetailsPage", "CartPage",
    "CheckoutInformationPage", "CheckoutOverviewPage", "CheckoutCompletePage",
]


class Pages:
    def __init__(self, page: Page) -> None:
        self.page = page

    @cached_property
    def login(self) -> LoginPage:
        return LoginPage(self.page)

    @cached_property
    def inventory(self) -> InventoryPage:
        return InventoryPage(self.page)

    @cached_property
    def product(self) -> ProductDetailsPage:
        return ProductDetailsPage(self.page)

    @cached_property
    def cart(self) -> CartPage:
        return CartPage(self.page)

    @cached_property
    def checkout_info(self) -> CheckoutInformationPage:
        return CheckoutInformationPage(self.page)

    @cached_property
    def checkout_overview(self) -> CheckoutOverviewPage:
        return CheckoutOverviewPage(self.page)

    @cached_property
    def checkout_complete(self) -> CheckoutCompletePage:
        return CheckoutCompletePage(self.page)
