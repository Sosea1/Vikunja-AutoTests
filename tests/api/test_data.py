import pytest


class TasksTestData:
    titles = (
        pytest.param("Проверка задачи", id="cyrillic"),
        pytest.param(r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№', id="special-characters"),
        pytest.param("x" * 400, id="400-characters"),
    )

    descriptions = (
        pytest.param("Описание задачи", id="cyrillic"),
        pytest.param(r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№\\n', id="special-characters"),
        pytest.param("    ", id="spaces"),
        pytest.param("", id="empty"),
        pytest.param("   test 1 !    ", id="outer-spaces"),
    )

    priorities = (
        pytest.param(4, id="urgent"),
        pytest.param(-(2**63), id="int64-min"),
        pytest.param(2**63 - 1, id="int64-max"),
    )

    invalid_fields = (
        pytest.param({"title": ""}, id="empty-title"),
        pytest.param({"title": 11}, id="numeric-title"),
        pytest.param({"description": 11}, id="numeric-description"),
        pytest.param({"priority": "ab"}, id="text-priority"),
        pytest.param({"priority": 2**63}, id="overflow"),
        pytest.param({"priority": -(2**63) - 1}, id="underflow"),
        pytest.param({"priority": 0.31}, id="fraction"),
    )
