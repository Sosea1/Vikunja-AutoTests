from datetime import datetime
from http import HTTPStatus
import json
from typing import Union
from utils.fakers import data_to_str
import pytest
from faker import Faker
import allure
from pytest_check import check
import random
from consts.tests_consts import TestConsts
from models.task import DefaultTask
from test.test_data import TasksTestData
import requests


@pytest.mark.tasks
class TestTasks:
    @allure.title("Создание задачи - проверка поля title")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "title, http_code, expected_title", TasksTestData.tasks_title_params
    )
    def test_create_task_title(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
        title: str,
        http_code: Union[HTTPStatus, str],
        expected_title: Union[None, str],
    ):
        with allure.step(f"Создание задачи с title = {title}"):
            if isinstance(title, str) and "**" in title:
                text_number = title.split("**")
            else:
                task = DefaultTask(description=title)
            task = DefaultTask(title=title)
            response = api.allure_steps.create_task(
                login=login, project_id=create_main_test_project.id, task=task
            )
            model = response.model
            with check:
                assert response.status_code == http_code

        if expected_title is not None:
            with allure.step(f"Проверка создания задачи"):
                response = api.allure_steps.get_task(login=login, task_id=model.id)
                model = response.model
                with check:
                    assert response.status_code == HTTPStatus.OK
                    assert model.title == expected_title
                    assert model.id != None
                    assert model.created != None
                    assert model.created_by != None

    @allure.title("Создание задачи - проверка поля description")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "text, http_code, expected_text", TasksTestData.tasks_description_params
    )
    def test_create_task_description(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
        text: str,
        http_code: Union[HTTPStatus, str],
        expected_text: Union[None, str],
    ):
        with allure.step(f"Создание задачи с description = {text}"):
            if isinstance(text, str) and "**" in text:
                text_number = text.split("**")
                task = DefaultTask(description=text_number[0] * int(text_number[1]))
            else:
                task = DefaultTask(description=text)
            response = api.allure_steps.create_task(
                login=login, project_id=create_main_test_project.id, task=task
            )
            model = response.model
            with check:
                assert response.status_code == http_code

        if expected_text is not None:
            with allure.step(f"Проверка создания задачи"):
                response = api.allure_steps.get_task(login=login, task_id=model.id)
                model = response.model
                with check:
                    assert response.status_code == HTTPStatus.OK
                    assert model.description == expected_text
                    assert model.id != None
                    assert model.created != None
                    assert model.created_by != None

    @allure.title("Создание задачи - проверка поля priority")
    @pytest.mark.create
    @pytest.mark.parametrize(
        "text, http_code, expected_text", TasksTestData.tasks_priority_params
    )
    def test_create_task_priority(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
        text: str,
        http_code: Union[HTTPStatus, str],
        expected_text: Union[None, str],
    ):
        with allure.step(f"Создание задачи с priority = {text}"):
            task = DefaultTask(priority=text)
            response = api.allure_steps.create_task(
                login=login, project_id=create_main_test_project.id, task=task
            )
            model = response.model
            with check:
                assert response.status_code == http_code

        if expected_text is not None:
            with allure.step(f"Проверка создания задачи"):
                response = api.allure_steps.get_task(login=login, task_id=model.id)
                model = response.model
                with check:
                    assert response.status_code == HTTPStatus.OK
                    assert model.priority == expected_text
                    assert model.id != None
                    assert model.created != None
                    assert model.created_by != None

    @allure.title("Получение всех задач в проекте")
    @pytest.mark.get
    def test_get_tasks_in_project(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
    ):
        with allure.step(f"Создание задач"):
            task_number = 10
            for i in range(task_number):
                response = api.allure_steps.create_task(
                    login=login,
                    project_id=create_main_test_project.id,
                    task=DefaultTask(),
                )
                with check:
                    assert response.status_code == HTTPStatus.CREATED
                model1 = response.model
                with allure.step(f"Проверка создания задачи"):
                    response = api.allure_steps.get_task(login=login, task_id=model1.id)
                    model2 = response.model
                    with check:
                        assert response.status_code == HTTPStatus.OK
                        assert model2.title == model1.title

        with allure.step(f"Получение задач в проекте"):
            project_views = create_main_test_project.views
            view_id = None
            for view in project_views:
                if view.title == "List":
                    view_id = view.id
                    break
            response = api.allure_steps.get_task_in_project(
                login=login, project_id=create_main_test_project.id, view_id=view_id
            )
            model = response.model
            with check:
                assert response.status_code == HTTPStatus.OK
                assert len(model) == task_number

    @allure.title("Удаление задачи")
    @pytest.mark.delete
    def test_delete_task(
        self, api, login, create_main_test_project, delete_main_test_project
    ):
        with allure.step(f"Создание задачи"):
            response = api.allure_steps.create_task(
                login=login, project_id=create_main_test_project.id, task=DefaultTask()
            )
            model = response.model
            with check:
                assert response.status_code == HTTPStatus.CREATED
        with allure.step(f"Удаление задачи с id = {model.id}"):
            response = api.allure_steps.delete_task(login=login, task_id=model.id)
            with check:
                assert response.status_code == HTTPStatus.OK
        with allure.step("Проверка удаления задачи"):
            response = api.allure_steps.get_task(login=login, task_id=model.id)
            with check:
                assert response.status_code == HTTPStatus.NOT_FOUND

    @allure.title("Обновление задачи")
    @pytest.mark.update
    def test_update_task(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
    ):
        with allure.step(f"Создание задачи"):
            response = api.allure_steps.create_task(
                login=login, project_id=create_main_test_project.id, task=DefaultTask()
            )
            model = response.model
            with check:
                assert response.status_code == HTTPStatus.CREATED

        with allure.step(f"Проверка создания задачи"):
            response = api.allure_steps.get_task(login=login, task_id=model.id)
            with check:
                assert response.status_code == HTTPStatus.OK

        with allure.step(f"Обновление задачи"):

            update_task = DefaultTask(id=model.id)
            response = api.allure_steps.update_task(
                login=login, task_id=model.id, task=update_task
            )
            with check:
                assert response.status_code == HTTPStatus.OK

        with allure.step(f"Проверка обновления задачи"):
            test_fields = [
                "title",
                "description",
                "priority",
                "due_date",
                "repeat_after",
                "repeat_mode",
            ]
            response = api.allure_steps.get_task(login=login, task_id=model.id)
            model = response.model.model_dump()
            update_task = update_task.model_dump()
            with check:
                assert response.status_code == HTTPStatus.OK
                for field in test_fields:
                    assert model[field] == update_task[field]

    @allure.title("Проверка выполнения задачи")
    @pytest.mark.update
    def test_task_done(
        self,
        api,
        login,
        create_main_test_project,
        delete_tasks_in_project,
        delete_main_test_project,
    ):
        with allure.step(f"Создание задачи"):
            response = api.allure_steps.create_task(
                login=login,
                project_id=create_main_test_project.id,
                task=DefaultTask(due_to=None),
            )
            model = response.model
            with check:
                assert response.status_code == HTTPStatus.CREATED
                assert model.done == False
        with allure.step(f"Выполнение задачи с id = {model.id}"):
            model.done = True
            response = api.allure_steps.update_task(
                login=login, task_id=model.id, task=model
            )
            with check:
                assert response.status_code == HTTPStatus.OK
            with allure.step("Проверка обновления задачи"):
                response = api.allure_steps.get_task(login=login, task_id=model.id)

                with check:
                    assert response.status_code == HTTPStatus.OK
                    assert response.model.done == True

        with allure.step("Проверка отсутствия задачи в проекте"):
            project_views = create_main_test_project.views
            view_id = None
            for view in project_views:
                if view.title == "List":
                    view_id = view.id
                    break
            response = api.allure_steps.get_task_in_project(
                login=login, project_id=create_main_test_project.id, view_id=view_id
            )
            with check:
                assert response.status_code == HTTPStatus.OK
            is_in_project = False
            for task in response.model:
                if task["id"] == model.id:
                    is_in_project = True
                    break
            with check:
                assert is_in_project == False
