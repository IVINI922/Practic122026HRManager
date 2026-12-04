from pydantic import BaseModel, Field

class LLMRequest(BaseModel):
    prompt: str = Field(..., description="Текст запроса к нейросети")
    system_message: str = Field(
        default="Ты — полезный ассистент HR. Отвечай кратко и по делу.", 
        description="Системная инструкция для модели"
    )