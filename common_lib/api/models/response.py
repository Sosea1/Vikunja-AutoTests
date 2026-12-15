from dataclasses import dataclass
from typing import Generic, TypeVar

from common_lib.api.models.api_base_model import ApiBaseModel

T = TypeVar("T")


@dataclass
class ResponseModel(Generic[T]):
    status_code: int
    model: T | ApiBaseModel

    @classmethod
    def parse(cls, response, model):
        schema = model if response.ok else ApiBaseModel
        return cls(response.status_code, schema.model_validate(response.json()))
