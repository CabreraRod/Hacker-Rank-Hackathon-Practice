"""Compara un CSV de predicciones contra uno esperado, columna por columna."""
from __future__ import annotations

import sys

import pandas as pd


def evaluate(pred_path: str, gold_path: str, columns: list[str] | None = None, show: int = 10) -> dict:
    pred = pd.read_csv(pred_path).fillna("")
    gold = pd.read_csv(gold_path).fillna("")
    n = min(len(pred), len(gold))
    if len(pred) != len(gold):
        print(f"AVISO: filas distintas (pred={len(pred)}, gold={len(gold)}); comparo {n}")
    cols = columns or [c for c in gold.columns if c in pred.columns]
    report = {}
    for col in cols:
        p = pred[col].astype(str).str.strip().str.lower().iloc[:n]
        g = gold[col].astype(str).str.strip().str.lower().iloc[:n]
        ok = p == g
        report[col] = ok.mean()
        print(f"{col:25s} {ok.mean():6.1%}  ({ok.sum()}/{n})")
        for i in list(ok[~ok].index)[:show]:
            print(f"    fila {i}: pred={p[i]!r:40.40s} gold={g[i]!r:40.40s}")
    return report


if __name__ == "__main__":
    evaluate(sys.argv[1], sys.argv[2], sys.argv[3:] or None)
