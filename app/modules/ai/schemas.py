from pydantic import BaseModel, Field


class AIQuestion(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=2000
    )


class AIResponse(BaseModel):
    answer: str
    colis_id: int