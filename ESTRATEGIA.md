# HackerRank Orchestrate — Holiday Edition (12–13 dic 2026)

## Horarios clave (en UTC — conviértelos a tu zona)
| Evento | UTC | PT |
|---|---|---|
| Llega el problema por email | Sáb 12 dic 12:30 | 4:30 AM |
| **Cierre de entrega** | Dom 13 dic 12:30 | 4:30 AM |
| **Cierre entrevista IA (30 min, voz, cámara)** | Dom 13 dic 13:30 | 5:30 AM |

> ⚠️ La entrevista se abre al entregar y cierra 1 h después del deadline.
> **Entrega a más tardar a las 11:00 UTC** para tener margen de hacer la entrevista descansado.

## Cómo se califica (rúbrica de mayo; asumir similar hasta leer la de diciembre)
4 dimensiones, puntuadas por separado:
1. **Diseño del agente** — lee tu `code/`: separación retrieval / razonamiento / routing / salida, técnica justificada, grounding en `data/` (no conocimiento del modelo), lógica de escalamiento explícita, **determinismo** (deps fijas, seeds, README que corre), secretos en env vars.
2. **Output (CSV)** — se califica fila por fila. Cero políticas inventadas; ante riesgo, **escalar** en vez de adivinar.
3. **AI Fluency (log.txt del chat)** — prompts claros y acotados; evidencia de que **tú** criticas, verificas y diriges a la IA.
4. **Entrevista IA** — comprensión, trade-offs (qué descartaste y por qué), modos de fallo, **honestidad** sobre qué diseñaste tú vs. qué generó la IA.

Dato: en agosto el top 3 se separó por **1.2 puntos**. No se gana con features; se gana con disciplina en las 4 dimensiones.

## Lecciones de los ganadores
- **"Un agente, una herramienta."** Multi-agente solo si hay necesidad real. (Ganador mayo, #1 de 12,885)
- **"Deja que el modelo describa; que el código determinista decida."** (Ganador agosto, 84.2/100)
- **"Decidir rápido qué NO construir."** (#3 agosto)
- `temperature=0` **no** garantiza reproducibilidad (alguien tuvo 43/140 respuestas distintas). Cachea respuestas del LLM y fija lo que puedas en código.
- Lo que te hunde: optimizar algo *adyacente* a lo que se califica. Lee la rúbrica 3 veces.

## Arquitectura base (adaptar al problema)
```
input → [guardrails deterministas: vacío / off-topic / prompt-injection multilingüe]
      → [clasificador barato (Haiku) → etiquetas estructuradas]
      → [agente principal (Sonnet/Opus) con 1 tool: search | read | grep sobre data/]
      → [validador en código: ¿citó algo que realmente leyó? ¿campos válidos? si no → escalar]
      → output.csv (schema Pydantic estricto)
```
- Retrieval híbrido: BM25 + embeddings + RRF (+ rerank si hay tiempo). Índice local.
- Salida estructurada con enum para cada columna categórica.
- Caché en disco de cada llamada LLM (por hash de input) → reproducible y barato de re-correr.

## Plan hora por hora (H0 = llega el problema)
| Bloque | Qué hacer | Entregable |
|---|---|---|
| **H0–H1.5** | Leer problema, rúbrica y TODOS los datos de ejemplo a mano. Anotar casos raros, ambigüedades, trampas (injection, idiomas, tickets vacíos). **Sin código.** | `NOTAS.md` con tu entendimiento + lista de casos difíciles |
| **H1.5–H2.5** | Diseñar arquitectura tú mismo; usar la IA para criticarla, no para crearla. Decidir qué NO construir. | `DISENO.md` con decisiones y alternativas descartadas |
| **H2.5–H4** | Esqueleto end-to-end tonto que ya escribe un output válido (aunque malo). | Pipeline corre de punta a punta |
| **H4–H5** | **Harness de evaluación** contra los ejemplos con respuesta conocida: métrica por columna + lista de errores. | `python main.py --eval` |
| **H5–H12** | Iterar: mirar errores → hipótesis → cambio → re-evaluar. Guardrails, escalamiento, retrieval. Commit por cada mejora con su métrica. | Curva de mejora en git log |
| **H12–H17** | **DORMIR (mín. 4–5 h).** La entrevista vale tanto como el código. | — |
| **H17–H20** | Revisar output final fila por fila en casos de riesgo. Probar reproducibilidad (2 corridas = mismo output). | Output congelado |
| **H20–H21.5** | README que corre desde cero en venv limpio, `.env.example`, deps fijadas, limpieza. Preparar notas de entrevista. | Repo listo |
| **H21.5–H22.5** | **ENTREGAR** (código + output + transcript). Hacer la entrevista. | ✅ |

## Reglas para el transcript (AI Fluency)
- Prompts con: objetivo, contexto, restricciones, criterio de aceptación.
- Cuando la IA proponga algo, escribe explícitamente: "no, porque X; hazlo así".
- Pide verificación: "corre el eval y muéstrame qué filas empeoraron".
- Nunca "haz todo el agente". Siempre piezas acotadas que tú decidiste.
- Si el problema trae un `AGENTS.md` con formato de log, **síguelo al pie de la letra** (en mayo: `%USERPROFILE%\hackerrank_orchestrate\log.txt`, append-only, fuera del repo).

## Preparación de la entrevista (escribir durante el día, no al final)
- Diagrama de 30 segundos de la arquitectura.
- 3 decisiones clave + la alternativa que descartaste en cada una + por qué.
- 3 modos de fallo conocidos y cómo los mitigas (o por qué no).
- Métricas: baseline → final, y qué cambio dio más ganancia.
- Qué escribiste tú vs. qué generó la IA (honestidad = puntos).
- Qué harías con 1 semana más.

## Checklist HOY (antes de dormir)
- [ ] API keys listas como variables de entorno (Anthropic + embeddings si usas) — **con saldo**.
- [ ] Python 3.11+ y venv funcionando; `pip install` de: anthropic, pydantic, rank-bm25, lancedb o numpy, pandas, python-dotenv.
- [ ] Repo git inicializado y plantilla vacía (`code/main.py`, `code/README.md`, `.env.example`, `.gitignore` con `.env`).
- [ ] Probar cámara + micrófono para la entrevista.
- [ ] Discord: discord.gg/hackerrank-orchestrate (aclaraciones del problema).
- [ ] Alarma 30 min antes del inicio. Comida y café listos.
- [ ] Dormir bien esta noche.
