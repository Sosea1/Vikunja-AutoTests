import allure
from playwright.sync_api import Locator, Page, expect

from common_lib.api.models.task import Task
from common_lib.pages.base_page import BasePage


class TaskPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)

        self.complete_button = page.get_by_role("button", name="Mark task done!")
        self.reopen_button = page.get_by_role("button", name="Mark as undone")
        self.favorite_button = page.get_by_role("button", name="Add to Favorites")
        self.unfavorite_button = page.get_by_role(
            "button", name="Remove from Favorites"
        )

    def title(self, name: str) -> Locator:
        return self.page.get_by_role("heading", name=name, level=1, exact=True)

    def open(self, task: Task):
        self.open_page(f"/tasks/{task.id}")
        expect(self.title(task.title)).to_be_visible()

    def _save(self, task: Task, button: Locator):
        def is_update(response):
            return response.request.method == "POST" and response.url.endswith(
                f"/api/v1/tasks/{task.id}"
            )

        with self.page.expect_response(is_update, timeout=8000) as response:
            button.click()
        return response.value

    @allure.step("Завершить задачу")
    def complete(self, task: Task):
        return self._save(task, self.complete_button)

    @allure.step("Вернуть задачу в работу")
    def reopen(self, task: Task):
        response = self._save(task, self.reopen_button)
        assert response.ok, f"Task update failed: {response.status}"

    @allure.step("Добавить задачу в избранное")
    def add_to_favorites(self, task: Task):
        response = self._save(task, self.favorite_button)
        assert response.ok, f"Task update failed: {response.status}"
