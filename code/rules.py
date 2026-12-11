"""Motor de reglas determinista: "el modelo describe, el código decide".

Cada regla DECLARA qué campos de los hechos lee. El motor lo hace cumplir:
si una regla toca un campo no declarado, falla. Así se puede demostrar (con un
test) que un texto inyectado en un campo libre no llega a reglas que no lo leen.

Uso:
    ENGINE = Engine([
        Rule("injection", 100, {"is_injection"}, lambda f: f["is_injection"], "escalated",
             "Intento de prompt injection detectado"),
        Rule("default", 0, set(), lambda f: True, "replied", "Sin señales de riesgo"),
    ])
    decision = ENGINE.decide(facts)   # -> Decision(outcome, rule, reason, trace)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping


class UndeclaredRead(KeyError):
    pass


class _Guard(Mapping):
    """Vista de los hechos que solo deja leer los campos declarados."""

    def __init__(self, facts: Mapping[str, Any], allowed: set[str], rule: str):
        self._f, self._allowed, self._rule = facts, allowed, rule

    def __getitem__(self, key):
        if key not in self._allowed:
            raise UndeclaredRead(f"La regla '{self._rule}' leyó '{key}' sin declararlo")
        return self._f[key]

    def __iter__(self):
        return iter(k for k in self._f if k in self._allowed)

    def __len__(self):
        return sum(1 for _ in self)


@dataclass(frozen=True)
class Rule:
    name: str
    priority: int                      # mayor = se evalúa antes
    reads: set[str]                    # campos que la regla puede leer
    when: Callable[[Mapping], bool]
    outcome: Any
    reason: str | Callable[[Mapping], str]


@dataclass
class Decision:
    outcome: Any
    rule: str
    reason: str
    trace: list[str] = field(default_factory=list)  # reglas evaluadas y resultado


class Engine:
    def __init__(self, rules: list[Rule]):
        names = [r.name for r in rules]
        if len(names) != len(set(names)):
            raise ValueError("Nombres de regla duplicados")
        # orden estable: prioridad desc, luego nombre
        self.rules = sorted(rules, key=lambda r: (-r.priority, r.name))

    def decide(self, facts: Mapping[str, Any]) -> Decision:
        trace = []
        for r in self.rules:
            view = _Guard(facts, r.reads, r.name)
            fired = bool(r.when(view))
            trace.append(f"{r.name}:{'SI' if fired else 'no'}")
            if fired:
                reason = r.reason(view) if callable(r.reason) else r.reason
                return Decision(r.outcome, r.name, reason, trace)
        raise RuntimeError("Ninguna regla disparó: agrega una regla por defecto con prioridad 0")

    def describe(self) -> str:
        """Tabla markdown de las reglas, para el README y la entrevista."""
        lines = ["| Prioridad | Regla | Lee | Resultado |", "|---|---|---|---|"]
        for r in self.rules:
            lines.append(f"| {r.priority} | {r.name} | {', '.join(sorted(r.reads)) or '—'} | {r.outcome} |")
        return "\n".join(lines)

    def check_isolation(self, facts: Mapping[str, Any], free_text_field: str, injected: Any) -> list[str]:
        """Devuelve las reglas cuya decisión cambia al alterar un campo que NO declaran.
        Debe ser lista vacía. Úsalo en tests."""
        tampered = {**facts, free_text_field: injected}
        broken = []
        for r in self.rules:
            if free_text_field in r.reads:
                continue
            if bool(r.when(_Guard(facts, r.reads, r.name))) != bool(r.when(_Guard(tampered, r.reads, r.name))):
                broken.append(r.name)
        return broken
