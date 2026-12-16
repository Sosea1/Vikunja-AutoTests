from http import HTTPStatus

import allure
import pytest
import requests

from common_lib.api.allure_steps import AllureSteps
from common_lib.api.api_client import ApiClient
from common_lib.api.models.authentication import AuthUser

pytestmark = [
    pytest.mark.api,
    allure.parent_suite("REST API"),
    allure.suite("Права доступа"),
    allure.feature("Права доступа"),
]


@pytest.fixture(scope="session")
def other_account():
    return AuthUser()


@pytest.fixture(scope="session")
def other_user(base_url, other_account):
    with requests.Session() as session:
        steps = AllureSteps(ApiClient(base_url, session))
        assert steps.register(other_account).status_code == HTTPStatus.OK
        steps.login(other_account)
        yield steps


@allure.title("Чтение задачи без токена")
def test_missing_token(base_url, task):
    with requests.Session() as session:
        response = ApiClient(base_url, session).get(f"/tasks/{task.id}")
    assert response.status_code == HTTPStatus.UNAUTHORIZED


@allure.title("Чтение задачи с некорректным токеном")
def test_invalid_token(base_url, task):
    with requests.Session() as session:
        session.headers["Authorization"] = "Bearer invalid-token"
        response = ApiClient(base_url, session).get(f"/tasks/{task.id}")
    assert response.status_code == HTTPStatus.UNAUTHORIZED


@allure.title("Чужая задача в закрытом проекте недоступна")
def test_private_task(api, task, other_user):
    assert api.task(task.id).id == task.id
    response = other_user.get_task(task.id)
    assert response.status_code == HTTPStatus.FORBIDDEN


@allure.title("Пользователь без доступа к проекту не может изменить задачу")
def test_update_private_task(api, task, other_user):
    original = api.task(task.id)
    edited = original.model_copy(update={"title": "Изменённое название"})

    response = other_user.update_task(task.id, edited)
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert api.task(task.id) == original


@allure.title("Пользователь без доступа к проекту не может удалить задачу")
def test_delete_private_task(api, task, other_user):
    original = api.task(task.id)

    response = other_user.delete_task(task.id)
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert api.task(task.id) == original


@allure.title("Выдача и отзыв доступа к проекту только для чтения")
def test_read_only_access(steps, api, project, task, other_account, other_user):
    original = api.task(task.id)
    grant = steps.grant_read_access(project.id, other_account.username)
    assert grant.status_code == HTTPStatus.CREATED

    visible = other_user.get_task(task.id)
    assert visible.status_code == HTTPStatus.OK
    assert visible.model.title == original.title

    edited = original.model_copy(update={"title": "Изменённое название"})
    assert other_user.update_task(task.id, edited).status_code == HTTPStatus.FORBIDDEN
    assert other_user.delete_task(task.id).status_code == HTTPStatus.FORBIDDEN
    assert api.task(task.id) == original

    revoked = steps.revoke_access(project.id, other_account.username)
    assert revoked.status_code == HTTPStatus.OK
    assert other_user.get_task(task.id).status_code == HTTPStatus.FORBIDDEN
    assert api.task(task.id) == original
