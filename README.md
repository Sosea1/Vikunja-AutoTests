# Автотесты Vikunja

Тесты для Vikunja 0.24.6 проверяют работу с задачами через REST API и веб-интерфейс, а также вёрстку страниц входа и регистрации.

## Результаты тестирования

[GitHub Actions](https://github.com/Sosea1/Vikunja-AutoTests/actions/runs/49533470615) · **32 passed, 4 xfailed** · 17,61 с

Все четыре `xfail` относятся к валидации полей задачи. В Allure они отображаются как `Skipped` и не входят в расчёт процента успешных тестов.

![Allure Report — API 21 passed и 4 xfailed, UI 9 passed, визуальный регресс 2 passed](docs/allure-report.png)

<details>
<summary>Расхождения при создании задачи · 4 xfail</summary>

| Данные запроса | Ожидание теста | Ответ Vikunja 0.24.6 |
| --- | --- | --- |
| `title` из четырёх пробелов | HTTP 400 | HTTP 201, задача создана |
| `title` с пробелами до и после текста | Сохранить текст без начальных и конечных пробелов | HTTP 201, пробелы сохранены |
| `title` длиной 400 символов | HTTP 400 | HTTP 201, задача создана |
| `description` длиной 1 000 000 символов | HTTP 400 | HTTP 201, задача создана |

</details>

## Запуск Vikunja и автотестов

Для обоих вариантов нужны Python 3.12 и свободный порт `3456`. Команды ниже выполняются в PowerShell из корня проекта.

### Установка зависимостей

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m playwright install chromium --only-shell
```

### Windows x64

```powershell
python scripts/run_windows.py
```

[Скрипт](scripts/run_windows.py) скачивает Vikunja, запускает сервер и выполняет тесты в двух процессах pytest-xdist. После прогона скрипт останавливает сервер и удаляет временную базу SQLite.

### Docker Compose

```powershell
docker compose up -d
```

Дождитесь ответа от [API Vikunja](http://127.0.0.1:3456/api/v1/info) и запустите тесты.

```powershell
python -m pytest -n 2 --clean-alluredir
```

Сервер останется доступен по адресу [http://127.0.0.1:3456](http://127.0.0.1:3456). Для остановки выполните `docker compose down`.

### Просмотр отчёта

Локальный отчёт открывается через Allure CLI.

```powershell
allure serve allure-results
```

В [GitHub Actions](.github/workflows/tests.yml) артефакт `allure-results` доступен семь дней.

<details>
<summary>Запуск отдельных тестов и обновление эталонов</summary>

| Что запустить | Команда для Windows |
| --- | --- |
| REST API | `python scripts/run_windows.py -m api` |
| Интерфейс | `python scripts/run_windows.py -m "ui and not visual"` |
| Визуальный регресс | `python scripts/run_windows.py -m visual` |
| Четыре проверки без обработки xfail | `python scripts/run_windows.py -m xfail --runxfail` |

При запуске через Docker те же маркеры можно передать в `python -m pytest`.

[Эталоны](tests/baselines) сняты в Chromium на Windows. Размер окна — 1366 × 768, локаль — `en-US`, тема — светлая. На снимках виден адрес сервера `127.0.0.1:3456`.

Для обновления эталона страницы входа выполните команду и проверьте изменения в `tests/baselines/login.png`.

```powershell
python scripts/run_windows.py -m visual -k login --update-snapshots
```

</details>

## О проекте

<details>
<summary>Структура проекта</summary>

```text
├── common_lib/
│   ├── api/
│   │   ├── models/             Модели запросов и ответов API
│   │   ├── api_client.py       Отправка HTTP-запросов
│   │   ├── api_facade.py       Общие операции с задачами
│   │   └── allure_steps.py     Шаги для работы с API
│   ├── pages/                  Классы страниц, локаторы и действия
│   ├── utils/fakers.py         Генерация тестовых данных
│   └── visual/                 Снимки страниц и сравнение изображений
├── fixtures/                   Фикстуры для API, браузера и визуальных тестов
├── tests/
│   ├── api/                    Тесты API и данные для параметризации
│   ├── ui/                     Сценарии на Playwright
│   ├── visual_regress/         Тесты на визуальный регресс
│   └── baselines/              Эталонные снимки страниц
├── scripts/run_windows.py      Запуск Vikunja и тестов на Windows
├── docker-compose.yml          Запуск Vikunja в Docker
├── conftest.py                 Подключение фикстур и параметры запуска
├── pytest.ini                  Настройки и маркеры pytest
└── requirements.txt            Зависимости проекта
```

</details>

<details>
<summary>Тестовый стенд и подготовка данных</summary>

В обоих вариантах запуска два воркера `pytest-xdist` работают с одним экземпляром Vikunja и общей базой SQLite. Каждый воркер регистрирует своего пользователя. Фикстура `project` создаёт проект для одного теста и удаляет его вместе с задачами после проверки.

- [API](common_lib/api) — `ApiClient` отправляет HTTP-запросы через `requests`. `AllureSteps` описывает операции с пользователями, проектами и задачами. `ApiFacade` объединяет эти операции для тестов и фикстур.
- [Тестовые данные](common_lib/utils/fakers.py) — модели Pydantic используют Faker для заполнения полей. Граничные значения заданы в [test_data.py](tests/api/test_data.py).
- [Интерфейс](common_lib/pages) — классы страниц содержат локаторы и действия Playwright. Каждый тест получает отдельный контекст браузера. Сохранённые изменения проверяются через API.

Для запуска на готовом стенде скопируйте [.env.example](.env.example) в `.env`, укажите `VIKUNJA_URL` без `/api/v1` и выполните `python -m pytest -m "not visual"`. На стенде должна быть разрешена регистрация. Тестовые пользователи остаются после прогона.

</details>

<details>
<summary>Список автотестов</summary>

### [REST API](tests/api/test_tasks.py) · 25 проверок

| Метод | Что проверяет |
| --- | --- |
| `test_create_task_title` | Кириллица, спецсимволы, пустая строка, пробелы, длинное название и неверный тип данных |
| `test_create_task_description` | Сохранение текста, пробелов, спецсимволов, пустого и длинного описания, обработка неверного типа |
| `test_create_task_priority` | Границы `int64`, выход за диапазон, строка и дробное число |
| `test_get_tasks_in_project` | Количество, идентификаторы и названия десяти созданных задач |
| `test_delete_task` | Удаление задачи из списка и ответ HTTP 404 при повторном запросе |
| `test_update_task` | Изменение названия, описания, приоритета, срока и параметров повтора |
| `test_task_done` | Завершение задачи, исключение из списка активных и возврат в работу с сохранением описания |

### [Playwright](tests/ui) · 9 сценариев

- [Авторизация](tests/ui/test_login.py) — сохранение сессии после перезагрузки, неверный пароль, переходы к регистрации и восстановлению пароля.
- [Проект](tests/ui/test_project.py) — создание задачи и открытие карточки из списка.
- [Карточка задачи](tests/ui/test_task_details.py) — завершение, возврат в работу и добавление в избранное.

### [Визуальный регресс](tests/visual_regress/test_auth.py) · 2 проверки

Playwright снимает страницы входа и регистрации целиком. Pixelmatch сравнивает снимки с эталонами. При расхождении в Allure прикладываются оба снимка и изображение различий. Если размеры страниц отличаются, в отчёт попадают оба снимка без обрезки.

</details>
