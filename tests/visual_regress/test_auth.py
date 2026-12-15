import allure
import pytest

pytestmark = [
    pytest.mark.ui,
    pytest.mark.visual,
    allure.parent_suite("Визуальный регресс"),
    allure.suite("Вход и регистрация"),
    allure.feature("Вход и регистрация"),
]


@allure.title("Страница входа")
def test_login_page(login_page, expect_snapshot):
    login_page.open()
    expect_snapshot(login_page.page, "login")


@allure.title("Страница регистрации")
def test_register_page(register_page, expect_snapshot):
    register_page.open()
    expect_snapshot(register_page.page, "register")
