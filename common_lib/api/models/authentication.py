from pydantic import BaseModel, Field, SecretStr

from common_lib.utils import fakers


class AuthUser(BaseModel):
    username: str = Field(default_factory=fakers.username)
    email: str = Field(default_factory=lambda data: f"{data['username']}@example.com")
    password: SecretStr = Field(default_factory=lambda: SecretStr(fakers.password()))

    def credentials(self):
        return {"username": self.username, "password": self.password.get_secret_value()}


class Authentication(BaseModel):
    token: SecretStr
