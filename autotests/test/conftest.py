from consts.tests_consts import TestConsts
import pytest
from models.authentication import AuthUser, Authentication
from models.project import DefaultProject
from utils.api_facade import ApiFacade
from pytest_check import check


@pytest.fixture(scope="session")
def api() -> ApiFacade:
    return ApiFacade()


@pytest.fixture(scope="session")
def login(api):
    api.allure_steps.register(AuthUser())
    response = api.allure_steps.login(AuthUser(email=None))
    json = response.json()
    return Authentication(token="Bearer " + json["token"])


@pytest.fixture(scope="session")
def create_main_test_project(api, login):
    response = api.allure_steps.create_project(
        project=DefaultProject(title=TestConsts.MAIN_PROJECT_TITLE), login=login
    )
    model = response.model
    return model


@pytest.fixture(scope="session")
def delete_main_test_project(api, login, create_main_test_project):
    yield
    project_id = create_main_test_project.id
    response = api.allure_steps.delete_project(project_id=project_id, login=login)
    model = response.model
    return model


@pytest.fixture(scope="function")
def delete_tasks_in_project(api, login, create_main_test_project):
    yield
    project_views = create_main_test_project.views
    view_id = None
    for view in project_views:
        if view.title == "List":
            view_id = view.id
            break
    response = api.allure_steps.get_task_in_project(
        login=login, project_id=create_main_test_project.id, view_id=view_id
    )
    for task in response.model:
        api.allure_steps.delete_task(login=login, task_id=task["id"])
