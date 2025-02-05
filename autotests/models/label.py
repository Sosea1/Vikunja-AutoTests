from models.api_base_model import ApiBaseModel
from models.user import User


class Label(ApiBaseModel):
    created: str | None = None
    created_by: User | None = None
    description: str | None = None
    hex_color: str | None = None
    id: int | None = None
    title: str | None = None
    updated: str | None = None
