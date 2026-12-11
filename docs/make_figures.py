"""Genera los gráficos y las capturas de docs/img a partir de datos reales.
Correr: python docs/make_figures.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOCS = Path(__file__).resolve().parent
IMG = DOCS / "img"
IMG.mkdir(exist_ok=True)
BLUE, GRAY, ORANGE, LIGHT, GREEN = "#257de0", "#b4b2a9", "#f47230", "#85b7eb", "#0aac23"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, dpi=150)
    plt.close(fig)


# 1. Dónde se separan los mejores (agosto, top 10, oficial)
fig, ax = plt.subplots(figsize=(8, 3.4))
comps = ["Chat (máx 10)", "Código (máx 30)", "Entrevista (máx 30)", "Output CSV (máx 30)"]
spread = [1.1, 2.1, 5.1, 6.0]
bars = ax.barh(comps, spread, color=[GRAY, GRAY, BLUE, BLUE], height=0.55)
ax.bar_label(bars, labels=[f"{v} pts" for v in spread], padding=4)
ax.set_xlabel("Diferencia entre el #1 y el #10 del top 10 (puntos)")
ax.set_title("Agosto 2026: dónde se separan los mejores", loc="left")
ax.invert_yaxis()
save(fig, "01_spread_top10.png")

# 2. Ganadores vs mejor histórico por componente (% del máximo)
import numpy as np
raw = {"#1 junio (72.5)": [6.5, 25.2, 13.5, 27.3], "#1 agosto (84.2)": [8.9, 26.1, 23.1, 26.1],
       "#1 octubre (88.6)": [8.8, 25.8, 28.8, 25.2], "Mejor histórico (94.2)": [9.9, 27.0, 29.1, 28.2]}
mx = np.array([10, 30, 30, 30])
fig, ax = plt.subplots(figsize=(9, 4))
x = np.arange(4); w = 0.2
for i, ((lab, vals), col) in enumerate(zip(raw.items(), [GRAY, LIGHT, BLUE, ORANGE])):
    ax.bar(x + (i - 1.5) * w, np.array(vals) / mx * 100, w, label=lab, color=col)
ax.set_xticks(x, ["Chat", "Entrevista", "Output", "Código"])
ax.set_ylim(40, 102); ax.set_ylabel("% del máximo")
ax.set_title("Ningún ganador fue top en las 4 partes", loc="left")
ax.legend(ncol=2, fontsize=9, frameon=False, loc="lower right")
save(fig, "02_ganadores_vs_mejor.png")

# 3. Práctica: evolución en los 10 ejemplos
fig, ax = plt.subplots(figsize=(9, 3.8))
versions = ["v1\nbase", "v2\npolítica redirigir", "v2 + área por\nmejor rank BM25", "v2 + área más\nrepetida (final)"]
area = [8, 7, 6, 7]
cols = [GRAY, GRAY, "#ec4647", BLUE]
b = ax.bar(versions, area, color=cols, width=0.55)
ax.bar_label(b, labels=[f"{v}/10" for v in area], padding=3)
ax.axhline(10, color="#999", lw=1, ls="--"); ax.text(3.35, 10.1, "status y tipo: 10/10 en todas", ha="right", fontsize=9, color="#555")
ax.set_ylim(0, 11); ax.set_ylabel("product_area correctas")
ax.set_title("Práctica (mayo): cada cambio medido; el rojo se rechazó", loc="left")
save(fig, "03_practica_eval.png")

# 4. Práctica: resultado de los 29 tickets por empresa
import pandas as pd
out = Path(r"C:\Users\rodri\Documents\orchestrate-practice-may\support_tickets\output.csv")
d = pd.read_csv(out).fillna("")
d["company"] = d["company"].replace({"": "None"})
tab = d.groupby(["company", "status"]).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(8, 3.4))
left = np.zeros(len(tab))
for st, col in [("Replied", BLUE), ("Escalated", ORANGE)]:
    if st in tab:
        ax.barh(tab.index, tab[st], left=left, color=col, label=st, height=0.55)
        for yi, (l, v) in enumerate(zip(left, tab[st])):
            if v: ax.text(l + v / 2, yi, str(v), ha="center", va="center", color="white", fontsize=10)
        left += tab[st].values
ax.set_xlabel("tickets"); ax.legend(frameon=False)
ax.set_title(f"Práctica: 29 tickets → {int((d.status=='Replied').sum())} respondidos, {int((d.status=='Escalated').sum())} escalados", loc="left")
save(fig, "04_practica_status.png")

# 5. Costo de la sesión de práctica
fig, ax = plt.subplots(figsize=(8, 3.2))
runs = ["eval v1\n(10)", "run v1\n(29)", "eval v2\n(10)", "run v2\n(29)", "re-run\ndesde caché"]
cost = [0.83, 2.86, 0.90, 2.70, 0.0]
b = ax.bar(runs, cost, color=[GRAY, BLUE, GRAY, BLUE, GREEN], width=0.55)
ax.bar_label(b, labels=[f"${c:.2f}" for c in cost], padding=3)
ax.set_ylabel("USD"); ax.set_ylim(0, 3.4)
ax.set_title("Costo: ~$7 en total; cambiar un prompt vuelve a cobrar todo", loc="left")
save(fig, "05_costo.png")


# Capturas: salida real de consola renderizada como terminal
def terminal(txt_file, png, width=150):
    lines = []
    for ln in (DOCS / "capturas" / txt_file).read_text(encoding="utf-8").splitlines():
        while len(ln) > width:
            lines.append(ln[:width]); ln = "    " + ln[width:]
        lines.append(ln)
    h = 0.22 * len(lines) + 0.5
    fig = plt.figure(figsize=(13, h))
    fig.patch.set_facecolor("#1e1e1e")
    for i, ln in enumerate(lines):
        color = "#7ec699" if ln.startswith("$") else ("#e06c75" if "=X(" in ln or "FAIL" in ln else "#d4d4d4")
        fig.text(0.01, 1 - (i + 1) * (0.22 / h), ln, family="monospace", fontsize=8.5, color=color, va="top")
    fig.savefig(IMG / png, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


for t, p in [("tests.txt", "cap_tests.png"), ("eval.txt", "cap_eval.png"), ("rules.txt", "cap_reglas.png"),
             ("run.txt", "cap_run_cache.png"), ("t24.txt", "cap_t24_injection.png")]:
    terminal(t, p)
print(sorted(p.name for p in IMG.glob("*.png")))
