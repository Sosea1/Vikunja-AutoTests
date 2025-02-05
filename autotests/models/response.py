from pydantic import BaseModel
from models.api_base_model import ApiBaseModel


class ResponseModel(BaseModel):
    status_code: int
    model: object | None
