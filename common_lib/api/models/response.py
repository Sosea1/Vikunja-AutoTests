from dataclasses import dataclass
from typing import Generic, TypeVar

from common_lib.api.models.api_base_model import ApiMessage

T = TypeVar("T")


@dataclass
class ResponseModel(Generic[T]):
    status_code: int
    model: T | ApiMessage

    @classmethod
    def parse(cls, response, model):
        schema = model if response.ok else ApiMessage
        return cls(response.status_code, schema.model_validate(response.json()))
