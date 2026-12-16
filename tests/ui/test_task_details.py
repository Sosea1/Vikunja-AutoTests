import allure
import pytest
from playwright.sync_api import expect

from common_lib.api.models.task import DefaultTask

pytestmark = [
    pytest.mark.ui,
    allure.parent_suite("Playwright UI"),
    allure.suite("Карточка задачи"),
    allure.feature("Карточка задачи"),
]


@allure.title("Завершение задачи")
def test_complete_task(task_page, task, api):
    task_page.open(task)
    response = task_page.complete(task)
    assert response.ok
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


@pytest.mark.xfail(
    reason="VIK-03: при завершении задачи браузер округляет максимальный int64",
    strict=True,
    raises=pytest.fail.Exception,
)
@allure.title("Завершение задачи с максимальным приоритетом int64")
def test_complete_task_with_max_priority(task_page, steps, project, api):
    priority = 2**63 - 1
    created = steps.create_task(project.id, DefaultTask(priority=priority))
    assert created.status_code == 201
    task = created.model
    assert task.priority == priority

    task_page.open(task)
    response = task_page.complete(task)
    if response.status == 400:
        assert response.request.post_data_json["priority"] > priority
        assert "field=priority" in response.json()["message"]
        assert not api.task(task.id).done
        pytest.fail("Приоритет в запросе превышает максимум int64")

    assert response.ok
    expect(task_page.reopen_button).to_be_visible()
    saved = api.task(task.id)
    assert saved.done
    assert saved.priority == priority
