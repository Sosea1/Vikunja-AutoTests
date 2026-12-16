from pydantic import BaseModel, ConfigDict


class ApiBaseModel(BaseModel):
    model_config = ConfigDict(strict=True)


class ApiMessage(BaseModel):
    code: int | None = None
    message: str
