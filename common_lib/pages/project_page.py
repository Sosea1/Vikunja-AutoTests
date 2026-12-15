import allure
from playwright.sync_api import Locator, Page, expect

from common_lib.api.models.project import Project
from common_lib.pages.base_page import BasePage


class ProjectPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.editor = page.get_by_role("textbox", name="Add a task…")

    def open(self, project: Project):
        self.open_page(f"/projects/{project.id}/{project.list_id}")
        expect(self.editor).to_be_visible()

    def task_link(self, title: str) -> Locator:
        return self.page.get_by_role("link", name=title, exact=True)

    @allure.step("Создать задачу «{title}»")
    def add_task(self, title: str):
        self.editor.fill(title)
        self.editor.press("Enter")
