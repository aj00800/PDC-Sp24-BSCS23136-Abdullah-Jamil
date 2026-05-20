from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .circuit_breaker import CircuitBreaker
from .config import STUDENT_ID, STUDENT_NAME
from .llm_client import MockLLMClient, fallback_summary


class SummaryRequest(BaseModel):
    prompt: str


def create_app(
    llm_client: MockLLMClient | None = None,
    breaker: CircuitBreaker | None = None,
) -> FastAPI:
    app = FastAPI(title="StudySync Resilience Demo")
    app.state.llm_client = llm_client or MockLLMClient()
    app.state.breaker = breaker or CircuitBreaker()

    @app.middleware("http")
    async def student_header_middleware(request: Request, call_next):
        try:
            response = await call_next(request)
        except Exception:
            response = JSONResponse(
                status_code=500,
                content={"detail": "Internal Server Error"},
            )

        response.headers["X-Student-ID"] = STUDENT_ID
        return response

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "student": STUDENT_NAME}

    @app.post("/api/summary")
    def summarize(payload: SummaryRequest, request: Request) -> dict[str, str]:
        breaker: CircuitBreaker = request.app.state.breaker
        client: MockLLMClient = request.app.state.llm_client
        result = breaker.call(client.generate_summary, fallback_summary, payload.prompt)
        return {
            "summary": result.summary,
            "source": result.source,
            "breaker_state": breaker.state.value,
        }

    return app


app = create_app()
