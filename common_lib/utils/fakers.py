from datetime import UTC, datetime

from faker import Faker

from common_lib.api.task_consts import PriorityEnum

fake = Faker()


def username() -> str:
    name = fake.first_name().lower()
    return fake.numerify(f"{name}########")


def password() -> str:
    return fake.password(length=20)


def project_title() -> str:
    return (
        f"{fake.color_name()} {fake.random_element(('Portal', 'Dashboard', 'Mobile'))}"
    )


def task_title() -> str:
    action = fake.random_element(("Review", "Prepare", "Update"))
    subject = fake.random_element(
        ("release notes", "test plan", "API documentation", "regression checklist")
    )
    return f"{action} {subject}"


def description() -> str:
    return fake.sentence(nb_words=10)


def priority() -> int:
    return fake.random_int(PriorityEnum.NORMAL, PriorityEnum.RIGHT_NOW)


def random_date() -> str:
    due_date = fake.future_datetime(end_date="+90d", tzinfo=UTC)
    return date_to_str(due_date)


def date_to_str(date: datetime) -> str:
    return date.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
