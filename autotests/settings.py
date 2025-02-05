from pydantic_settings import BaseSettings, SettingsConfigDict


class TestUser(BaseSettings):
    email: str = ""
    username: str = ""
    password: str = ""


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_nested_delimiter="."
    )

    vikunja_url: str
    allure_port: str
    test_user: TestUser = TestUser()
    vikunja_jwtsecret: int
    vikunja_port: str

    @property
    def api_url(self) -> str:
        return f"{self.vikunja_url}:{self.vikunja_port}/api/v1"


base_settings = Settings()
