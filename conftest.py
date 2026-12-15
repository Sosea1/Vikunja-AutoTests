import os

import pytest
from dotenv import load_dotenv

pytest_plugins = ("fixtures.api", "fixtures.pages", "fixtures.visual")


def pytest_addoption(parser):
    parser.addoption(
        "--update-snapshots", action="store_true", help="Обновить эталоны страниц"
    )


@pytest.fixture(scope="session")
def base_url():
    load_dotenv()
    return os.getenv("VIKUNJA_URL", "http://127.0.0.1:3456").rstrip("/")
