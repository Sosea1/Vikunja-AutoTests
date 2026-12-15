from common_lib.api.models.api_base_model import ApiBaseModel


class File(ApiBaseModel):
    created: str | None = None
    id: int | None = None
    mime: str | None = None
    name: str | None = None
    size: int | None = None
