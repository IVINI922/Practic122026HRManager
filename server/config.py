version: '3.8'

services:
  # Наша база данных
  db:
    image: mysql:8.0
    container_name: hr_ai_mysql
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: rootpassword
      MYSQL_DATABASE: hr_ai_db
      MYSQL_USER: hr_user
      MYSQL_PASSWORD: hr_password
    ports:
      - "3306:3306" # Пробрасываем порт, чтобы можно было подключаться извне (например, через DBeaver)
    volumes:
      - mysql_data:/var/lib/mysql

  # Наш FastAPI сервер
  server:
    build: ./server
    container_name: hr_ai_server
    restart: always
    ports:
      - "8000:8000"
    environment:
      - DB_HOST=db
      - DB_USER=hr_user
      - DB_PASSWORD=hr_password
      - DB_NAME=hr_ai_db
    depends_on:
      - db
    volumes:
      - ./server:/app # Синхронизируем папку, чтобы можно было менять код без пересборки

volumes:
  mysql_data: