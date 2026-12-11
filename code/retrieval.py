"""Búsqueda léxica (BM25) determinista sobre una carpeta de documentos.

Punto de partida; agregar embeddings + RRF solo si el eval muestra que hace falta.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Plus

TEXT_EXT = {".md", ".txt", ".html", ".json", ".csv"}


@dataclass(frozen=True)
class Chunk:
    path: str
    idx: int
    text: str


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words), 1), step)] or [""]


class Index:
    def __init__(self, root: Path):
        self.root = root
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in TEXT_EXT)
        self.chunks = [
            Chunk(str(p.relative_to(root)), i, c)
            for p in files
            for i, c in enumerate(chunk_text(p.read_text(encoding="utf-8", errors="ignore")))
        ]
        self.bm25 = BM25Plus([_tokenize(c.text) for c in self.chunks]) if self.chunks else None

    def search(self, query: str, k: int = 5) -> list[tuple[Chunk, float]]:
        if not self.bm25:
            return []
        scores = self.bm25.get_scores(_tokenize(query))
        order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:k]
        return [(self.chunks[i], float(scores[i])) for i in order if scores[i] > 0]

    def read(self, rel_path: str) -> str:
        return (self.root / rel_path).read_text(encoding="utf-8", errors="ignore")

    def grep(self, pattern: str, k: int = 20) -> list[Chunk]:
        rx = re.compile(pattern, re.IGNORECASE)
        return [c for c in self.chunks if rx.search(c.text)][:k]
