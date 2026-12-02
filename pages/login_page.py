from __future__ import annotations

from playwright.sync_api import Page

from .base_page import BasePage


class LoginPage(BasePage):
    PATH = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = self.by_test_id("username")
        self.password_input = self.by_test_id("password")
        self.login_button = self.by_test_id("login-button")
        self.error_message = self.by_test_id("error")
        self.logo = page.locator(".login_logo")

    def login(self, username: str, password: str) -> None:
        self.log.info("Logging in as '%s'", username or "<empty>")
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()

    def error_text(self) -> str:
        return self.error_message.inner_text().strip()

    def is_displayed(self) -> bool:
        return self.login_button.is_visible()
