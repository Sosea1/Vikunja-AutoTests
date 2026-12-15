from playwright.sync_api import Page, expect

from common_lib.pages.base_page import BasePage


class RegisterPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.email = page.locator("#email")
        self.submit = page.locator("#register-submit")

    def open(self):
        self.open_page("/register")
        expect(self.submit).to_be_visible()
