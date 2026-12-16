import allure
from pydantic import TypeAdapter

from common_lib.api.api_client import ApiClient
from common_lib.api.models.api_base_model import ApiMessage
from common_lib.api.models.authentication import Authentication, AuthUser
from common_lib.api.models.project import DefaultProject, Project
from common_lib.api.models.response import ResponseModel
from common_lib.api.models.task import DefaultTask, Task
from common_lib.api.models.user import User


class AllureSteps:
    def __init__(self, api_client: ApiClient) -> None:
        self.api_client = api_client

    def register(self, auth_user: AuthUser) -> ResponseModel[User]:
        with allure.step("Регистрация пользователя"):
            payload = {**auth_user.credentials(), "email": auth_user.email}
            response = self.api_client.post("/register", json=payload)
            return ResponseModel.parse(response, User)

    def login(self, auth_user: AuthUser) -> Authentication:
        with allure.step("Вход в систему"):
            response = self.api_client.post("/login", json=auth_user.credentials())
            assert response.status_code == 200
            login = Authentication.model_validate(response.json())
            self.api_client.session.headers["Authorization"] = (
                f"Bearer {login.token.get_secret_value()}"
            )
            return login

    @allure.step("Создание проекта")
    def create_project(self, project: DefaultProject) -> ResponseModel[Project]:
        response = self.api_client.put(
            "/projects", json=project.model_dump(exclude_none=True)
        )
        return ResponseModel.parse(response, Project)

    @allure.step("Открыть доступ к проекту только для чтения")
    def grant_read_access(self, project_id: int, username: str):
        return self.api_client.put(
            f"/projects/{project_id}/users", json={"user_id": username, "right": 0}
        )

    @allure.step("Отозвать доступ к проекту")
    def revoke_access(self, project_id: int, username: str):
        return self.api_client.delete(f"/projects/{project_id}/users/{username}")

    def create_task(
        self, project_id: int, task: DefaultTask, **overrides
    ) -> ResponseModel[Task]:
        with allure.step("Создание задачи"):
            payload = task.model_dump(exclude_none=True)
            payload.update(overrides)
            response = self.api_client.put(
                f"/projects/{project_id}/tasks", json=payload
            )
            return ResponseModel.parse(response, Task)

    @allure.step("Получение всех задач в проекте")
    def get_task_in_project(
        self, project_id: int, view_id: int
    ) -> ResponseModel[list[Task]]:
        url = f"/projects/{project_id}/views/{view_id}/tasks"
        response = self.api_client.get(url)
        response.raise_for_status()
        tasks = TypeAdapter(list[Task]).validate_python(response.json() or [])
        return ResponseModel(response.status_code, tasks)

    @allure.step("Получение задачи")
    def get_task(self, task_id: int) -> ResponseModel[Task]:
        response = self.api_client.get(f"/tasks/{task_id}")
        return ResponseModel.parse(response, Task)

    @allure.step("Удаление задачи")
    def delete_task(self, task_id: int) -> ResponseModel:
        response = self.api_client.delete(f"/tasks/{task_id}")
        return ResponseModel.parse(response, ApiMessage)

    def update_task(self, task_id: int, task: DefaultTask) -> ResponseModel[Task]:
        with allure.step("Обновление задачи"):
            fields = {
                "title",
                "description",
                "priority",
                "done",
                "due_date",
                "repeat_after",
                "repeat_mode",
            }
            payload = task.model_dump(include=fields, exclude_none=True)
            response = self.api_client.post(f"/tasks/{task_id}", json=payload)
            return ResponseModel.parse(response, Task)

    @allure.step("Удаление проекта")
    def delete_project(self, project_id: int) -> ResponseModel:
        response = self.api_client.delete(f"/projects/{project_id}")
        return ResponseModel.parse(response, ApiMessage)
