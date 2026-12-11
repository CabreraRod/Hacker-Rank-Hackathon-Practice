"""Registro de decisiones: cada ambigüedad del enunciado y cada constante con
nombre, valor, por qué, y qué alternativa se descartó (con su número si se midió).

Objetivo: el juez castigó a un finalista por "no conocer sus propias constantes".
Con este registro, el código usa D("nombre") y el mismo registro se imprime como
hoja de repaso para la entrevista y sección del README.

    from decisions import D, decision
    decision("top_k", 5, "Recall@5 = 0.92 en 30 ejemplos", rejected="k=10: 0.93 pero 2x tokens")
    k = D("top_k")
"""
from __future__ import annotations

from dataclasses import dataclass

_REGISTRY: dict[str, "Decision"] = {}


@dataclass(frozen=True)
class Decision:
    name: str
    value: object
    why: str
    rejected: str = ""
    evidence: str = ""   # set y tamaño, p.ej. "eval 30 filas etiquetadas, commit abc123"


def decision(name: str, value: object, why: str, rejected: str = "", evidence: str = "") -> object:
    if name in _REGISTRY and _REGISTRY[name].value != value:
        raise ValueError(f"Decisión '{name}' registrada dos veces con valores distintos")
    _REGISTRY[name] = Decision(name, value, why, rejected, evidence)
    return value


def D(name: str) -> object:
    return _REGISTRY[name].value


def render() -> str:
    lines = ["| Decisión | Valor | Por qué | Alternativa descartada | Evidencia |",
             "|---|---|---|---|---|"]
    for d in sorted(_REGISTRY.values(), key=lambda d: d.name):
        lines.append(f"| {d.name} | `{d.value}` | {d.why} | {d.rejected or '—'} | {d.evidence or '—'} |")
    return "\n".join(lines)
