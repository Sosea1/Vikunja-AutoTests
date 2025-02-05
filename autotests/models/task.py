from typing import TypedDict

from pydantic import Field
from models.api_base_model import ApiBaseModel
from models.file import File

from models.label import Label
from models.subscription import Subscription
from models.user import User
from utils.fakers import (
    random_list_of_strings,
    random_number,
    random_string,
    random_date,
)


class TaskAttachment(ApiBaseModel):
    created: str | None = None
    created_by: User | None = None
    file: File | None = None
    id: int | None = None
    task_id: int | None = None


class TaskReminder(ApiBaseModel):
    relative_period: int | None = None
    relative_to: str | None = None


class DefaultTask(ApiBaseModel):
    id: int | None = None
    title: object = Field(default_factory=random_string)
    description: object | None = Field(default_factory=random_string)
    due_date: str | None = Field(default_factory=lambda x: random_date())
    labels: None = None
    priority: object | None = Field(default_factory=lambda x: random_number(1, 5))
    repeat_after: int | None = Field(
        default_factory=lambda x: random_number(1, 9223372036854775807)
    )
    repeat_mode: int | None = Field(default_factory=lambda x: random_number(0, 2))
    labels: Label | None = None
    project_id: int | None = None
    done: bool | None = None

    assignees: list[User] | None = None
    attachments: list[TaskAttachment] | None = None
    bucket_id: int | None = None
    cover_image_attachment_id: int | None = None
    created: str | None = None
    created_by: User | None = None
    done_at: str | None = None
    end_date: str | None = None
    hex_color: str | None = None
    identifier: str | None = None
    index: int | None = None
    is_favorite: bool | None = None
    percent_done: int | None = None
    position: int | None = None
    reactions: list[User] | None = None
    related_tasks: object | None = None
    reminders: list[TaskReminder] | None = None
    start_date: str | None = None
    subscription: Subscription | None = None
    updated: str | None = None


class TaskList(ApiBaseModel):
    tasks: list[DefaultTask] | None = None
