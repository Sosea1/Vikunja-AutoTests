from steps.allure_steps import AllureSteps
from utils.api_client import ApiClient


class ApiFacade:
    def __init__(self) -> None:
        self.api_client = ApiClient()
        self.allure_steps = AllureSteps(api_client=self.api_client)
