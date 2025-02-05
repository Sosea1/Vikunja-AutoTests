from datetime import datetime
import json
from models.api_base_model import ApiBaseModel
from models.authentication import AuthUser, Authentication
from models.project import DefaultProject
from models.response import ResponseModel
from models.task import DefaultTask
from models.user import User
from utils.api_client import ApiClient
import allure


class AllureSteps:
    def __init__(self, api_client) -> None:
        self.api_client = api_client

    @allure.step("Регистрация пользователя")
    def register(self, auth_user: AuthUser) -> ResponseModel:
        url = "/register"
        payload = auth_user.model_dump()
        response = self.api_client.post(url, json=payload)
        return ResponseModel(
            status_code=response.status_code, model=User(**response.json())
        )

    @allure.step("Логин")
    def login(self, auth_user: AuthUser):
        url = "/login"
        payload = auth_user.model_dump()
        response = self.api_client.post(url, json=payload)
        return response

    @allure.step("Создание проекта")
    def create_project(
        self, login: Authentication, project: DefaultProject
    ) -> ResponseModel:
        url = "/projects"
        payload = project.model_dump_json()
        headers = {"Authorization": login.token, "Content-Type": "application/json"}

        response = self.api_client.put(url, data=payload, headers=headers)
        return ResponseModel(
            status_code=response.status_code, model=DefaultProject(**response.json())
        )

    @allure.step("Создание задачи")
    def create_task(
        self, project_id: int, login: Authentication, task: DefaultTask
    ) -> ResponseModel:
        url = f"/projects/{project_id}/tasks"
        payload = task.model_dump_json()

        headers = {"Authorization": login.token, "Content-Type": "application/json"}
        response = self.api_client.put(url, data=payload, headers=headers)
        return ResponseModel(
            status_code=response.status_code, model=DefaultTask(**response.json())
        )

    @allure.step("Получение всех задач в проекте")
    def get_task_in_project(
        self, login: Authentication, project_id: int, view_id: int
    ) -> ResponseModel:
        url = f"/projects/{project_id}/views/{view_id}/tasks"
        headers = {"Authorization": login.token, "Content-Type": "application/json"}
        response = self.api_client.get(url, headers=headers)
        return ResponseModel(status_code=response.status_code, model=response.json())

    @allure.step("Получение задачи")
    def get_task(self, login: Authentication, task_id: int) -> ResponseModel:
        url = f"/tasks/{task_id}"
        headers = {"Authorization": login.token, "Content-Type": "application/json"}
        response = self.api_client.get(url, headers=headers)
        return ResponseModel(
            status_code=response.status_code, model=DefaultTask(**response.json())
        )

    @allure.step("Удаление задачи")
    def delete_task(self, login: Authentication, task_id: int) -> ResponseModel:
        url = f"/tasks/{task_id}"
        headers = {"Authorization": login.token, "Content-Type": "application/json"}
        response = self.api_client.delete(url, headers=headers)
        return ResponseModel(
            status_code=response.status_code, model=DefaultTask(**response.json())
        )

    @allure.step("Обновление задачи")
    def update_task(
        self, login: Authentication, task_id: int, task: DefaultTask
    ) -> ResponseModel:
        url = f"/tasks/{task_id}"
        if isinstance(task, ApiBaseModel):
            payload = task.model_dump_json()
        else:
            payload = json.dumps(task)
        headers = {"Content-Type": "application/json", "Authorization": login.token}
        response = self.api_client.post(url, headers=headers, data=payload)
        return ResponseModel(
            status_code=response.status_code, model=DefaultTask(**response.json())
        )

    @allure.step("Удаление проекта")
    def delete_project(self, login: Authentication, project_id: int) -> ResponseModel:
        url = f"/projects/{project_id}"
        headers = {"Authorization": login.token, "Content-Type": "application/json"}
        response = self.api_client.delete(url, headers=headers)
        return ResponseModel(
            status_code=response.status_code, model=DefaultProject(**response.json())
        )
