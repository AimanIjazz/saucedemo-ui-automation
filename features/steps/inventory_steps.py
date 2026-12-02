"""Product catalogue steps: listing, sorting, keyword filter, add/remove, details."""
from behave import step, then
from playwright.sync_api import expect

from utils.step_helpers import table_column, url_pattern


@then("I should see {count:d} products")
def step_product_count(context, count):
    expect(context.pages.inventory.items).to_have_count(count)


@then("every product should show a name, a price and an add-to-cart button")
def step_product_cards_complete(context):
    inventory = context.pages.inventory
    for card in inventory.items.all():
        expect(card.locator(".inventory_item_name")).not_to_be_empty()
        expect(card.locator(".inventory_item_price")).to_contain_text("$")
        expect(card.get_by_role("button", name="Add to cart")).to_be_visible()


# ------------------------------------------------------------------ sorting
@step('I sort products by "{label}"')
def step_sort(context, label):
    context.pages.inventory.sort_by(label)


@then("the products should be sorted by {field} in {direction} order")
def step_sorted(context, field, direction):
    inventory = context.pages.inventory
    values = inventory.product_names() if field == "name" else inventory.product_prices()
    expected = sorted(values, reverse=(direction == "descending"))
    assert values == expected, f"Products not sorted by {field} {direction}.\nActual:   {values}\nExpected: {expected}"


# ------------------------------------------------------------------ keyword filter ("search")
@step('I filter the products by keyword "{term}"')
def step_filter(context, term):
    context.scenario_data["matches"] = context.pages.inventory.search(term)
    context.scenario_data["term"] = term


@then("{count:d} products should match")
def step_match_count(context, count):
    matches = context.scenario_data["matches"]
    assert len(matches) == count, f"Expected {count} matches for '{context.scenario_data['term']}', got {matches}"


@then('every matching product name should contain "{term}"')
def step_matches_contain(context, term):
    for name in context.scenario_data["matches"]:
        assert term.lower() in name.lower(), f"'{name}' does not contain '{term}'"


# ------------------------------------------------------------------ cart actions
@step('I add "{product}" to the cart')
def step_add(context, product):
    context.pages.inventory.add_to_cart(product)


@step("I add the following products to the cart")
@step("I add the following products to the cart:")
def step_add_many(context):
    for product in table_column(context.table):
        context.pages.inventory.add_to_cart(product)


@step('I remove "{product}" from the cart')
def step_remove(context, product):
    if url_pattern("cart", context.settings.base_url).search(context.page.url):
        context.pages.cart.remove(product)
    else:
        context.pages.inventory.remove_from_cart(product)


@then('the cart badge should show "{count}"')
def step_badge(context, count):
    expect(context.pages.inventory.header.cart_badge).to_have_text(count)


@then("the cart badge should not be displayed")
def step_no_badge(context):
    expect(context.pages.inventory.header.cart_badge).to_have_count(0)


@then('the button for "{product}" should read "{label}"')
def step_button_label(context, product, label):
    expect(
        context.pages.inventory.item(product).get_by_role("button", name=label, exact=True)
    ).to_have_text(label)


# ------------------------------------------------------------------ product details
@step('I open the product "{product}"')
def step_open_product(context, product):
    context.scenario_data["catalogue_price"] = context.pages.inventory.price_of(product)
    context.pages.inventory.open_product(product)


@then('the product details page should show "{product}"')
def step_details_name(context, product):
    expect(context.pages.product.name).to_have_text(product)


@then("the product price should match the catalogue price")
def step_details_price(context):
    expected = context.scenario_data["catalogue_price"]
    actual = context.pages.product.product_price()
    assert actual == expected, f"Details price {actual} != catalogue price {expected}"


@step("I go back to the products")
def step_back(context):
    context.pages.product.back_to_products()
