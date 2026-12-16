from common_lib.api.allure_steps import AllureSteps
from common_lib.api.models.project import Project
from common_lib.api.models.task import Task


class ApiFacade:
    def __init__(self, steps: AllureSteps) -> None:
        self.steps = steps

    def task(self, task_id: int) -> Task:
        response = self.steps.get_task(task_id)
        assert response.status_code == 200
        return response.model

    def tasks(self, project: Project) -> list[Task]:
        return self.steps.get_task_in_project(project.id, project.list_id).model

    def set_done(self, task: Task, done: bool):
        updated = task.model_copy(update={"done": done})
        response = self.steps.update_task(task.id, updated)
        assert response.status_code == 200
        assert response.model.done is done
