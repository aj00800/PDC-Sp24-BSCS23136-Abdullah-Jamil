from __future__ import annotations

from dataclasses import dataclass
import time


@dataclass
class LLMResult:
    summary: str
    source: str


class MockLLMClient:
    def __init__(self, mode: str = "ok", delay_seconds: float = 0.0) -> None:
        self.mode = mode
        self.delay_seconds = delay_seconds
        self.calls = 0

    def generate_summary(self, prompt: str) -> LLMResult:
        self.calls += 1

        if self.delay_seconds:
            time.sleep(self.delay_seconds)

        if self.mode == "fail":
            raise TimeoutError("Simulated LLM timeout")

        return LLMResult(summary=f"LLM summary for: {prompt}", source="llm")


def fallback_summary(prompt: str) -> LLMResult:
    return LLMResult(
        summary=f"Fallback summary for: {prompt}",
        source="fallback",
    )
