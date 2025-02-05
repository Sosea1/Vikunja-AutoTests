from datetime import datetime, time
from random import randint
import random
from datetime import datetime, timedelta

from faker import Faker

fake = Faker()

title = fake.text(max_nb_chars=20)


def random_number(start: int = 100, end: int = 1000) -> int:
    return randint(start, end)


def random_string(lenght: int = 20) -> str:
    return fake.text(max_nb_chars=lenght)


def random_list_of_strings(start: int = 9, end: int = 15) -> list[str]:
    return [random_string() for _ in range(randint(start, end))]


def random_date(min_year=datetime.now().year, max_year=2300, to_str: bool = True):
    start = datetime(min_year, 1, 1, 00, 00, 00)
    years = max_year - min_year + 1
    end = start + timedelta(days=365 * years)
    result = start + (end - start) * random.random()
    if to_str:
        return result.strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        return result


def data_to_str(data: datetime):
    return data.strftime("%Y-%m-%dT%H:%M:%SZ")
