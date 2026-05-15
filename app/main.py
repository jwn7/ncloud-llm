from functools import lru_cache

from fastapi import Depends, FastAPI, Header, HTTPException, status

from app.config import Settings, get_settings
from app.providers import LocalLLMClient
from app.schemas import GenerateRequest, GenerateResponse, HealthResponse

app = FastAPI(title="ncloud-llm")


@lru_cache(maxsize=1)
def get_llm_client() -> LocalLLMClient:
    return LocalLLMClient(get_settings())


def verify_internal_key(
    x_internal_api_key: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
) -> None:
    if settings.internal_api_key and x_internal_api_key != settings.internal_api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid internal API key",
        )


@app.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        backend=settings.llm_backend,
        model=settings.llm_model,
    )


@app.post(
    "/generate",
    response_model=GenerateResponse,
    dependencies=[Depends(verify_internal_key)],
)
def generate(
    payload: GenerateRequest,
    settings: Settings = Depends(get_settings),
    llm: LocalLLMClient = Depends(get_llm_client),
) -> GenerateResponse:
    try:
        text = llm.generate(
            prompt=payload.prompt,
            system=payload.system,
            temperature=payload.temperature,
            max_tokens=payload.max_tokens,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Local LLM generation failed: {exc}",
        ) from exc
    return GenerateResponse(
        text=text,
        model=settings.llm_model,
        backend=settings.llm_backend,
    )
