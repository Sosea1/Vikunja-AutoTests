from http import HTTPStatus

import allure
import pytest

from common_lib.api.models.task import DefaultTask
from common_lib.utils import fakers
from tests.api.test_data import TasksTestData

pytestmark = [
    pytest.mark.api,
    allure.parent_suite("REST API"),
    allure.suite("Задачи"),
    allure.feature("Задачи"),
]


@pytest.mark.tasks
class TestTasks:
    @pytest.mark.create
    @pytest.mark.parametrize("title", TasksTestData.titles)
    @allure.title("Название задачи — {param_id}")
    def test_create_task_title(self, steps, api, project, title):
        response = steps.create_task(project.id, DefaultTask(title=title))
        assert response.status_code == HTTPStatus.CREATED

        saved = api.task(response.model.id)
        assert saved.title == title
        assert saved.project_id == project.id
        assert saved.created is not None
        assert saved.created_by is not None

    @pytest.mark.create
    @pytest.mark.parametrize("description", TasksTestData.descriptions)
    @allure.title("Описание задачи — {param_id}")
    def test_create_task_description(self, steps, api, project, description):
        response = steps.create_task(project.id, DefaultTask(description=description))
        assert response.status_code == HTTPStatus.CREATED
        assert api.task(response.model.id).description == description

    @pytest.mark.create
    @allure.title("Сохранение описания из миллиона символов")
    def test_long_description(self, steps, api, project):
        description = "x" * 1_000_000
        response = steps.create_task(project.id, DefaultTask(description=description))
        assert response.status_code == HTTPStatus.CREATED
        assert api.task(response.model.id).description == description

    @pytest.mark.create
    @pytest.mark.parametrize("priority", TasksTestData.priorities)
    @allure.title("Приоритет задачи — {param_id}")
    def test_create_task_priority(self, steps, api, project, priority):
        response = steps.create_task(project.id, DefaultTask(priority=priority))
        assert response.status_code == HTTPStatus.CREATED
        assert api.task(response.model.id).priority == priority

    @pytest.mark.create
    @pytest.mark.parametrize("fields", TasksTestData.invalid_fields)
    @allure.title("Некорректные данные задачи — {param_id}")
    def test_invalid_task(self, steps, api, project, fields):
        response = steps.create_task(project.id, DefaultTask(), **fields)
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert not api.tasks(project)

    @pytest.mark.create
    @pytest.mark.xfail(
        reason="VIK-01: API принимает пробелы",
        strict=True,
        raises=pytest.fail.Exception,
    )
    @allure.title("Нельзя создать задачу с названием из пробелов")
    def test_blank_title(self, steps, api, project):
        response = steps.create_task(project.id, DefaultTask(title="    "))
        if response.status_code == HTTPStatus.CREATED:
            assert api.task(response.model.id).title == "    "
            pytest.fail("API сохранил название из четырёх пробелов")
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert not api.tasks(project)

    @pytest.mark.create
    @pytest.mark.xfail(
        reason="VIK-02: API сохраняет крайние пробелы",
        strict=True,
        raises=pytest.fail.Exception,
    )
    @allure.title("Удаление пробелов в начале и конце названия")
    def test_trim_title(self, steps, api, project):
        title = "   test 1 !    "
        response = steps.create_task(project.id, DefaultTask(title=title))
        assert response.status_code == HTTPStatus.CREATED
        saved = api.task(response.model.id)
        if saved.title == title:
            pytest.fail("API сохранил исходную строку без изменений")
        assert saved.title == title.strip()

    @allure.title("Получение всех задач в проекте")
    @pytest.mark.get
    def test_get_tasks_in_project(self, steps, api, project):
        with allure.step("Создание задач"):
            expected = {}
            for _ in range(10):
                response = steps.create_task(project.id, DefaultTask())
                assert response.status_code == HTTPStatus.CREATED
                model = response.model
                assert api.task(model.id).title == model.title
                expected[model.id] = model.title

        with allure.step("Получение задач в проекте"):
            response = steps.get_task_in_project(project.id, project.list_id)
            assert response.status_code == HTTPStatus.OK
            assert len(response.model) == 10
            assert {task.id: task.title for task in response.model} == expected

    @allure.title("Удаление задачи")
    @pytest.mark.delete
    def test_delete_task(self, steps, api, project, task):
        with allure.step(f"Удаление задачи с id = {task.id}"):
            response = steps.delete_task(task_id=task.id)
            assert response.status_code == HTTPStatus.OK
        with allure.step("Проверка удаления задачи"):
            response = steps.get_task(task_id=task.id)
            assert response.status_code == HTTPStatus.NOT_FOUND
            assert not api.tasks(project)

    @allure.title("Обновление задачи")
    @pytest.mark.update
    def test_update_task(self, steps, task):
        with allure.step("Обновление задачи"):
            update_task = DefaultTask(
                id=task.id, due_date=fakers.random_date(), repeat_after=3600
            )
            response = steps.update_task(task_id=task.id, task=update_task)
            assert response.status_code == HTTPStatus.OK

        with allure.step("Проверка обновления задачи"):
            test_fields = {
                "title",
                "description",
                "priority",
                "due_date",
                "repeat_after",
                "repeat_mode",
            }
            response = steps.get_task(task_id=task.id)
            assert response.status_code == HTTPStatus.OK
            assert response.model.model_dump(
                include=test_fields
            ) == update_task.model_dump(include=test_fields)

    @allure.title("Проверка выполнения задачи")
    @pytest.mark.update
    def test_task_done(self, api, project, task):
        assert task.done is False
        with allure.step("Выполнение задачи"):
            api.set_done(task, done=True)
            assert api.task(task.id).done is True

        with allure.step("Проверка отсутствия задачи в списке активных"):
            assert not api.tasks(project)

        with allure.step("Возврат задачи в работу"):
            api.set_done(task, done=False)
            saved = api.task(task.id)
            assert saved.done is False
            assert saved.description == task.description
            assert [item.id for item in api.tasks(project)] == [task.id]
