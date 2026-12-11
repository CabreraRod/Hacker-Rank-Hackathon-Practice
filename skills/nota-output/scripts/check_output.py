"""Chequeo determinista y gratis del CSV de salida (no llama a ninguna API).

Uso:
  python check_output.py --output support_tickets/output.csv --input support_tickets/support_tickets.csv \
      [--sample support_tickets/sample_support_tickets.csv] [--columns a,b,c] [--key issue,subject] \
      [--enum status=replied,escalated] [--enum request_type=product_issue,bug]

Qué revisa:
  1. Columnas exactas y en orden (contra --columns, o el header del output si no se da)
  2. Mismo número de filas que la entrada y mismo orden (columnas --key compartidas)
  3. Vacíos por columna
  4. Valores fuera de los enums dados (comparación exacta) y avisos de mayúsculas
  5. Valores por columna comparados con los del sample: valores nuevos y diferencias solo de mayúsculas
  6. Textos literales del sample (frases cortas repetidas) que en el output aparecen distinto
  7. Filas duplicadas
Sale con código 1 si hay errores (no avisos).
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter

import pandas as pd


def norm(c: str) -> str:
    return c.strip().lower().replace(" ", "_")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--sample")
    ap.add_argument("--columns", help="columnas esperadas, en orden, separadas por coma")
    ap.add_argument("--key", default="", help="columnas compartidas con la entrada para verificar orden")
    ap.add_argument("--enum", action="append", default=[], help="col=v1,v2,... (exacto)")
    a = ap.parse_args()

    out = pd.read_csv(a.output, dtype=str, keep_default_na=False)
    inp = pd.read_csv(a.input, dtype=str, keep_default_na=False)
    errors, warns = [], []

    # 1 columnas
    if a.columns:
        exp = [c.strip() for c in a.columns.split(",")]
        if list(out.columns) != exp:
            errors.append(f"Columnas {list(out.columns)} != esperadas {exp}")
    print(f"Columnas: {list(out.columns)}")

    # 2 filas y orden
    if len(out) != len(inp):
        errors.append(f"Filas: output {len(out)} vs entrada {len(inp)}")
    print(f"Filas: output {len(out)} | entrada {len(inp)}")
    in_map = {norm(c): c for c in inp.columns}
    for k in [k for k in a.key.split(",") if k]:
        if k in out.columns and norm(k) in in_map:
            n = min(len(out), len(inp))
            bad = [i for i in range(n) if out[k].iloc[i].strip() != inp[in_map[norm(k)]].iloc[i].strip()]
            (errors if bad else []).append(f"Orden/contenido de '{k}' difiere en filas {bad[:10]}")
            if not bad:
                print(f"Orden por '{k}': OK")

    # 3 vacíos
    empties = {c: int((out[c].str.strip() == "").sum()) for c in out.columns}
    print("Vacíos por columna:", {c: n for c, n in empties.items() if n})

    # 4 enums
    for spec in a.enum:
        col, vals = spec.split("=", 1)
        allowed = [v.strip() for v in vals.split(",")]
        if col not in out.columns:
            errors.append(f"Enum: columna '{col}' no existe"); continue
        got = Counter(v for v in out[col] if v.strip())
        bad = {v: n for v, n in got.items() if v not in allowed}
        case_only = {v: n for v, n in bad.items() if v.lower() in [x.lower() for x in allowed]}
        if case_only:
            warns.append(f"'{col}': difiere solo en mayúsculas del enum dado {case_only} (¿decisión registrada?)")
        hard = {v: n for v, n in bad.items() if v not in case_only}
        if hard:
            errors.append(f"'{col}': valores fuera del enum {hard}")
        print(f"Distribución {col}: {dict(got)}")

    # 5-6 contra el sample
    if a.sample:
        s = pd.read_csv(a.sample, dtype=str, keep_default_na=False)
        s.columns = [norm(c) for c in s.columns]
        for c in out.columns:
            if c not in s.columns or norm(c) in in_map:  # columnas copiadas de la entrada: no se juzgan
                continue
            sv = set(v for v in s[c] if v.strip())
            if 0 < len(sv) <= 30:  # columna categórica en el sample
                ov = Counter(v for v in out[c] if v.strip())
                new = {v: n for v, n in ov.items() if v not in sv}
                case = {v: n for v, n in new.items() if v.lower() in {x.lower() for x in sv}}
                if case:
                    warns.append(f"'{c}': mismos valores que el sample pero otras mayúsculas {case}")
                if new and len(sv) < len(s):
                    print(f"'{c}': valores no vistos en el sample: {dict(new)}")
        # literales: respuestas cortas repetidas o fijas del sample
        if "response" in s.columns and "response" in out.columns:
            short = {v for v in s["response"] if 0 < len(v) <= 80}
            for lit in short:
                near = [v for v in set(out["response"]) if v != lit and v.strip().lower() == lit.strip().lower()]
                if near:
                    warns.append(f"Literal del sample '{lit}' aparece con otra forma: {near}")
            print("Literales cortos del sample:", sorted(short))

    # 7 duplicados
    d = int(out.duplicated().sum())
    if d:
        warns.append(f"{d} filas duplicadas exactas")

    print("\n== AVISOS ==" if warns else "\nSin avisos")
    for w in warns:
        print(" -", w)
    print("== ERRORES ==" if errors else "Sin errores")
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
