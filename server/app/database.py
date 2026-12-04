from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import DATABASE_URL

# 1. Создаем движок (engine)
# echo=True будет выводить SQL-запросы в консоль (удобно для отладки, потом можно выключить)
engine = create_engine(DATABASE_URL, echo=True)

# 2. Создаем фабрику сессий
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Базовый класс для моделей (таблиц)
Base = declarative_base()

# 4. Функция-генератор для получения сессии БД в роутерах FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()