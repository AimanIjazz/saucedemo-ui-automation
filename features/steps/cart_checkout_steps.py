"""Cart and checkout (form submission) steps."""
from behave import step, then
from playwright.sync_api import expect

from utils.step_helpers import table_column


#  cart
@step("I open the cart")
def step_open_cart(context):
    context.pages.inventory.header.open_cart()


@then("the cart should contain {count:d} items")
@then("the cart should contain {count:d} item")
def step_cart_count(context, count):
    expect(context.pages.cart.cart_items).to_have_count(count)


@then("the cart should be empty")
def step_cart_empty(context):
    expect(context.pages.cart.cart_items).to_have_count(0)


@then("the cart should contain the following products")
@then("the cart should contain the following products:")
def step_cart_products(context):
    expected = table_column(context.table)
    expect(context.pages.cart.cart_items).to_have_count(len(expected))
    assert sorted(context.pages.cart.item_names()) == sorted(expected), (
        f"Cart has {context.pages.cart.item_names()}, expected {expected}")


@step("I continue shopping")
def step_continue_shopping(context):
    context.pages.cart.continue_shopping()


@step("I proceed to checkout")
def step_checkout(context):
    context.pages.cart.checkout()


# ------------------------------------------------------------------ step one: form
@step('I fill the checkout information with first name "{first:Text}", last name "{last:Text}" '
      'and postal code "{postal:Text}"')
def step_fill_info(context, first, last, postal):
    context.pages.checkout_info.fill_information(first, last, postal)


@step('I fill the checkout information with the "{customer_key}" customer from the "{source}" data source')
def step_fill_info_from_source(context, customer_key, source):
    customer = context.data.get(source, "customers", customer_key)
    context.pages.checkout_info.fill_information(
        customer["first_name"], customer["last_name"], customer["postal_code"])


@step("I continue the checkout")
def step_continue_checkout(context):
    context.pages.checkout_info.continue_checkout()


@then('I should see the checkout error "{message}"')
def step_checkout_error(context, message):
    expect(context.pages.checkout_info.error_message).to_have_text(message)


# ------------------------------------------------------------------ step two: overview
@then("the overview should list the following products")
@then("the overview should list the following products:")
def step_overview_products(context):
    expected = table_column(context.table)
    overview = context.pages.checkout_overview
    expect(overview.cart_items).to_have_count(len(expected))
    assert sorted(overview.item_names()) == sorted(expected)


@then("the item total should equal the sum of the product prices")
def step_item_total(context):
    overview = context.pages.checkout_overview
    expected = round(sum(overview.prices()), 2)
    assert overview.subtotal() == expected, f"Item total {overview.subtotal()} != sum of prices {expected}"


@then("the order total should equal the item total plus tax")
def step_order_total(context):
    overview = context.pages.checkout_overview
    expected = round(overview.subtotal() + overview.tax(), 2)
    assert overview.total() == expected, f"Total {overview.total()} != {overview.subtotal()} + {overview.tax()}"


@step("I finish the checkout")
def step_finish(context):
    context.pages.checkout_overview.finish()


# ------------------------------------------------------------------ step three: complete
@then('I should see the order confirmation "{message}"')
def step_confirmation(context, message):
    expect(context.pages.checkout_complete.complete_header).to_have_text(message)


@step("I return to the products page")
def step_back_home(context):
    context.pages.checkout_complete.back_home()
