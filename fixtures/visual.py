import pytest

from common_lib.visual.visual_expect import VisualExpect


@pytest.fixture
def expect_snapshot(pytestconfig):
    return VisualExpect(
        pytestconfig.rootpath / "tests" / "baselines",
        update=pytestconfig.getoption("--update-snapshots"),
    )
