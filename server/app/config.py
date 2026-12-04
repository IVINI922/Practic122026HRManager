from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Настройки базы данных
    db_user: str = "hr_user"
    db_password: str = "hr_password"
    db_host: str = "localhost" # По умолчанию для локального запуска без Docker
    db_port: int = 3306
    db_name: str = "hr_ai_db"

    # Ключи LLM (пока пустые)
    deepseek_api_key: str = ""

    # Конфигурация для чтения .env файла
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    jwt_secret: str = "super_secret_hr_ai_key_change_in_production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 60 * 24 * 7 # Токен живет 7 дней

# Создаем экземпляр настроек, который будем импортировать в других файлах
settings = Settings()

# Собираем URL для подключения к MySQL
# Формат: mysql+pymysql://user:password@host:port/dbname
DATABASE_URL = f"mysql+pymysql://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/{settings.db_name}"