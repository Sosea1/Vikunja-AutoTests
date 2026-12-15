import allure
from playwright.sync_api import Page, expect

from common_lib.pages.base_page import BasePage


class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.username = page.get_by_role("textbox", name="Username Or Email Address")
        self.password = page.get_by_role("textbox", name="Password")
        self.submit = page.get_by_role("button", name="Login", exact=True)
        self.register_link = page.get_by_role("link", name="Create account")
        self.reset_link = page.get_by_role("link", name="Forgot your password?")
        self.error = page.locator(".message.danger")
        self.navigation = page.get_by_role("banner", name="main navigation")
        self.reset_email = page.locator('input[type="email"]')

    def open(self):
        self.open_page("/login")
        expect(self.username).to_be_visible()

    def sign_in(self, username: str, password: str):
        with allure.step("Войти по логину и паролю"):
            self.username.fill(username)
            self.password.fill(password)
            self.submit.click()
