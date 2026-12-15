from common_lib.api.allure_steps import AllureSteps
from common_lib.api.api_client import ApiClient
from common_lib.api.models.project import Project
from common_lib.api.models.task import Task


class ApiFacade:
    def __init__(self, api_client: ApiClient) -> None:
        self.api_client = api_client
        self.allure_steps = AllureSteps(api_client=self.api_client)

    def task(self, task_id: int) -> Task:
        response = self.allure_steps.get_task(task_id)
        assert response.status_code == 200
        return response.model

    def tasks(self, project: Project) -> list[Task]:
        return self.allure_steps.get_task_in_project(project.id, project.list_id).model

    def set_done(self, task: Task, done: bool):
        updated = task.model_copy(update={"done": done})
        response = self.allure_steps.update_task(task.id, updated)
        assert response.status_code == 200
        assert response.model.done is done
