"""Helpers shared by step definitions (kept out of features/steps so behave
does not try to load them as step modules)."""
from __future__ import annotations

import re

from pages import (CartPage, CheckoutCompletePage, CheckoutInformationPage,
                   CheckoutOverviewPage, InventoryPage, ProductDetailsPage)

#: human readable page name used in feature files -> URL regex
_PAGE_PATHS = {
    "products": InventoryPage.PATH,
    "inventory": InventoryPage.PATH,
    "product details": ProductDetailsPage.PATH,
    "cart": CartPage.PATH,
    "checkout information": CheckoutInformationPage.PATH,
    "checkout overview": CheckoutOverviewPage.PATH,
    "checkout complete": CheckoutCompletePage.PATH,
}


def url_pattern(page_name: str, base_url: str) -> re.Pattern:
    name = page_name.strip().lower()
    if name == "login":
        return re.compile(rf"^{re.escape(base_url)}/?$")
    if name not in _PAGE_PATHS:
        raise ValueError(f"Unknown page '{page_name}'. Known: ['login', {', '.join(map(repr, _PAGE_PATHS))}]")
    return re.compile(re.escape(_PAGE_PATHS[name]))


def table_column(table, column: str = "product") -> list[str]:
    """Return one column of a Gherkin data table as a list of strings."""
    if column not in table.headings:
        raise ValueError(f"Data table needs a '{column}' column, got {table.headings}")
    return [row[column].strip() for row in table]
