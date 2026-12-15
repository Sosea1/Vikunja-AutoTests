import allure
from requests import Session


class ApiClient:
    def __init__(self, base_url: str, session: Session):
        self.base_address = base_url + "/api/v1"
        self.session = session

    def request(self, method, path, **kwargs):
        with allure.step(f"{method} {path}"):
            return self.session.request(
                method, self.base_address + path, timeout=(3, 10), **kwargs
            )

    def get(self, path, params=None):
        return self.request("GET", path, params=params)

    def post(self, path, json):
        return self.request("POST", path, json=json)

    def put(self, path, json):
        return self.request("PUT", path, json=json)

    def delete(self, path):
        return self.request("DELETE", path)
