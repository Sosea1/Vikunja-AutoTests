import allure
import pytest
from playwright.sync_api import expect

pytestmark = [
    pytest.mark.ui,
    allure.parent_suite("Playwright UI"),
    allure.suite("Карточка задачи"),
    allure.feature("Карточка задачи"),
]


@allure.title("Завершение задачи")
def test_complete_task(task_page, task, api):
    task_page.open(task)
    task_page.complete(task)
    expect(task_page.reopen_button).to_be_visible()
    assert api.task(task.id).done


@allure.title("Возврат задачи в работу")
def test_reopen_task(task_page, task, api):
    api.set_done(task, done=True)
    task_page.open(task)
    task_page.reopen(task)
    expect(task_page.complete_button).to_be_visible()
    assert not api.task(task.id).done


@allure.title("Добавление задачи в избранное")
def test_favorite_task(task_page, task, api):
    task_page.open(task)
    task_page.add_to_favorites(task)
    expect(task_page.unfavorite_button).to_be_visible()
    assert api.task(task.id).is_favorite
