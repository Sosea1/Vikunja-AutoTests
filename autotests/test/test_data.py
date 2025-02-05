from http import HTTPStatus
import pytest


class TestData: ...


class TasksTestData(TestData):
    tasks_title_params = (
        pytest.param("tesTEW задача 1", HTTPStatus.CREATED, "tesTEW задача 1"),
        pytest.param(
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№ ♗☔',
            HTTPStatus.CREATED,
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№ ♗☔',
        ),
        pytest.param("    ", HTTPStatus.BAD_REQUEST, None),
        pytest.param("", HTTPStatus.BAD_REQUEST, None),
        pytest.param("   test 1 !    ", HTTPStatus.CREATED, "test 1 !"),
        pytest.param(
            "x**400", HTTPStatus.BAD_REQUEST, None
        ),  # тестирование ограничений поля - 400 символов
        pytest.param(11, HTTPStatus.BAD_REQUEST, None),
    )

    tasks_description_params = (
        pytest.param(
            "описание daggsdah ! YHNG", HTTPStatus.CREATED, "описание daggsdah ! YHNG"
        ),
        pytest.param(
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№ ♗☔\\n',
            HTTPStatus.CREATED,
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№ ♗☔\\n',
        ),
        pytest.param("    ", HTTPStatus.CREATED, "    "),
        pytest.param("", HTTPStatus.CREATED, ""),
        pytest.param("   test 1 !    ", HTTPStatus.CREATED, "   test 1 !    "),
        pytest.param(
            "x**1000000", HTTPStatus.BAD_REQUEST, None
        ),  # тестирование ограничений поля - миллион символов
        pytest.param(11, HTTPStatus.BAD_REQUEST, None),
    )

    # В документации написано, что priority может быть всем чем угодно из int
    # Как по мне, странное поведение, но раз так..
    tasks_priority_params = (
        pytest.param(4, HTTPStatus.CREATED, 4),
        pytest.param(-9223372036854775808, HTTPStatus.CREATED, -9223372036854775808),
        pytest.param(9223372036854775807, HTTPStatus.CREATED, 9223372036854775807),
        pytest.param("ab", HTTPStatus.BAD_REQUEST, None),
        pytest.param(9223372036854775808, HTTPStatus.BAD_REQUEST, None),
        pytest.param(-9223372036854775809, HTTPStatus.BAD_REQUEST, None),
        pytest.param(0.31, HTTPStatus.BAD_REQUEST, None),
    )
