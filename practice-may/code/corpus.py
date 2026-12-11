"""Carga del corpus de soporte (data/) e índices BM25 por empresa.

product_area se deriva de la RUTA del documento que respalda la respuesta
(decisión del participante: el código decide la categoría, no el LLM).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from decisions import D, decision
from retrieval import Index

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
COMPANIES = {"HackerRank": "hackerrank", "Claude": "claude", "Visa": "visa"}

decision("product_area_source", "doc path",
         "Los ejemplos usan nombres de carpeta del corpus (screen, community, privacy, travel_support)",
         rejected="que el LLM elija la etiqueta: menos trazable y no determinista",
         evidence="10 filas de sample_support_tickets.csv")
decision("area_alias", {"hackerrank_community": "community", "privacy_and_legal": "privacy",
                        "travel_support": "travel_support"},
         "Normaliza nombres de carpeta a las etiquetas vistas en los ejemplos",
         evidence="S4 community, S5 privacy, S7 travel_support")


def _snake(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def product_area(rel_path: str) -> str:
    """rel_path relativo a data/, p.ej. 'hackerrank/screen/managing-tests/x.md'."""
    parts = Path(rel_path).parts
    company, rest = parts[0], parts[1:]
    alias = D("area_alias")
    if company == "hackerrank":
        label = _snake(rest[0]) if len(rest) > 1 else "general_help"
    elif company == "claude":
        dirs = rest[:-1]
        label = _snake(dirs[-1]) if dirs else "general"
    else:  # visa: pocos documentos, se etiqueta por tema
        low = rel_path.lower()
        if "travel" in low or "cheque" in low:
            label = "travel_support"
        elif "dispute" in low:
            label = "dispute_resolution"
        elif "fraud" in low:
            label = "fraud_protection"
        else:
            label = "general_support"
    return alias.get(label, label)


@lru_cache(maxsize=None)
def index(company_dir: str) -> Index:
    return Index(DATA / company_dir)


def search(query: str, company: str | None, k: int = 6) -> list[tuple[str, float]]:
    """Devuelve [(ruta relativa a data/, score)] de documentos distintos."""
    dirs = [COMPANIES[company]] if company in COMPANIES else list(COMPANIES.values())
    hits: dict[str, float] = {}
    for d in dirs:
        for chunk, score in index(d).search(query, k=k * 3):
            path = f"{d}/{chunk.path}".replace("\\", "/")
            if path.endswith("index.md"):
                continue
            hits[path] = max(hits.get(path, 0.0), score)
    return sorted(hits.items(), key=lambda x: (-x[1], x[0]))[:k]


def read(rel_path: str, max_words: int = 1500) -> str:
    words = (DATA / rel_path).read_text(encoding="utf-8", errors="ignore").split()
    return " ".join(words[:max_words])
