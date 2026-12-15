import pytest
from playwright.sync_api import sync_playwright

from common_lib.pages.login_page import LoginPage
from common_lib.pages.project_page import ProjectPage
from common_lib.pages.register_page import RegisterPage
from common_lib.pages.task_page import TaskPage


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def new_page(browser, base_url):
    contexts = []

    def create(state=None):
        context = browser.new_context(
            storage_state=state,
            base_url=base_url,
            locale="en-US",
            timezone_id="UTC",
            viewport={"width": 1366, "height": 768},
            device_scale_factor=1,
            color_scheme="light",
            reduced_motion="reduce",
        )
        contexts.append(context)
        return context.new_page()

    yield create
    for context in contexts:
        context.close()


@pytest.fixture
def page(new_page):
    return new_page()


@pytest.fixture
def authorized_page(new_page, login, base_url):
    origin = {
        "origin": base_url,
        "localStorage": [{"name": "token", "value": login.token.get_secret_value()}],
    }
    return new_page({"cookies": [], "origins": [origin]})


@pytest.fixture
def login_page(page) -> LoginPage:
    return LoginPage(page)


@pytest.fixture
def register_page(page) -> RegisterPage:
    return RegisterPage(page)


@pytest.fixture
def project_page(authorized_page) -> ProjectPage:
    return ProjectPage(authorized_page)


@pytest.fixture
def task_page(authorized_page) -> TaskPage:
    return TaskPage(authorized_page)
