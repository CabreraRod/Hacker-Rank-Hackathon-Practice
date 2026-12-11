# Agente — HackerRank Orchestrate (dic 2026)

## Setup
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # y rellena ANTHROPIC_API_KEY
```

## Uso
```powershell
python code/main.py --smoke                         # prueba API + caché
python code/main.py --run --input <in> --output <out>
python code/main.py --eval <pred.csv> <gold.csv>    # precisión por columna
```

## Arquitectura
_(completar)_

## Reproducibilidad
- Todas las llamadas al LLM se cachean en `cache/llm/` por hash del request: la misma entrada da la misma salida.
- Dependencias fijadas en `requirements.txt`, chunking y orden de búsqueda deterministas.
