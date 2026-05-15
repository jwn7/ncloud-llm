from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    system: str | None = None
    temperature: float = Field(default=0.5, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, ge=1, le=8192)


class GenerateResponse(BaseModel):
    text: str
    model: str
    backend: str


class HealthResponse(BaseModel):
    status: str
    app: str
    backend: str
    model: str
