from typing import TypedDict

from pydantic import Field

from models.api_base_model import ApiBaseModel
from models.subscription import Subscription
from models.user import User
from models.view import View
from utils.fakers import (
    random_list_of_strings,
    random_number,
    random_string,
    random_date,
)


class DefaultProject(ApiBaseModel):
    id: int | None = None
    title: str = Field(default_factory=lambda x: random_string(lenght=10))
    description: str | None = Field(default_factory=random_string)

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
