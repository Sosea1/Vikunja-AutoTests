from common_lib.api.models.api_base_model import ApiBaseModel


class Subscription(ApiBaseModel):
    id: int | None = None
    created: str | None = None
    entity: int | None = None
    entity_id: int | None = None
