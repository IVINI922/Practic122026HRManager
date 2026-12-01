from openai import OpenAI
from app.config import settings
import json

# Инициализируем клиент
client = OpenAI(
    api_key=settings.deepseek_api_key,
    base_url="https://api.deepseek.com"
)

# --- СТАРАЯ ФУНКЦИЯ (для тестов) ---
def ask_deepseek(prompt: str, system_message: str = "Ты — полезный ассистент HR. Отвечай кратко и по делу.") -> str:
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=2000
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"Ошибка при запросе к DeepSeek: {e}")
        return f"Ошибка: {str(e)}"

# --- НОВАЯ ФУНКЦИЯ (для скоринга) ---
def evaluate_candidate(vacancy_text: str, resume_text: str) -> dict:
    system_prompt = (
        "Ты — профессиональный HR-ассистент. Твоя задача — оценить релевантность резюме кандидата вакансии. "
        "Отвечай СТРОГО в формате JSON, без лишнего текста. "
        "Формат ответа: {\"score\": <число от 0 до 100>, \"summary\": \"<краткое обоснование на русском языке>\"}"
    )
    
    user_prompt = f"""
    ВАКАНСИЯ:
    {vacancy_text}
    
    РЕЗЮМЕ КАНДИДАТА:
    {resume_text}
    
    Оцени кандидата по шкале от 0 до 100. Верни только JSON.
    """

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        result_text = response.choices[0].message.content
        result_dict = json.loads(result_text)
        return result_dict
    except Exception as e:
        print(f"Ошибка при оценке: {e}")
        return {"score": 0, "summary": f"Ошибка оценки: {str(e)}"}

def generate_letter(vacancy_text: str, candidate_name: str, resume_text: str, letter_type: str = "cover") -> str:
    """
    Генерирует письмо. letter_type: "cover" или "recommendation".
    """
    base_rule = (
        "КРИТИЧЕСКИЕ ПРАВИЛА:\n"
        "1. Ты пишешь письмо ОТ ЛИЦА HR-специалиста (рекрутера) для нанимающего менеджера (ЛПР).\n"
        "2. НИКОГДА не пиши от первого лица (от лица кандидата). Используй третье лицо (например: 'Представляю вам кандидата...', 'Кандидат обладает...').\n"
        "3. Используй ТОЛЬКО факты из предоставленного РЕЗЮМЕ кандидата. Запрещено приписывать кандидату навыки, которых нет в резюме.\n"
        "4. Если кандидат не соответствует вакансии (например, в резюме нет нужных навыков), напиши об этом прямо и честно в письме."
    )

    if letter_type == "cover":
        system_prompt = f"Ты — опытный HR. Напиши короткое, вежливое сопроводительное письмо нанимающему менеджеру. {base_rule}"
    else:
        system_prompt = f"Ты — опытный HR. Напиши рекомендацию нанимающему менеджеру. {base_rule}"

    user_prompt = f"""
    ВАКАНСИЯ:
    {vacancy_text}
    
    КАНДИДАТ: {candidate_name}
    РЕЗЮМЕ (ЕДИНСТВЕННЫЙ ИСТОЧНИК ПРАВДЫ):
    {resume_text}
    
    Напиши письмо ОТ ЛИЦА HR, строго основываясь на резюме.
    """

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.2, 
            max_tokens=1000
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Ошибка генерации письма: {str(e)}"

def analyze_vacancy(vacancy_text: str) -> dict:
    """
    Анализирует текст вакансии и возвращает структурированные фильтры в виде JSON.
    """
    system_prompt = (
        "Ты — эксперт по подбору персонала. Твоя задача — проанализировать вакансию и выделить ключевые требования. "
        "Отвечай СТРОГО в формате JSON. "
        "Формат: {\"skills\": [\"навык1\", \"навык2\"], \"min_experience_years\": <число>, \"education\": \"<требование или null>\"}"
    )
    
    user_prompt = f"""
    ТЕКСТ ВАКАНСИИ:
    {vacancy_text}
    
    Выдели ключевые навыки, минимальный опыт в годах и требования к образованию. Верни только JSON.
    """

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        result_text = response.choices[0].message.content
        return json.loads(result_text)
    except Exception as e:
        print(f"Ошибка анализа вакансии: {e}")
        return {"skills": [], "min_experience_years": 0, "education": None}