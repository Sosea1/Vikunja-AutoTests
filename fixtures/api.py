from http import HTTPStatus

import pytest
import requests

from common_lib.api.allure_steps import AllureSteps
from common_lib.api.api_client import ApiClient
from common_lib.api.api_facade import ApiFacade
from common_lib.api.models.authentication import AuthUser
from common_lib.api.models.project import DefaultProject
from common_lib.api.models.task import DefaultTask


@pytest.fixture(scope="session")
def steps(base_url):
    with requests.Session() as session:
        yield AllureSteps(ApiClient(base_url, session))


@pytest.fixture(scope="session")
def api(steps):
    return ApiFacade(steps)


@pytest.fixture(scope="session")
def account(steps):
    user = AuthUser()
    response = steps.register(user)
    assert response.status_code == HTTPStatus.OK
    return user


@pytest.fixture(scope="session")
def login(steps, account):
    return steps.login(account)


@pytest.fixture
def project(steps, login):
    response = steps.create_project(DefaultProject())
    assert response.status_code == HTTPStatus.CREATED
    project = response.model
    try:
        yield project
    finally:
        assert steps.delete_project(project.id).status_code == HTTPStatus.OK


@pytest.fixture
def task(steps, project):
    response = steps.create_task(project.id, DefaultTask())
    assert response.status_code == HTTPStatus.CREATED
    return response.model
