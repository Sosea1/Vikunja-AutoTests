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
    @staticmethod
    def _create_and_check(api, project, field, value, http_code, expected):
        response = api.allure_steps.create_task(
            project.id, DefaultTask(), **{field: value}
        )
        if response.status_code == 201 and http_code == 400:
            pytest.fail("Задача создана, ожидался HTTP 400")

        assert response.status_code == http_code
        if http_code == HTTPStatus.BAD_REQUEST:
            assert not api.tasks(project)
            return

        with allure.step("Проверка создания задачи"):
            response = api.allure_steps.get_task(task_id=response.model.id)
            assert response.status_code == HTTPStatus.OK
            model = response.model
            assert model.project_id == project.id
            assert model.created is not None
            assert model.created_by is not None

            actual = getattr(model, field)
            if actual == value and value != expected:
                pytest.fail(f"Сохранено {actual!r}, ожидалось {expected!r}")
            assert actual == expected

    @allure.title("Создание задачи - проверка поля title — {param_id}")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "title, http_code, expected_title",
        TasksTestData.tasks_title_params,
        ids=[
            "cyrillic",
            "special-characters",
            "spaces",
            "empty",
            "outer-spaces",
            "400-characters",
            "number",
        ],
    )
    def test_create_task_title(self, api, project, title, http_code, expected_title):
        self._create_and_check(api, project, "title", title, http_code, expected_title)

    @allure.title("Создание задачи - проверка поля description — {param_id}")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "description, http_code, expected_description",
        TasksTestData.tasks_description_params,
        ids=[
            "cyrillic",
            "special-characters",
            "spaces",
            "empty",
            "outer-spaces",
            "million-characters",
            "number",
        ],
    )
    def test_create_task_description(
        self, api, project, description, http_code, expected_description
    ):
        if callable(description):
            description = description()
        self._create_and_check(
            api, project, "description", description, http_code, expected_description
        )

    @allure.title("Создание задачи - проверка поля priority — {param_id}")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "priority, http_code, expected_priority",
        TasksTestData.tasks_priority_params,
        ids=[
            "urgent",
            "int64-min",
            "int64-max",
            "text",
            "overflow",
            "underflow",
            "fraction",
        ],
    )
    def test_create_task_priority(
        self, api, project, priority, http_code, expected_priority
    ):
        self._create_and_check(
            api, project, "priority", priority, http_code, expected_priority
        )

    @allure.title("Получение всех задач в проекте")
    @pytest.mark.get
    def test_get_tasks_in_project(self, api, project):
        with allure.step("Создание задач"):
            expected = {}
            for _ in range(10):
                response = api.allure_steps.create_task(project.id, DefaultTask())
                assert response.status_code == HTTPStatus.CREATED
                model = response.model
                assert api.task(model.id).title == model.title
                expected[model.id] = model.title

        with allure.step("Получение задач в проекте"):
            response = api.allure_steps.get_task_in_project(project.id, project.list_id)
            assert response.status_code == HTTPStatus.OK
            assert len(response.model) == 10
            assert {task.id: task.title for task in response.model} == expected

    @allure.title("Удаление задачи")
    @pytest.mark.delete
    def test_delete_task(self, api, project, task):
        with allure.step(f"Удаление задачи с id = {task.id}"):
            response = api.allure_steps.delete_task(task_id=task.id)
            assert response.status_code == HTTPStatus.OK
        with allure.step("Проверка удаления задачи"):
            response = api.allure_steps.get_task(task_id=task.id)
            assert response.status_code == HTTPStatus.NOT_FOUND
            assert not api.tasks(project)

    @allure.title("Обновление задачи")
    @pytest.mark.update
    def test_update_task(self, api, task):
        with allure.step("Обновление задачи"):
            update_task = DefaultTask(
                id=task.id, due_date=fakers.random_date(), repeat_after=3600
            )
            response = api.allure_steps.update_task(task_id=task.id, task=update_task)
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
            response = api.allure_steps.get_task(task_id=task.id)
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
