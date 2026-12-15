from http import HTTPStatus

import pytest


def long_description():
    return "x" * 1_000_000


class TasksTestData:
    tasks_title_params = (
        pytest.param("Проверка задачи", HTTPStatus.CREATED, "Проверка задачи"),
        pytest.param(
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№',
            HTTPStatus.CREATED,
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№',
        ),
        pytest.param(
            "    ", HTTPStatus.BAD_REQUEST, None,
            marks=pytest.mark.xfail(
                reason="API принимает название из одних пробелов",
                raises=pytest.fail.Exception,
                strict=True,
            ),
        ),
        pytest.param("", HTTPStatus.BAD_REQUEST, None),
        pytest.param(
            "   test 1 !    ", HTTPStatus.CREATED, "test 1 !",
            marks=pytest.mark.xfail(
                reason="API сохраняет пробелы по краям названия",
                raises=pytest.fail.Exception,
                strict=True,
            ),
        ),
        pytest.param(
            "x" * 400, HTTPStatus.BAD_REQUEST, None,
            marks=pytest.mark.xfail(
                reason="API принимает название из 400 символов",
                raises=pytest.fail.Exception,
                strict=True,
            ),
        ),
        pytest.param(11, HTTPStatus.BAD_REQUEST, None),
    )

    tasks_description_params = (
        pytest.param("Описание задачи", HTTPStatus.CREATED, "Описание задачи"),
        pytest.param(
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№\\n',
            HTTPStatus.CREATED,
            r'!@#$%^&*()_+-=[]\\;;\':"{}|<>,.?/`~№\\n',
        ),
        pytest.param("    ", HTTPStatus.CREATED, "    "),
        pytest.param("", HTTPStatus.CREATED, ""),
        pytest.param("   test 1 !    ", HTTPStatus.CREATED, "   test 1 !    "),
        pytest.param(
            long_description, HTTPStatus.BAD_REQUEST, None,
            marks=pytest.mark.xfail(
                reason="API принимает описание из миллиона символов",
                raises=pytest.fail.Exception,
                strict=True,
            ),
        ),
        pytest.param(11, HTTPStatus.BAD_REQUEST, None),
    )

    tasks_priority_params = (
        pytest.param(4, HTTPStatus.CREATED, 4),
        pytest.param(-9223372036854775808, HTTPStatus.CREATED, -9223372036854775808),
        pytest.param(9223372036854775807, HTTPStatus.CREATED, 9223372036854775807),
        pytest.param("ab", HTTPStatus.BAD_REQUEST, None),
        pytest.param(9223372036854775808, HTTPStatus.BAD_REQUEST, None),
        pytest.param(-9223372036854775809, HTTPStatus.BAD_REQUEST, None),
        pytest.param(0.31, HTTPStatus.BAD_REQUEST, None),
    )
