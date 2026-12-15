from http import HTTPStatus

import pytest
import requests

from common_lib.api.api_client import ApiClient
from common_lib.api.api_facade import ApiFacade
from common_lib.api.models.authentication import AuthUser
from common_lib.api.models.project import DefaultProject
from common_lib.api.models.task import DefaultTask


@pytest.fixture(scope="session")
def api(base_url):
    with requests.Session() as session:
        yield ApiFacade(ApiClient(base_url, session))


@pytest.fixture(scope="session")
def account(api):
    user = AuthUser()
    response = api.allure_steps.register(user)
    assert response.status_code == HTTPStatus.OK
    return user


@pytest.fixture(scope="session")
def login(api, account):
    return api.allure_steps.login(account)


@pytest.fixture
def project(api, login):
    response = api.allure_steps.create_project(DefaultProject())
    assert response.status_code == HTTPStatus.CREATED
    project = response.model
    try:
        yield project
    finally:
        assert api.allure_steps.delete_project(project.id).status_code == HTTPStatus.OK


@pytest.fixture
def task(api, project):
    response = api.allure_steps.create_task(project.id, DefaultTask())
    assert response.status_code == HTTPStatus.CREATED
    return response.model
