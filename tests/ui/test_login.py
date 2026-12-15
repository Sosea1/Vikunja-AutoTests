import allure
import pytest
from playwright.sync_api import expect

pytestmark = [
    pytest.mark.ui,
    allure.parent_suite("Playwright UI"),
    allure.suite("Авторизация"),
    allure.feature("Авторизация"),
]


@allure.title("Сохранение сессии после перезагрузки")
def test_login_survives_reload(login_page, account):
    login_page.open()
    login_page.sign_in(**account.credentials())
    expect(login_page.navigation).to_be_visible()
    login_page.page.reload()
    expect(login_page.navigation).to_be_visible()


@allure.title("Вход с неверным паролем")
def test_wrong_password(login_page, account):
    login_page.open()
    login_page.sign_in(account.username, "invalid-password")
    expect(login_page.error).to_be_visible()
    expect(login_page.submit).to_be_visible()


@allure.title("Переход к регистрации")
def test_registration_link(login_page, register_page):
    login_page.open()
    login_page.register_link.click()
    expect(register_page.email).to_be_visible()
    expect(register_page.submit).to_be_visible()


@allure.title("Переход к восстановлению пароля")
def test_password_reset_link(login_page):
    login_page.open()
    login_page.reset_link.click()
    expect(login_page.page).to_have_url("/get-password-reset")
    expect(login_page.reset_email).to_be_visible()
