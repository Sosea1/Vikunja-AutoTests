from pydantic import Field

from common_lib.api.models.api_base_model import ApiBaseModel
from common_lib.api.models.file import File
from common_lib.api.models.label import Label
from common_lib.api.models.subscription import Subscription
from common_lib.api.models.user import User
from common_lib.utils import fakers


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
    title: str = Field(default_factory=fakers.task_title)
    description: str = Field(default_factory=fakers.description)
    due_date: str | None = None
    priority: int = Field(default_factory=fakers.priority)
    repeat_after: int = 0
    repeat_mode: int = 0
    labels: list[Label] | None = None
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
    reactions: dict[str, list[User]] | None = None
    related_tasks: object | None = None
    reminders: list[TaskReminder] | None = None
    start_date: str | None = None
    subscription: Subscription | None = None
    updated: str | None = None


class Task(DefaultTask):
    id: int
    title: str
    description: str
    priority: int
    project_id: int
    done: bool
    is_favorite: bool
