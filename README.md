# Student Diary API

Итоговый проект — электронный дневник студента.

## Возможности

- Регистрация и JWT-авторизация
- Управление учебными предметами
- CRUD для оценок
- Статистика успеваемости
- Разграничение доступа
- Асинхронная база данных
- Миграции Alembic

## Технологии

Python, FastAPI, SQLAlchemy, SQLite,
Pydantic, Alembic, JWT, Pytest, Docker.

## Локальный запуск

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Создайте файл .env со случайным SECRET_KEY.

    python -m alembic upgrade head
    python -m uvicorn app.main:app --reload

Swagger: http://127.0.0.1:8000/docs

## Тестирование

    python -m pytest --cov=app

10 тестов пройдено.
Покрытие кода — 96%.

## Docker

    docker compose up --build

Конфигурация подготовлена.
Сборка и запуск Docker успешно проверены в GitHub Actions.

## Автор

Vladimir Vorobev
