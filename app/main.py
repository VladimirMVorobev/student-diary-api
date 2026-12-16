"""Главный модуль приложения."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.diary import router as diary_router
from app.db.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация базы данных при запуске."""
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()


app = FastAPI(
    title="Student Diary API",
    description="Электронный дневник студента",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(diary_router)


@app.get("/", tags=["Health"])
async def health_check():
    """Проверка работоспособности сервиса."""
    return {"status": "ok", "service": "Student Diary API"}
