"""Entry point. Uso:
    python code/main.py --run      # support_tickets.csv -> support_tickets/output.csv
    python code/main.py --eval     # corre sobre sample_support_tickets.csv y compara
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import agent  # noqa: E402
import llm  # noqa: E402
from decisions import render  # noqa: E402

TICKETS = ROOT / "support_tickets"
OUT_COLS = ["issue", "subject", "company", "response", "product_area", "status", "request_type", "justification"]


def load(path: Path) -> list[dict]:
    df = pd.read_csv(path).fillna("")
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    return [{**r, "company": str(r["company"]).strip() or "None"} for r in df.to_dict("records")]


def process(rows: list[dict]) -> list[dict]:
    results = llm.pmap(agent.solve, rows, workers=6)
    out = []
    for r, res in zip(rows, results):
        if isinstance(res, Exception):  # fallo técnico -> camino seguro
            print(f"ERROR en fila: {type(res).__name__}: {res}", file=sys.stderr)
            res = {"response": "Escalate to a human", "product_area": "", "status": "Escalated",
                   "request_type": "product_issue", "justification": f"Pipeline error, escalated safely: {type(res).__name__}"}
        out.append({"issue": r["issue"], "subject": r["subject"], "company": r["company"], **res})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--eval", action="store_true")
    ap.add_argument("--decisions", action="store_true", help="imprime el registro de decisiones")
    args = ap.parse_args()

    if args.decisions:
        print(render())
        print("\n" + agent.ENGINE.describe())
    if args.eval:
        rows = load(TICKETS / "sample_support_tickets.csv")
        pred = process(rows)
        hits = {c: 0 for c in ["status", "request_type", "product_area"]}
        for p, g in zip(pred, rows):
            marks = []
            for c in hits:
                ok = str(p[c]).strip().lower() == str(g[c]).strip().lower()
                hits[c] += ok
                marks.append(f"{c}={'OK' if ok else 'X'}({p[c]!r} vs {g[c]!r})")
            print(" | ".join(marks), "|", g["issue"][:50].replace("\n", " "))
        for c, h in hits.items():
            print(f"{c:15s} {h}/{len(rows)}")
        print(llm.usage_report())
    if args.run:
        out = process(load(TICKETS / "support_tickets.csv"))
        pd.DataFrame(out, columns=OUT_COLS).to_csv(TICKETS / "output.csv", index=False)
        print(f"Escrito {len(out)} filas en support_tickets/output.csv")
        print(llm.usage_report())


if __name__ == "__main__":
    main()
