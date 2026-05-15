from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from app.config import Settings

logger = logging.getLogger(__name__)


class LocalLLMClient:
    def __init__(self, settings: Settings):
        self._settings = settings
        self._client = httpx.Client(timeout=settings.llm_timeout_seconds)

    def generate(
        self,
        *,
        prompt: str,
        system: str | None = None,
        temperature: float = 0.5,
        max_tokens: int | None = None,
    ) -> str:
        backend = self._settings.llm_backend
        if backend == "ollama":
            return self._generate_ollama(
                prompt=prompt,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        if backend == "mock":
            return self._generate_mock(prompt=prompt, system=system)
        raise ValueError(f"Unsupported LLM_BACKEND: {backend}")

    def _messages(self, *, prompt: str, system: str | None) -> list[dict[str, str]]:
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        return messages

    def _generate_ollama(
        self,
        *,
        prompt: str,
        system: str | None,
        temperature: float,
        max_tokens: int | None,
    ) -> str:
        url = f"{self._settings.ollama_base_url.rstrip('/')}/api/chat"
        body: dict[str, Any] = {
            "model": self._settings.llm_model,
            "messages": self._messages(prompt=prompt, system=system),
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens or self._settings.llm_max_tokens,
            },
        }
        resp = self._client.post(url, json=body)
        resp.raise_for_status()
        data = resp.json()
        try:
            return str(data["message"]["content"])
        except (KeyError, TypeError) as exc:
            raise RuntimeError(f"Unexpected Ollama response: {data}") from exc

    def _generate_mock(self, *, prompt: str, system: str | None) -> str:
        text = f"{system or ''}\n{prompt}".lower()

        if "question_type" in text or "json 배열" in text or "json array" in text:
            return json.dumps(
                [
                    {
                        "order": 1,
                        "question_type": "personality",
                        "question": "팀 프로젝트에서 의견 충돌이 있었을 때 어떤 기준으로 조율했는지 설명해주세요.",
                    },
                    {
                        "order": 2,
                        "question_type": "technical",
                        "question": "REST API를 설계할 때 리소스, 상태 코드, 예외 응답을 어떻게 정리하는지 설명해주세요.",
                    },
                    {
                        "order": 3,
                        "question_type": "document",
                        "question": "제출한 문서에서 가장 자신 있는 프로젝트의 문제 상황과 해결 과정을 설명해주세요.",
                    },
                    {
                        "order": 4,
                        "question_type": "document",
                        "question": "문서에 적힌 기술 경험 중 성능이나 안정성을 개선한 사례를 설명해주세요.",
                    },
                    {
                        "order": 5,
                        "question_type": "company",
                        "question": "지원 기업의 서비스 특성을 고려했을 때 본인의 강점을 어떻게 기여로 연결할 수 있나요?",
                    },
                ],
                ensure_ascii=False,
            )

        if "summary" in text and "recommendation" in text:
            return json.dumps(
                {
                    "summary": "핵심 개념은 이해하고 있으나 실제 경험과 수치 근거를 더 연결하면 좋습니다.",
                    "strengths": ["답변 흐름이 비교적 명확합니다.", "기본 용어 사용이 자연스럽습니다."],
                    "weaknesses": ["구체적인 상황 설명이 부족합니다.", "성과나 판단 기준이 덜 드러납니다."],
                    "recommendation": "상황, 행동, 결과 순서로 답변하고 본인이 맡은 역할과 결과를 수치로 보강하세요.",
                },
                ensure_ascii=False,
            )

        return json.dumps(
            {
                "scores": {
                    "semantic": 70,
                    "keyword": 65,
                    "groundedness": 60,
                    "logic": 70,
                    "specificity": 55,
                },
                "strengths": ["질문 의도와 관련된 핵심 개념을 언급했습니다."],
                "weaknesses": ["구체적인 사례와 근거가 부족합니다."],
                "improvements": ["실제 프로젝트 경험과 수치 결과를 함께 설명하세요."],
                "feedback": "전체 방향은 맞지만 답변의 구체성과 근거를 보강하면 더 설득력 있습니다.",
            },
            ensure_ascii=False,
        )
