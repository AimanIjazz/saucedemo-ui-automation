"""Navigation / authentication steps reused by every feature."""
from behave import given, step, then
from playwright.sync_api import expect

from utils.step_helpers import url_pattern

DEFAULT_PASSWORD = "secret_sauce"


@given("I am on the login page")
def step_open_login(context):
    context.pages.login.open()
    expect(context.pages.login.login_button).to_be_visible()


@given('I am logged in as "{username}"')
def step_logged_in_as(context, username):
    context.pages.login.open()
    context.pages.login.login(username, DEFAULT_PASSWORD)
    expect(context.page).to_have_url(url_pattern("products", context.settings.base_url))


@given('I am logged in as the "{user_key}" user from the "{source}" data source')
def step_logged_in_from_source(context, user_key, source):
    user = context.data.get(source, "users", user_key)
    context.pages.login.open()
    context.pages.login.login(user["username"], user["password"])
    expect(context.page).to_have_url(url_pattern("products", context.settings.base_url))


@step("I log out")
def step_logout(context):
    context.pages.inventory.header.logout()


@then("I should be on the {page_name} page")
@then("I should be redirected to the {page_name} page")
def step_on_page(context, page_name):
    expect(context.page).to_have_url(url_pattern(page_name, context.settings.base_url))


@then('the page title should be "{title}"')
def step_page_title(context, title):
    expect(context.pages.inventory.title).to_have_text(title)
