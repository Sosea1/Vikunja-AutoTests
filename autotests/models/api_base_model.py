from pydantic import BaseModel


class ApiBaseModel(BaseModel):
    code: int | None = None
    message: str | None = None
