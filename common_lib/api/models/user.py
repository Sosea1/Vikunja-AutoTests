from common_lib.api.models.api_base_model import ApiBaseModel


class User(ApiBaseModel):
    message: str | None = None
    id: int | None = None
    created: str | None = None
    email: str | None = None
    name: str | None = None
    updated: str | None = None
    username: str | None = None
