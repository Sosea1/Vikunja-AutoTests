import allure
import pytest
from playwright.sync_api import expect

from common_lib.utils import fakers

pytestmark = [
    pytest.mark.ui,
    allure.parent_suite("Playwright UI"),
    allure.suite("Проекты"),
    allure.feature("Проекты"),
]


@allure.title("Создание задачи в проекте")
def test_create_task(project_page, project, api):
    title = fakers.task_title()
    project_page.open(project)
    project_page.add_task(title)
    expect(project_page.task_link(title)).to_be_visible()
    assert [task.title for task in api.tasks(project)] == [title]


@allure.title("Открытие карточки из списка")
def test_open_from_list(project_page, project, task, task_page):
    project_page.open(project)
    project_page.task_link(task.title).click()
    expect(task_page.title(task.title)).to_be_visible()
