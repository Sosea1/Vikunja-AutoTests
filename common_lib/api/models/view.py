from common_lib.api.models.api_base_model import ApiBaseModel


class BucketConfiguration(ApiBaseModel):
    filter: str | None = None
    title: str | None = None


class View(ApiBaseModel):
    id: int | None = None
    bucket_configuration: list[BucketConfiguration] | None = None
    bucket_configuration_mode: str | None = None
    created: str | None = None
    default_bucket_id: int | None = None
    done_bucket_id: int | None = None
    filter: dict | str | None = None
    position: int | None = None
    project_id: int | None = None
    title: str | None = None
    updated: str | None = None
    view_kind: str | None = None
