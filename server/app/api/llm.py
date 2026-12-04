from fastapi import APIRouter, HTTPException
from app.schemas.llm import LLMRequest
from app.services.llm_client import ask_deepseek

router = APIRouter(prefix="/api/llm", tags=["LLM"])

@router.post("/ask")
def ask_llm(request: LLMRequest):
    """
    Принимает запрос, отправляет его в DeepSeek и возвращает ответ.
    """
    try:
        answer = ask_deepseek(prompt=request.prompt, system_message=request.system_message)
        
        # Если наш клиент вернул текст ошибки (наша самодельная обработка)
        if answer.startswith("Ошибка:"):
            raise HTTPException(status_code=500, detail=answer)
            
        return {"status": "success", "answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))