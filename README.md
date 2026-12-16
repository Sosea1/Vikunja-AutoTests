# Автотесты Vikunja

[Vikunja](https://vikunja.io/) — сервис для управления проектами и задачами. Тесты проверяют права доступа, создание, редактирование и завершение задач. После действий в интерфейсе тесты запрашивают сохранённые данные через REST API.

[Ручные тестовые сценарии (PDF)](Тестовые%20сценарии.pdf) · [Список автотестов](#список-автотестов)

## Результаты тестирования

[Vikunja 0.24.6 · Ubuntu 24.04 · Chromium](https://github.com/Sosea1/Vikunja-AutoTests/actions/runs/49783291377) · **39 passed, 3 xfailed**

В Chromium не удаётся завершить задачу с максимальным приоритетом `int64`. Ещё две проверки относятся к пробелам в названии задачи. Все три случая помечены `xfail` и отображаются в Allure как `Skipped`. [Шаги воспроизведения](docs/bugs.md).

![Allure Report — 39 тестов прошли, 3 отмечены как Skipped](docs/allure-report.png)

<details>
<summary>Тестовые данные и вопросы к требованиям</summary>

- **Пробелы в названии.** Ожидания взяты из ручных сценариев для интерфейса. В API эти правила требуют уточнения. При изменении поведения `xfail(strict=True)` покажет неожиданно прошедший тест как ошибку.
- **Длина текста.** В [модели задачи](https://github.com/go-vikunja/vikunja/blob/v0.24.6/pkg/models/tasks.go#L56-L75) верхняя граница длины не задана. Тесты проверяют, что название из 400 символов и описание из 1 000 000 символов сохраняются целиком. Какие ограничения нужны для каждого поля?
- **Приоритет.** В [интерфейсе](https://github.com/go-vikunja/vikunja/blob/v0.24.6/frontend/src/constants/priorities.ts) доступны значения от 0 до 5. В API поле имеет тип `int64`. Тесты проверяют оба предела типа и отказ при выходе за них. Должен ли API ограничивать приоритет значениями из интерфейса?

</details>

## Запуск Vikunja и автотестов

Понадобятся Python 3.12 и свободный порт `3456`. Выполните команды из корня проекта в виртуальном окружении.

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium --only-shell
```

### Linux · Docker Compose

```bash
docker compose up -d
curl -fsS --retry 12 --retry-delay 2 --retry-all-errors http://127.0.0.1:3456/api/v1/info
python -m pytest -n 2 --clean-alluredir
docker compose down
```

В контейнере работает только Vikunja. Тесты запускаются на хосте. При остановке контейнера временная база SQLite удаляется.

### Windows x64 · PowerShell

```powershell
python scripts/run_windows.py
```

[Скрипт](scripts/run_windows.py) скачивает Vikunja, запускает сервер и тесты. После прогона останавливает сервер и удаляет временную базу SQLite.

### Просмотр отчёта через Allure CLI

```bash
allure serve allure-results
```

В [GitHub Actions](.github/workflows/tests.yml) тесты запускаются на Ubuntu 24.04. Артефакт `allure-results` хранится семь дней.

<details>
<summary>Запуск отдельных тестов и обновление эталонов</summary>

| Что запустить | Команда для Windows |
| --- | --- |
| REST API | `python scripts/run_windows.py -m api` |
| Интерфейс | `python scripts/run_windows.py -m "ui and not visual"` |
| Визуальный регресс | `python scripts/run_windows.py -m visual` |
| Проверки пробелов без xfail | `python scripts/run_windows.py -m xfail --runxfail` |

При запуске через Docker те же маркеры можно передать в `python -m pytest`.

[Эталоны](tests/baselines) для Ubuntu и Windows хранятся отдельно в `linux` и `win32`. Браузер Chromium, окно 1366 × 768, локаль `en-US`, светлая тема. На снимках виден адрес сервера `127.0.0.1:3456`.

Обновление эталона страницы входа на Windows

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

Каждый воркер `pytest-xdist` регистрирует своего пользователя. Для проверки доступа к чужой задаче создаётся второй пользователь. Фикстура `project` создаёт проект для одного теста и удаляет его вместе с задачами после проверки.

- [API](common_lib/api) — `ApiClient` отправляет HTTP-запросы через `requests`. `AllureSteps` описывает операции с пользователями, проектами и задачами. `ApiFacade` возвращает сохранённые задачи и меняет их статус.
- [Тестовые данные](common_lib/utils/fakers.py) — модели Pydantic используют Faker для заполнения полей. Граничные значения заданы в [test_data.py](tests/api/test_data.py).
- [Интерфейс](common_lib/pages) — классы страниц содержат локаторы и действия Playwright. Каждый тест получает отдельный контекст браузера. Сохранённые изменения проверяются через API.

Для запуска на готовом стенде скопируйте [.env.example](.env.example) в `.env`, укажите `VIKUNJA_URL` без `/api/v1` и выполните `python -m pytest -m "not visual"`. На стенде должна быть разрешена регистрация. Тестовые пользователи остаются после прогона.

</details>

<a id="список-автотестов"></a>
<details>
<summary>Список автотестов</summary>

### REST API · 30 проверок

[Доступ к задаче](tests/api/test_access.py) — запросы без токена и с некорректным токеном возвращают HTTP 401. Чтение, изменение и удаление чужой задачи возвращают HTTP 403. После попыток изменить или удалить задачу владелец проверяет, что все её поля остались прежними.

[Работа с задачами](tests/api/test_tasks.py)

| Метод | Что проверяет |
| --- | --- |
| `test_create_task_title` | Кириллица, спецсимволы и название из 400 символов |
| `test_blank_title`, `test_trim_title` | Название из пробелов и пробелы в начале и конце текста |
| `test_create_task_description`, `test_long_description` | Текст, пробелы, спецсимволы, пустая строка и длинное описание |
| `test_create_task_priority` | Сохранение приоритета, включая границы `int64` |
| `test_invalid_task` | HTTP 400 и отсутствие задачи при пустом названии, неверном типе поля или выходе за границы `int64` |
| `test_get_tasks_in_project` | Количество, идентификаторы и названия десяти созданных задач |
| `test_delete_task` | Удаление задачи из списка и ответ HTTP 404 при повторном запросе |
| `test_update_task` | Изменение названия, описания, приоритета, срока и параметров повтора |
| `test_task_done` | Завершение задачи, исключение из списка активных и возврат в работу с сохранением описания |

### [Playwright](tests/ui) · 10 сценариев

- [Авторизация](tests/ui/test_login.py) — сохранение сессии после перезагрузки, неверный пароль, переходы к регистрации и восстановлению пароля.
- [Проект](tests/ui/test_project.py) — создание задачи и открытие карточки из списка.
- [Карточка задачи](tests/ui/test_task_details.py) — завершение с обычным и максимальным приоритетом `int64`, возврат в работу и добавление в избранное.

### [Визуальный регресс](tests/visual_regress/test_auth.py) · 2 проверки

Playwright снимает страницы входа и регистрации целиком. Pixelmatch сравнивает снимки с эталонами. При расхождении в Allure прикладываются оба снимка и изображение различий. Если размеры страниц отличаются, в отчёт попадают оба снимка без обрезки.

</details>
