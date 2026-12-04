import sys
import time
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.vacancy import Vacancy
from app.models.candidate import Candidate
from app.models.application import Application
from app.models.letter import Letter, LetterTemplate
from app.utils.security import get_password_hash
from app.services.llm_client import analyze_vacancy, evaluate_candidate, generate_letter
import json

def wait_for_db(max_retries=10, delay=3):
    """Ждем, пока база данных станет доступна."""
    for attempt in range(max_retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("База данных доступна!")
            return True
        except Exception as e:
            print(f"Попытка {attempt + 1}/{max_retries}: база данных недоступна ({e}). Ждем {delay} сек...")
            time.sleep(delay)
    print("Не удалось подключиться к базе данных. Проверьте, запущен ли MySQL.")
    return False

def seed_db():
    if not wait_for_db():
        sys.exit(1)

    db = SessionLocal()
    
    # 1. Создаем таблицы, если их нет
    Base.metadata.create_all(bind=engine)
    
    # Проверяем, есть ли уже данные, чтобы не дублировать
    if db.query(User).first():
        print("База данных уже содержит данные. Очистите её (docker compose down -v) и запустите снова.")
        db.close()
        return

    print("Начинаем заполнение базы...")

    # 2. Создаем тестового пользователя
    user = User(
        email="hr@test.ru",
        hashed_password=get_password_hash("password"),
        full_name="Тестовый HR"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print("Пользователь hr@test.ru создан.")

    # 3. Создаем шаблоны писем
    tmpl_invite = LetterTemplate(
        type="invite",
        content="Здравствуйте, [Имя]! Приглашаем вас на собеседование по вакансии [Вакансия]. Ждем вас!"
    )
    tmpl_reject = LetterTemplate(
        type="reject",
        content="Здравствуйте, [Имя]! К сожалению, мы вынуждены отказать по вакансии [Вакансия]. Причина: [Комментарий HR]."
    )
    db.add_all([tmpl_invite, tmpl_reject])
    db.commit()
    print("Шаблоны писем созданы.")

    # 4. Создаем вакансии
    vacancies_data = [
        {
            "title": "Python-разработчик (FastAPI)",
            "description": "Разработка backend для высоконагруженного сервиса.",
            "requirements": "Опыт Python от 2 лет. Знание FastAPI, SQLAlchemy, Docker. Понимание принципов REST API."
        },
        {
            "title": "Ассистент руководителя",
            "description": "Помощь генеральному директору, работа в офисе.",
            "requirements": "Уверенный MS Office, грамотная речь, английский B1, многозадачность."
        }
    ]
    
    vacancies = []
    for v in vacancies_data:
        full_text = f"Название: {v['title']}\nОписание: {v['description']}\nТребования: {v['requirements']}"
        ai_filters = analyze_vacancy(full_text)
        
        vacancy = Vacancy(
            title=v["title"],
            description=v["description"],
            requirements=v["requirements"],
            ai_filters=json.dumps(ai_filters, ensure_ascii=False),
            user_id=user.id
        )
        db.add(vacancy)
        db.commit()
        db.refresh(vacancy)
        vacancies.append(vacancy)
        print(f"Вакансия '{vacancy.title}' создана с AI-фильтрами.")

    # 5. Создаем кандидатов
    candidates_data = [
        {
            "name": "Алексей Смирнов",
            "email": "alex@test.ru",
            "resume": "Опыт работы Python-разработчиком 4 года. Работал с FastAPI и Django. Знаю Docker, PostgreSQL. Писал тесты."
        },
        {
            "name": "Анна Иванова",
            "email": "anna@test.ru",
            "resume": "Студентка МГИМО, английский C1. Проходила стажировку ассистентом, занималась деловой перепиской и Excel."
        },
        {
            "name": "Дмитрий Козлов",
            "email": "dmitry@test.ru",
            "resume": "Играю в Dota 2, ищу любую работу. Excel не открывал, английский не знаю."
        }
    ]
    
    candidates = []
    for c in candidates_data:
        candidate = Candidate(
            name=c["name"],
            email=c["email"],
            resume_text=c["resume"],
            user_id=user.id
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)
        candidates.append(candidate)

    # 6. Запускаем скоринг для первых двух кандидатов на первую вакансию
    # и одного на вторую
    print("Запускаем AI-скоринг...")
    
    # Алексей -> Python (должен быть высокий балл)
    app1 = Application(vacancy_id=vacancies[0].id, candidate_id=candidates[0].id)
    db.add(app1)
    db.commit()
    res1 = evaluate_candidate(f"{vacancies[0].title} {vacancies[0].requirements}", candidates[0].resume_text)
    app1.score = res1.get("score", 0)
    app1.ai_summary = res1.get("summary", "")
    app1.status = "invited" if app1.score > 50 else "new"
    db.commit()
    
    # Анна -> Ассистент (высокий балл)
    app2 = Application(vacancy_id=vacancies[1].id, candidate_id=candidates[1].id)
    db.add(app2)
    db.commit()
    res2 = evaluate_candidate(f"{vacancies[1].title} {vacancies[1].requirements}", candidates[1].resume_text)
    app2.score = res2.get("score", 0)
    app2.ai_summary = res2.get("summary", "")
    app2.status = "invited" if app2.score > 50 else "new"
    db.commit()

    # Дмитрий -> Python (низкий балл)
    app3 = Application(vacancy_id=vacancies[0].id, candidate_id=candidates[2].id)
    db.add(app3)
    db.commit()
    res3 = evaluate_candidate(f"{vacancies[0].title} {vacancies[0].requirements}", candidates[2].resume_text)
    app3.score = res3.get("score", 0)
    app3.ai_summary = res3.get("summary", "")
    app3.status = "rejected" if app3.score < 30 else "new"
    db.commit()

    print("Скоринг завершен!")
    print("База успешно заполнена тестовыми данными!")
    db.close()

if __name__ == "__main__":
    seed_db()