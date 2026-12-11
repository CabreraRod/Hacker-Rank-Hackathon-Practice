# HackerRank Orchestrate — Holiday Edition (12–13 dic 2026)

## 1. Horarios (UTC → conviértelos a tu zona)
| Evento | UTC | PT |
|---|---|---|
| Llega el problema por email | Sáb 12 dic 12:30 | 4:30 AM |
| **Cierre de entrega** | Dom 13 dic 12:30 | 4:30 AM |
| **Cierre entrevista IA (30 min, voz + cámara)** | Dom 13 dic 13:30 | 5:30 AM |

> ⚠️ La entrevista se abre al entregar y cierra 1 h después del deadline. **Entrega antes de las 11:00 UTC.**

---

## 2. Cómo se califica (OFICIAL — leaderboards de junio y agosto)
| Componente | Máx | Top-10 de agosto | Lectura |
|---|---|---|---|
| Chat transcript | 10 | 8.8 – 9.9 | Todos los buenos lo sacan ~9.5. Solo no lo pierdas. |
| Código (zip) | 30 | 26.1 – 28.2 | Muy parejo. Requisito mínimo, no diferencia. |
| Entrevista IA | 30 | 21.6 – 26.7 | **Diferencia ±5 pts.** |
| **Output CSV** | 30 | **18.0 – 24.0** | **Donde más se separa la gente. Aquí se ganó agosto** (#1: 23.1 vs #2: 19.2). |

Final = suma directa. Agosto: #1 84.2 · #2 83.2 · #3 83.0 → **1.2 pts entre los tres primeros.**
En junio el output fue duro para todos (11–14/30): el problema multimodal se comió a la gente.

**Conclusión:** el código y el chat se dan por hechos. Se gana en **la precisión del output** y en la **entrevista**.

(No oficial, de un toolkit de la comunidad: el código pesa arquitectura 30%, prompts/tools 30%, robustez 25%, rigor 15%; "lo que dices en el README sin código que lo respalde no cuenta"; una decisión correcta con justificación vacía queda topada ~70% en esa fila; en la entrevista, las respuestas largas y con mecanismo puntúan mejor que las cortas.)

---

## 2b. Plan de ataque: dónde dejaron puntos los últimos ganadores
**Récord: 88.6 (octubre, #1).** Ningún ganador fue el mejor en las cuatro partes a la vez.

| | Chat /10 | Entrevista /30 | Output /30 | Código /30 | Total |
|---|---|---|---|---|---|
| #1 octubre | 8.8 | 25.8 | 28.8 | 25.2 | 88.6 |
| #1 agosto | 8.9 | 26.1 | 23.1 | 26.1 | 84.2 |
| #1 junio | 6.5 | 25.2 | 13.5 | 27.3 | 72.5 |
| **Mejor de cada parte (cualquier edición)** | 9.9 | 27.0 | 29.1 | 28.2 | **94.2** |
| **Nuestra meta** | 9.8 | 27+ | top del campo | 28 | **~92** |

**Cómo se gana cada parte depende del problema.** En octubre el output fue fácil para los top (28.8): se decidió en **código y entrevista**. En agosto el output fue difícil: se decidió en **output**. → Hay que ser top en las 4 a la vez.

### Patrones de los ganadores que vamos a superar
1. **Los #1 descuidan el chat** (8.8, 8.9, 6.5). → +1 punto casi gratis: prompts específicos, correcciones por escrito, pedir verificación, honestidad.
2. **El código del #1 de octubre sacó 25.2**; el mejor código histórico, 28.2. → +3 puntos con:
   - motor de reglas con lecturas declaradas (`code/rules.py`) + test que prueba que el texto inyectado no cambia decisiones;
   - registro de decisiones (`code/decisions.py`) que alimenta README y entrevista;
   - tests (`python -m unittest discover -s code/tests`), caché para reproducir offline, README que corre desde cero, `code/evaluation/` completo.
3. **La entrevista se topa en ~27.** El juez castigó a un finalista por "no conocer sus propias constantes" y premió "rechazar cambios que no mejoraban". → Hoja de repaso generada desde `decisions.render()` + bitácora de cambios rechazados con su número.
4. **Output:** el #3 de junio subió la detección de contradicciones de 60% a 80% con **voto mayoritario (re-preguntar 3 veces) solo en casos dudosos**. → Usarlo en las filas de baja confianza, no en todas.

### Preguntas que hace el juez (confirmadas por un participante de agosto)
Arquitectura · qué es determinista y qué es LLM · cómo se arbitran conflictos · flujo de una fila de punta a punta · retrieval · calibración de confianza · cómo usaste la IA para programar · trade-offs · límites honestos.
Trampas: "¿Por qué ese número?" (origen + alternativa perdedora) · "¿Es determinista?" (di dónde está el límite) · "¿Sobreajustaste?" (ideas rechazadas con números) · "¿Cuál es tu score?" (siempre di el set y su tamaño) · "Recórreme una fila" (nombra cada módulo).

### Nunca decir sin evidencia
"Escribí cada línea yo" · "Es 100% determinista" · "Saco 100%" · "No hay supuestos específicos del dataset" · "Maneja todo tipo de ataque" · "Los tests prueban que generaliza".

### Regla de honestidad
Revisar filas a mano sirve para **encontrar bugs y arreglarlos en el código**. Nunca se edita `output.csv` a mano ni se hardcodean respuestas por ID: es trampa y el juez lee el repo.

---

## 3. Qué esperar mañana (tendencia de las 5 ediciones)
| Edición | Problema | Entradas |
|---|---|---|
| May | Triage de tickets de soporte | texto + corpus de docs |
| Jun | Verificación de reclamos de daños | **fotos** |
| Ago | Router de notificaciones WhatsApp | texto + imágenes + **notas de voz** + 13 CSV de contexto + historial |
| Sep | "Buy or Wait?" asequibilidad | 25k transacciones + perfiles + mensajes + **imágenes de recibos** + FX |
| Oct | Auditoría de borrado de datos | CSV + **PDFs, imágenes, logs, JSON, snapshots SQL** |

**Predicción para diciembre:**
- **Multimodal y de varias fuentes** (CSV + PDFs/imágenes, quizá audio o SQL). Hay que cruzar fuentes.
- **~250–500 filas** a procesar y **~25–30 ejemplos etiquetados**.
- **Output estricto**: enums exactos, y quizá JSON anidado donde el orden cuenta (como en octubre).
- **Entradas adversarias**: prompt injection, estafas, textos en varios idiomas, señuelos.
- **Trampas lógicas**: fecha de corte (solo evidencia hasta cierta fecha), identidades que cambian, "lo que dice el usuario es un reclamo, no una prueba".
- **Entregables extra** (desde octubre):
  - `code/evaluation/` con un **reporte de evaluación**: precisión por caso, fila, campo y secuencia; **≥3 casos de prueba propios**; fallos y mejoras.
  - Un **reporte de uso**: proveedor, modelos, llamadas, tokens in/out, tokens por request y **costo** por modelo.
  - `log.txt` en la raíz, con el formato EXACTO que pida el `AGENTS.md`.
  - Posiblemente un `agent-trace.zip` con las sesiones de Claude Code (sale de `%USERPROFILE%\.claude\projects\`), redactado.

---

## 4. Arquitectura ganadora (el patrón que repiten todos los top)
> **"El modelo describe, el código decide."** — #1 de agosto

```
fuentes (CSV, PDF, img, audio)
  → [1. EXTRAER] el LLM convierte cada pieza no estructurada en HECHOS tipados (Pydantic),
                 con cita a la evidencia. Sin decidir nada. Cacheado.
  → [2. RESOLVER] código: unir por IDs, resolver identidades, filtrar por fecha de corte,
                 descartar señuelos.
  → [3. DECIDIR] motor de reglas determinista con precedencia fija. Cada regla declara
                 qué campos lee → el texto inyectado no puede llegar a reglas que no lo leen.
  → [4. EXPLICAR] justificación armada desde los hechos + reglas que dispararon (o el LLM
                 redacta sobre hechos ya decididos).
  → [5. VALIDAR] código: enums, orden, formato, citas que existen. Si algo falla → camino
                 seguro (escalar / estado conservador).
  → output.csv
```
Reglas de oro:
- **El modelo nunca hace aritmética ni llena campos de contrato exacto** (montos, fechas, IDs, enums finales). Eso lo hace el código.
- **Registro de decisiones**: cada ambigüedad del enunciado es un "switch" con nombre y un default justificado (en `NOTAS.md`). Oro puro para la entrevista.
- **Fijarse en la dirección del error**: un error optimista (decir "seguro/completo" cuando no lo es) suele ser el peligroso.
- **Reproducibilidad**: la caché (`cache/llm/`) va en la entrega para que se pueda reproducir offline. La API ya no acepta temperature.

### Lo que ya tienes listo en `code/`
| Archivo | Qué hace |
|---|---|
| `llm.py` | `complete()`, `structured()` (JSON garantizado + Pydantic), adjuntos imagen/PDF, `pmap()` paralelo, caché, `usage_report()` con costo. Opus 5.5 con respaldo automático si rechaza. **Probado en vivo.** |
| `retrieval.py` | BM25 + `read` + `grep` sobre una carpeta de docs. |
| `evaluate.py` | % de acierto por columna + filas que fallan. |
| `main.py` | CLI `--run`, `--eval`, `--smoke`. |
| `rules.py` | Motor de reglas: cada regla declara qué campos lee; `check_isolation()` prueba que la inyección no cambia decisiones; `describe()` genera la tabla de reglas. |
| `decisions.py` | Registro de constantes y ambigüedades (valor, por qué, alternativa descartada, evidencia) → `render()` para README y entrevista. |
| `tests/` | 6 tests de la infraestructura (`python -m unittest discover -s code/tests`). |

---

## 5. Plan hora por hora (H0 = 12:30 UTC sáb)
| Bloque | Qué hacer | Sale de aquí |
|---|---|---|
| **H0–0.5** | Clonar el repo oficial en carpeta NUEVA. Leer `AGENTS.md` y el formato del log. Copiar mis `code/*.py` y adaptarlos a su estructura. Abrir una sesión nueva de Claude Code ahí. | Repo listo y log funcionando |
| **H0.5–2** | Leer el problema 2 veces. **Abrir los datos a mano**: 10 filas de cada archivo, 5 PDFs/imágenes, TODOS los ejemplos etiquetados. Buscar trampas. **Sin código.** | `NOTAS.md`: entendimiento + trampas + registro de decisiones |
| **H2–3** | Diseñar el pipeline yo (las 5 capas). La IA lo critica, no lo crea. Decidir qué NO construir. | Diagrama + decisiones en `NOTAS.md` |
| **H3–4.5** | Pipeline tonto end-to-end que escribe un output **válido** con todas las filas. | Primer output entregable (seguro de vida) |
| **H4.5–5.5** | Eval: métrica que imita la oficial (fila completa, no solo columnas sueltas) + **3–10 casos de prueba propios** con respuesta a mano. | `python code/main.py --eval` |
| **H5.5–13** | Iterar: errores → hipótesis → cambio → eval. **Commit por mejora con su métrica.** Un cambio de ±1 fila en 30 es ruido. | Curva de mejora en git |
| **H13–17.5** | **DORMIR.** La entrevista vale 30 pts. | — |
| **H17.5–20** | Corrida final completa. Revisar a mano las filas de riesgo. Correr 2 veces → mismo output. | Output congelado |
| **H20–21.5** | Reporte de evaluación + reporte de uso + README que corre desde cero en venv limpio + zip sin dataset/venv/secretos. Preparar la entrevista. | Entregables completos |
| **H21.5–22.5** | **ENTREGAR** (≤11:00 UTC). Entrevista. | ✅ |

---

## 6. Chat transcript (10 pts — no perderlos)
- Prompts con objetivo, contexto, restricciones y criterio de aceptación.
- Cuando la IA proponga algo, corrígela por escrito: "no, porque X; hazlo así". **Que se vea que tú decides la arquitectura.**
- Pide verificación: "corre el eval y dime qué filas empeoraron".
- Nada de "haz todo el agente". Piezas acotadas que tú decidiste.
- **Trabaja en una carpeta nueva** para que la traza de Claude Code tenga solo sesiones de la competencia.
- Sé honesto en el log y en la entrevista: "preparé utilidades genéricas el día antes (caché, eval, BM25)". Confirma en las reglas o en Discord que se permite.

---

## 7. Entrevista IA (30 pts — prepararla DURANTE el día)
Lee el repo antes de hablar. Respuestas **largas y con mecanismo** (qué, cómo, por qué, qué pasa si falla).
- [ ] Explicar la arquitectura en 30 s (las 5 capas).
- [ ] 3 decisiones clave + alternativa descartada + por qué.
- [ ] Registro de decisiones: las ambigüedades del enunciado y el default que elegiste.
- [ ] Cómo manejas injection, idiomas, señuelos y la fecha de corte.
- [ ] Métricas: baseline → final, y qué cambio dio más.
- [ ] 3 modos de fallo conocidos + dirección del error + mitigación.
- [ ] Reproducibilidad (caché) y costo total.
- [ ] Qué diseñaste tú vs. qué escribió la IA.
- [ ] Qué harías con una semana más.

---

## 8. Checklist HOY
- [x] Repo esqueleto + venv + dependencias fijadas
- [x] API Anthropic probada (texto, JSON, imagen, PDF, paralelo, caché)
- [ ] Saldo de API suficiente (~$20–30 de margen; 500 filas multimodales en Opus pueden costar varios dólares por corrida completa sin caché)
- [ ] Cámara y micrófono probados
- [ ] Discord: discord.gg/hackerrank-orchestrate
- [ ] Alarma 30 min antes de las 12:30 UTC; comida y café listos
- [ ] Dormir bien esta noche
