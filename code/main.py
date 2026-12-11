"""Punto de entrada. Rellenar run() cuando llegue el problema."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(Path(__file__).resolve().parent))


def run(input_path: Path, output_path: Path) -> None:
    raise NotImplementedError("Implementar cuando llegue el problema")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="procesa el input y escribe el output")
    ap.add_argument("--eval", nargs=2, metavar=("PRED", "GOLD"), help="compara dos CSV")
    ap.add_argument("--smoke", action="store_true", help="prueba que la API y la caché funcionan")
    ap.add_argument("--input", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()

    if args.smoke:
        from llm import MODEL_FAST, complete
        print(complete("Responde solo: OK", model=MODEL_FAST, max_tokens=10))
    elif args.eval:
        from evaluate import evaluate
        evaluate(*args.eval)
    elif args.run:
        run(args.input, args.output)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
