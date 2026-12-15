from pydantic import Field

from common_lib.api.models.api_base_model import ApiBaseModel
from common_lib.api.models.subscription import Subscription
from common_lib.api.models.user import User
from common_lib.api.models.view import View
from common_lib.utils import fakers


class DefaultProject(ApiBaseModel):
    id: int | None = None
    title: str = Field(default_factory=fakers.project_title)
    description: str | None = Field(default_factory=fakers.description)

    background_blur_hash: str | None = None
    background_information: object | None = None
    created: str | None = None
    hex_color: str | None = None
    identifier: str | None = None
    is_archived: bool | None = None
    is_favorite: bool | None = None
    owner: User | None = None
    parent_project_id: int | None = None
    position: int | None = None
    subscription: Subscription | None = None
    updated: str | None = None
    views: list[View] | None = None


class Project(DefaultProject):
    id: int
    title: str
    views: list[View]

    @property
    def list_id(self) -> int:
        return next(view.id for view in self.views if view.view_kind == "list")
