import os

import pytest
from dotenv import load_dotenv

pytest_plugins = ("fixtures.api", "fixtures.pages")


@pytest.fixture(scope="session")
def base_url():
    load_dotenv()
    return os.getenv("VIKUNJA_URL", "http://127.0.0.1:3456").rstrip("/")
