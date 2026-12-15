# Vikunja · API и UI автотесты

36 проверок для Vikunja 0.24.6 на Python 3.12. Тесты запускаются параллельно через pytest-xdist, результаты сохраняются в Allure.

| Набор | Проверки |
| --- | --- |
| [API](tests/api/test_tasks.py) · 25 | Создание, валидация полей, границы int64, чтение списка, обновление, завершение, повторное открытие и удаление |
| [Playwright](tests/ui) · 9 | Авторизация, переход к регистрации и восстановлению пароля, работа с задачами и избранным |
| [Visual](tests/visual_regress/test_auth.py) · 2 | Сравнение страниц входа и регистрации с PNG-эталонами |

Для примера откройте [test_reopen_task](tests/ui/test_task_details.py). Тест создаёт и завершает задачу через API, открывает её в Chromium, возвращает в работу и проверяет состояние кнопки и ответ API.

## Пример отчёта Allure

Три последовательных локальных прогона на Windows. Каждый запуск использует отдельную базу SQLite и два воркера pytest-xdist.

![Allure Report, 36 успешных проверок](docs/allure-report.png)

## Структура

- [conftest.py](conftest.py) подключает [фикстуры](fixtures) API, страниц и визуальных проверок.
- [common_lib/api](common_lib/api) содержит ApiClient, ApiFacade, шаги Allure и модели Pydantic.
- [Генераторы Faker](common_lib/utils/fakers.py) создают пользователей, проекты и задачи. Граничные значения заданы отдельно в [TasksTestData](tests/api/test_data.py).
- [common_lib/pages](common_lib/pages) хранит локаторы и действия для каждой страницы. Переходы выполняет BasePage.
- [common_lib/visual](common_lib/visual) отвечает за снимки и сравнение пикселей.
- [tests](tests) содержит сценарии и эталоны. Страницы проекта и задачи в рамках одного теста используют общую вкладку. Следующий тест получает новый контекст.

## Быстрый запуск на Windows x64

Из корня проекта в PowerShell при свободном порте 3456 выполните

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium --only-shell
.\.venv\Scripts\python.exe scripts/run_windows.py
```

[Скрипт](scripts/run_windows.py) скачивает официальную сборку Vikunja, сверяет SHA-256, запускает сервер на loopback с временной SQLite и удаляет стенд после прогона. Для конкретного набора добавьте `-m api`, `-m "ui and not visual"` или `-m visual`. Перед запуском очищаются предыдущие результаты Allure.

## Docker Compose

Для уже подготовленного Python-окружения с установленными зависимостями и Chromium

```sh
docker compose up -d
# Дождитесь ответа от http://127.0.0.1:3456/api/v1/info
python -m pytest -n 2 --clean-alluredir
docker compose down
```

Для отдельного тестового стенда скопируйте [.env.example](.env.example) в `.env` и укажите адрес без `/api/v1`. Запускайте через `python -m pytest`. Нужна открытая регистрация. Каждый воркер создаёт пользователя, каждый тест с задачами получает отдельный проект. После теста проект удаляется. На постоянном стенде пользователи остаются.

## Визуальный регресс

[Эталоны](tests/baselines) сняты в Chromium на Windows с локалью en-US, светлой темой и окном 1366 × 768. Для сравнения используйте ту же платформу. На Linux можно запустить `python -m pytest -m "not visual"`.

При отличиях [компаратор](common_lib/visual/image_comparator.py) прикладывает expected, actual и diff к Allure. При разных размерах доступны оба исходных изображения. Отсутствие эталона считается ошибкой.

Снимок охватывает страницу целиком, включая содержимое ниже границы окна. На экране виден адрес стенда, поэтому для сравнения используйте 127.0.0.1 на порту 3456.

После согласованного изменения страницы обновите нужный снимок и проверьте PNG в Git перед коммитом.

```powershell
.\.venv\Scripts\python.exe scripts/run_windows.py -m visual -k login --update-snapshots
```

## Отчёты

[GitHub Actions](.github/workflows/tests.yml) запускает тесты на Windows и сохраняет allure-results как артефакт на 7 дней. Для локального просмотра с установленным Allure CLI выполните `allure serve allure-results`.
