"""Wrapper fino sobre Anthropic: caché en disco, adjuntos, salida estructurada,
contabilidad de tokens/costo y ejecución en paralelo.

Por qué caché: las salidas del modelo no son deterministas (la API ya no acepta
temperature). Cachear por hash del request hace que dos corridas den exactamente
el mismo output, abarata re-runs, y se puede entregar para reproducir offline.
"""
from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Callable, Iterable, Type, TypeVar

from anthropic import Anthropic
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "code" / "cache" / "llm"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

MODEL_MAIN = os.getenv("MODEL_MAIN", "claude-opus-5-5")
MODEL_FAST = os.getenv("MODEL_FAST", "claude-sonnet-5-5")
EFFORT = os.getenv("EFFORT", "medium")  # low | medium | high | xhigh | max
# Reintento automático en otro modelo si el clasificador de seguridad rechaza
USE_FALLBACKS = os.getenv("USE_FALLBACKS", "1") == "1"
FALLBACK_MODELS = {"claude-opus-5-5", "claude-sonnet-5-5"}

# USD por millón de tokens (input, output). Verificar en la página de precios.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-opus-4-8": (5.00, 25.00),  # modelo de respaldo de fallbacks
}

T = TypeVar("T", bound=BaseModel)
_client: Anthropic | None = None
_lock = threading.Lock()
USAGE: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))


def client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(max_retries=4)  # lee ANTHROPIC_API_KEY del entorno
    return _client


# ---------- adjuntos ----------

def attachment(path: str | Path) -> dict:
    """Bloque de contenido para una imagen o PDF local."""
    p = Path(path)
    data = base64.standard_b64encode(p.read_bytes()).decode()
    mime = mimetypes.guess_type(p.name)[0] or ""
    if mime == "application/pdf":
        return {"type": "document", "source": {"type": "base64", "media_type": mime, "data": data}}
    if mime in {"image/png", "image/jpeg", "image/gif", "image/webp"}:
        return {"type": "image", "source": {"type": "base64", "media_type": mime, "data": data}}
    raise ValueError(f"Tipo no soportado para adjuntar: {p} ({mime})")


def _content(prompt: str, attachments: Iterable[str | Path] = ()) -> list[dict] | str:
    blocks = [attachment(a) for a in attachments]
    return blocks + [{"type": "text", "text": prompt}] if blocks else prompt


# ---------- llamada con caché ----------

def _record(model: str, usage: dict, cached: bool) -> None:
    with _lock:
        u = USAGE[model]
        u["calls"] += 1
        u["cache_hits"] += int(cached)
        u["input_tokens"] += usage.get("input_tokens", 0) or 0
        u["output_tokens"] += usage.get("output_tokens", 0) or 0


def _cached_create(**kwargs) -> dict:
    key = hashlib.sha256(json.dumps(kwargs, sort_keys=True, default=str).encode()).hexdigest()
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        resp = json.loads(path.read_text(encoding="utf-8"))
        _record(resp.get("model", kwargs["model"]), resp.get("usage", {}), cached=True)
        return resp
    if USE_FALLBACKS and kwargs["model"] in FALLBACK_MODELS:
        resp = client().beta.messages.create(
            betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs
        ).model_dump()
    else:
        resp = client().messages.create(**kwargs).model_dump()
    _record(resp.get("model", kwargs["model"]), resp.get("usage", {}), cached=False)
    if resp.get("stop_reason") == "max_tokens":
        raise RuntimeError("Respuesta cortada por max_tokens: sube max_tokens")
    if resp.get("stop_reason") == "refusal":
        raise RuntimeError(f"Rechazo del modelo: {resp.get('stop_details')}")
    path.write_text(json.dumps(resp, ensure_ascii=False), encoding="utf-8")  # solo éxitos
    return resp


def _text(resp: dict) -> str:
    return "".join(b.get("text", "") for b in resp["content"] if b["type"] == "text")


def complete(prompt: str, system: str = "", model: str | None = None,
             attachments: Iterable[str | Path] = (), max_tokens: int = 16000,
             effort: str | None = None) -> str:
    resp = _cached_create(
        model=model or MODEL_MAIN,
        max_tokens=max_tokens,
        system=system,
        output_config={"effort": effort or EFFORT},
        messages=[{"role": "user", "content": _content(prompt, attachments)}],
    )
    return _text(resp)


def _strict_schema(schema: dict) -> dict:
    """La API exige additionalProperties: false en cada objeto."""
    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "object" or "properties" in node:
                node["additionalProperties"] = False
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(schema)
    return schema


def structured(prompt: str, schema: Type[T], system: str = "", model: str | None = None,
               attachments: Iterable[str | Path] = (), max_tokens: int = 16000,
               effort: str | None = None) -> T:
    """Salida JSON garantizada por la API (output_config.format) y validada con Pydantic."""
    resp = _cached_create(
        model=model or MODEL_MAIN,
        max_tokens=max_tokens,
        system=system,
        output_config={
            "effort": effort or EFFORT,
            "format": {"type": "json_schema", "schema": _strict_schema(schema.model_json_schema())},
        },
        messages=[{"role": "user", "content": _content(prompt, attachments)}],
    )
    return schema.model_validate_json(_text(resp))


# ---------- paralelo ----------

def pmap(fn: Callable, items: list, workers: int = 8) -> list:
    """map en paralelo que conserva el orden. Los errores se devuelven como Exception."""
    def safe(x):
        try:
            return fn(x)
        except Exception as e:  # una fila mala no tumba la corrida entera
            return e
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(safe, items))


# ---------- reporte de uso ----------

def usage_report() -> str:
    lines = ["| Modelo | Llamadas | Desde caché | Tokens in | Tokens out | Costo USD |",
             "|---|---|---|---|---|---|"]
    total = 0.0
    for model, u in sorted(USAGE.items()):
        pin, pout = PRICES.get(model, (0, 0))
        cost = (u["input_tokens"] * pin + u["output_tokens"] * pout) / 1e6
        total += cost
        lines.append(f"| {model} | {u['calls']} | {u['cache_hits']} | {u['input_tokens']} "
                     f"| {u['output_tokens']} | {cost:.4f} |")
    lines.append(f"\n**Costo total (incluye llamadas servidas desde caché a precio original): ${total:.4f}**")
    return "\n".join(lines)
