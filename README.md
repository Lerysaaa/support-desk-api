# Support Desk API

Backend-сервис для регистрации и обработки обращений пользователей. Проект показывает базовый production-подход к Python backend: разделение API, бизнес-логики и базы данных, миграции, тесты, контейнеризация и CI.

## Возможности

- создание и просмотр пользователей;
- создание, просмотр и фильтрация заявок;
- назначение исполнителя и изменение приоритета;
- контролируемые переходы между статусами `new`, `in_progress`, `resolved`, `closed`;
- комментарии к заявкам;
- пагинация и единообразные HTTP-ошибки;
- Swagger-документация на `/docs`;
- PostgreSQL в Docker и SQLite для локального запуска;
- миграции Alembic, тесты pytest и CI через GitHub Actions.

## Стек

Python 3.11, FastAPI, SQLAlchemy 2, PostgreSQL, Alembic, Pydantic, pytest, Docker Compose, GitHub Actions.

## Быстрый запуск через Docker

```bash
docker compose up --build
```

После запуска:

- API: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- проверка состояния: <http://localhost:8000/health>

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env
```

Для простого запуска без PostgreSQL удалите строку `DATABASE_URL` из `.env`: приложение использует `support.db` (SQLite).

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

## Тесты и проверка кода

```bash
ruff check .
pytest
```

## Основные эндпоинты

| Метод | Путь | Назначение |
|---|---|---|
| `GET` | `/health` | Проверка состояния сервиса |
| `POST` | `/api/v1/users` | Создать пользователя |
| `GET` | `/api/v1/users` | Получить список пользователей |
| `POST` | `/api/v1/tickets` | Создать заявку |
| `GET` | `/api/v1/tickets` | Получить и отфильтровать заявки |
| `GET` | `/api/v1/tickets/{id}` | Получить заявку |
| `PATCH` | `/api/v1/tickets/{id}` | Обновить заявку или её статус |
| `POST` | `/api/v1/tickets/{id}/comments` | Добавить комментарий |
| `GET` | `/api/v1/tickets/{id}/comments` | Получить комментарии |

## Бизнес-правила статусов

```text
new -> in_progress -> resolved -> closed
  \---------------------------> closed
                  resolved -> in_progress
```

Закрытую заявку нельзя повторно открыть или комментировать. Некорректный переход возвращает `409 Conflict`.

## Структура

```text
app/
├── api/routes/      # HTTP-эндпоинты
├── core/            # настройки
├── db/              # подключение к БД
├── models/          # SQLAlchemy-модели
├── schemas/         # Pydantic-схемы
├── services/        # бизнес-логика
└── main.py          # создание FastAPI-приложения
tests/               # интеграционные API-тесты
alembic/             # миграции базы данных
```

## Пример запроса

```bash
curl -X POST http://localhost:8000/api/v1/users \
  -H "Content-Type: application/json" \
  -d '{"name":"Valeria Yudina","email":"valeria@example.com"}'
```

Проект создан как учебное портфолио для демонстрации навыков Python backend-разработки.
