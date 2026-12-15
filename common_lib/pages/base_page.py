import allure
from playwright.sync_api import Page


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    @allure.step("Открыть {path}")
    def open_page(self, path: str):
        self.page.goto(path, wait_until="domcontentloaded")
