from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base

# Импортируем роутеры
from app.api.llm import router as llm_router
from app.api.vacancies import router as vacancies_router
from app.api.candidates import router as candidates_router
from app.api.applications import router as applications_router
from app.api.letters import router as letters_router
from app.api.auth import router as auth_router

# ИМПОРТИРУЕМ ВСЕ МОДЕЛИ (важно для создания таблиц!)
from app.models.user import User
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.letter import Letter, LetterTemplate # <--- ДОБАВЛЯЕМ LetterTemplate

# Создаем приложение
app = FastAPI(
    title="HR AI API",
    description="API для автоматизации скрининга резюме",
    version="0.1.0"
)

# Настраиваем CORS, чтобы фронтенд (Vue) и расширение могли обращаться к серверу
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "chrome-extension://*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаем таблицы в базе данных при запуске сервера
@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine) 
    print("Сервер запущен, таблицы БД проверены/созданы!")

# Подключаем роутеры
app.include_router(llm_router)
app.include_router(vacancies_router)
app.include_router(candidates_router)
app.include_router(applications_router)
app.include_router(letters_router)
app.include_router(auth_router)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "HR AI Server is running"}