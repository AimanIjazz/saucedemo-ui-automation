"""Login steps, including data-driven login from Excel / SQLite / Redis."""
from behave import given, step, then
from playwright.sync_api import expect

from utils.step_helpers import url_pattern


@step('I log in with username "{username:Text}" and password "{password:Text}"')
def step_login_with(context, username, password):
    context.pages.login.login(username, password)


@then('I should see the login error "{message}"')
def step_login_error(context, message):
    expect(context.pages.login.error_message).to_have_text(message)


# --------------------------------------------------------------- data driven
@given('I load the "{user_key}" user from the "{source}" data source')
def step_load_user(context, user_key, source):
    user = context.data.get(source, "users", user_key)
    context.scenario_data["user"] = user
    context.scenario_data["source"] = source


@step("I log in with the loaded user")
def step_login_loaded_user(context):
    user = context.scenario_data["user"]
    context.pages.login.login(user["username"], user["password"])


@then("the login result should match the expected result")
def step_login_result(context):
    _assert_login_result(context, context.scenario_data["user"])


@then('every user in the "{source}" data source should get the expected login result')
def step_all_users(context, source):
    users = context.data.get_all(source, "users")
    assert users, f"No users found in '{source}'"
    for user in users:
        context.pages.login.open()
        context.pages.login.login(user["username"], user["password"])
        _assert_login_result(context, user)
        if user["expected"] == "success":
            context.pages.inventory.header.logout()


def _assert_login_result(context, user):
    if user["expected"] == "success":
        expect(context.page).to_have_url(url_pattern("products", context.settings.base_url))
    else:
        expect(context.pages.login.error_message).to_have_text(user["expected"])
