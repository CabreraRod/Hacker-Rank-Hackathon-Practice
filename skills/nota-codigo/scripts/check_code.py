"""Chequeo gratis del entregable de código (no llama a ninguna API).

Uso: python check_code.py --repo <raíz del repo> [--zip code.zip] [--code-dir code]

Revisa:
  - Secretos: patrones de claves en archivos del repo (sin .venv/.git/data) y dentro del zip; .env en el zip
  - Zip: lista, tamaño, que tenga README, requirements, punto de entrada; archivos de más (pycache, .venv)
  - README: secciones esperadas por los jueces
  - requirements: versiones fijadas
  - Tests: cantidad de archivos test_*.py
  - Determinismo: usos de random/time/datetime.now sin semilla en el código
  - Evaluación/uso: existencia de reportes (code/evaluation, usage)
Nunca imprime el valor de un secreto: solo la ruta y la línea.
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

SECRET = re.compile(r"(sk-ant-[A-Za-z0-9_\-]{12,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|"
                    r"(?i:api[_-]?key|secret|token)\s*[=:]\s*['\"][A-Za-z0-9_\-]{16,}['\"])")
SKIP = {".venv", "venv", ".git", "node_modules", "data", "__pycache__", "cache"}
README_SECTIONS = {
    "cómo correr": r"(?i)(setup|install|run|correr|uso|usage)",
    "arquitectura": r"(?i)(architect|arquitectura|pipeline|flujo)",
    "decisiones": r"(?i)(decision|decisi)",
    "evaluación con números": r"(?i)(evaluat|evaluaci).*|\d+/\d+",
    "modos de fallo": r"(?i)(failure|fallo|limitation|limitaci)",
    "costo/uso": r"(?i)(cost|costo|token|usage)",
    "reparto IA": r"(?i)(AI assist|asistencia|claude code|generated with|IA)",
    "determinismo/reproducible": r"(?i)(determin|reproduc|cache|caché)",
}


def scan_text(name: str, text: str, hits: list):
    for i, line in enumerate(text.splitlines(), 1):
        if SECRET.search(line):
            hits.append(f"{name}:{i}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--zip")
    ap.add_argument("--code-dir", default="code")
    a = ap.parse_args()
    root = Path(a.repo)
    code = root / a.code_dir
    errors, warns = [], []

    # secretos en el repo
    hits = []
    for p in root.rglob("*"):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP) and p.name != ".env" \
                and p.suffix in {".py", ".md", ".txt", ".json", ".toml", ".yaml", ".yml", ".cfg", ".ini", ".sh", ".ps1", ".example", ""}:
            try:
                scan_text(str(p.relative_to(root)), p.read_text(encoding="utf-8", errors="ignore"), hits)
            except OSError:
                pass
    if hits:
        errors.append(f"Posibles secretos en archivos del repo: {hits[:10]}")
    print("Secretos en repo:", "ninguno" if not hits else f"{len(hits)} (ver errores)")

    # zip
    if a.zip:
        z = zipfile.ZipFile(root / a.zip)
        names = z.namelist()
        zhits = []
        for n in names:
            if Path(n).name == ".env":
                errors.append(f".env dentro del zip: {n}")
            if n.endswith((".py", ".md", ".txt", ".toml", ".cfg", ".example")):
                scan_text(n, z.read(n).decode("utf-8", "ignore"), zhits)
        if zhits:
            errors.append(f"Posibles secretos dentro del zip: {zhits[:10]}")
        junk = [n for n in names if "__pycache__" in n or "/.venv/" in n or n.endswith(".pyc")]
        if junk:
            warns.append(f"Zip con basura ({len(junk)}): {junk[:3]}")
        for need in ["README", "requirements", "main"]:
            if not any(need.lower() in Path(n).name.lower() for n in names):
                errors.append(f"Zip sin {need}")
        size = (root / a.zip).stat().st_size / 1e6
        print(f"Zip: {len(names)} archivos, {size:.1f} MB; no-caché: "
              f"{[n for n in names if '/cache/' not in n][:25]}")

    # README
    readme = next((p for p in [code / "README.md", root / "README.md"] if p.exists()), None)
    if not readme:
        errors.append("No hay README")
    else:
        t = readme.read_text(encoding="utf-8", errors="ignore")
        missing = [k for k, rx in README_SECTIONS.items() if not re.search(rx, t)]
        if missing:
            warns.append(f"README sin secciones: {missing}")
        print(f"README: {readme.relative_to(root)} ({len(t.split())} palabras); faltan: {missing or 'nada'}")

    # requirements
    req = next(iter(list(code.glob("requirements*.txt")) + list(root.glob("requirements*.txt"))), None)
    if not req:
        errors.append("No hay requirements.txt")
    else:
        lines = [l.strip() for l in req.read_text().splitlines() if l.strip() and not l.startswith("#")]
        loose = [l for l in lines if "==" not in l]
        if loose:
            warns.append(f"Dependencias sin versión fija: {loose}")
        print(f"requirements: {len(lines)} deps, sin fijar: {loose or 'ninguna'}")

    # tests
    tests = list(code.rglob("test_*.py"))
    print(f"Tests: {len(tests)} archivos")
    if not tests:
        warns.append("Sin tests propios")

    # determinismo
    nd = []
    for p in code.rglob("*.py"):
        if set(p.parts) & SKIP:
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if re.search(r"\brandom\.(random|choice|shuffle|sample)\(|datetime\.now\(|time\.time\(\)", line) \
                    and "seed" not in line:
                nd.append(f"{p.relative_to(root)}:{i}")
    if nd:
        warns.append(f"Posible no determinismo (revisar): {nd[:8]}")

    # reportes
    ev = [p for p in code.rglob("*") if p.is_file() and re.search(r"(?i)eval", p.name) and p.suffix in {".md", ".json", ".csv"}]
    print(f"Reportes de evaluación/uso en code/: {[str(p.relative_to(root)) for p in ev] or 'ninguno'}")

    print("\n== AVISOS ==" if warns else "\nSin avisos")
    for w in warns:
        print(" -", w)
    print("== ERRORES ==" if errors else "Sin errores")
    for e in errors:
        print(" -", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
