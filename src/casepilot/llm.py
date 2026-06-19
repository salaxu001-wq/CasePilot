from __future__ import annotations

import json
from typing import Any, Protocol, TypeVar

from openai import OpenAI
from pydantic import BaseModel

from casepilot.config import Settings


T = TypeVar("T", bound=BaseModel)


class LLM(Protocol):
    def complete_json(self, system: str, user: str, schema: type[T]) -> T:
        raise NotImplementedError


class OpenAILLM:
    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required")
        self._client = OpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_model

    def complete_json(self, system: str, user: str, schema: type[T]) -> T:
        response = self._client.responses.parse(
            model=self._model,
            input=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            text_format=schema,
        )
        parsed = response.output_parsed
        if parsed is None:
            raw = response.output_text
            return schema.model_validate(json.loads(raw))
        return parsed


def dump_json(data: Any) -> str:
    if isinstance(data, BaseModel):
        data = data.model_dump()
    return json.dumps(data, ensure_ascii=False, indent=2)

