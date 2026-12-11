"""Wrapper fino sobre Anthropic con caché en disco.

Por qué: las salidas del modelo no son deterministas. Cachear por hash del
request hace que dos corridas den exactamente el mismo output y abarata re-runs.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Type, TypeVar

from anthropic import Anthropic
from pydantic import BaseModel

CACHE_DIR = Path(__file__).resolve().parent.parent / "cache" / "llm"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

MODEL_MAIN = os.getenv("MODEL_MAIN", "claude-sonnet-5-5")
MODEL_FAST = os.getenv("MODEL_FAST", "claude-haiku-5-5")

T = TypeVar("T", bound=BaseModel)
_client: Anthropic | None = None


def client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic()  # lee ANTHROPIC_API_KEY del entorno
    return _client


def _cached_create(**kwargs) -> dict:
    key = hashlib.sha256(json.dumps(kwargs, sort_keys=True, default=str).encode()).hexdigest()
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    resp = client().messages.create(**kwargs).model_dump()
    path.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")
    return resp


def complete(prompt: str, system: str = "", model: str | None = None, max_tokens: int = 1024) -> str:
    resp = _cached_create(
        model=model or MODEL_MAIN,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.get("text", "") for b in resp["content"] if b["type"] == "text")


def structured(prompt: str, schema: Type[T], system: str = "", model: str | None = None,
               max_tokens: int = 1024) -> T:
    """Fuerza salida con el schema Pydantic vía tool use. Valida en código."""
    tool = {"name": "emit", "description": "Return the result.",
            "input_schema": schema.model_json_schema()}
    resp = _cached_create(
        model=model or MODEL_MAIN,
        max_tokens=max_tokens,
        system=system,
        tools=[tool],
        tool_choice={"type": "tool", "name": "emit"},
        messages=[{"role": "user", "content": prompt}],
    )
    for block in resp["content"]:
        if block["type"] == "tool_use":
            return schema.model_validate(block["input"])
    raise ValueError("El modelo no devolvió salida estructurada")
