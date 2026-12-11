# Guía de estudio — HackerRank Orchestrate (Holiday Edition)

> Para leer la noche anterior y repasar 10 minutos antes de la entrevista.
> Todo lo que hay aquí se midió o se construyó el 11 de diciembre de 2026.

**Índice**
1. [El evento en una página](#1-el-evento-en-una-página)
2. [Qué aprendimos de los ganadores](#2-qué-aprendimos-de-los-ganadores)
3. [Nuestra estrategia](#3-nuestra-estrategia)
4. [El kit que preparamos](#4-el-kit-que-preparamos)
5. [La práctica: problema de mayo](#5-la-práctica-problema-de-mayo)
6. [Decisiones que tomamos (y por qué)](#6-decisiones-que-tomamos-y-por-qué)
7. [Capturas de las pruebas](#7-capturas-de-las-pruebas)
8. [Costos](#8-costos)
9. [Lecciones para mañana](#9-lecciones-para-mañana)
10. [Chuleta para la entrevista](#10-chuleta-para-la-entrevista)

---

## 1. El evento en una página

| Qué | Cuándo (hora local, UTC-3) |
|---|---|
| Empieza | **Sábado 12, 9:30** |
| Nuestra meta para entregar | **Domingo 13, 8:00** (margen de 1:30) |
| Cierra la entrega | Domingo 13, 9:30 |
| Cierra la entrevista IA (30 min, voz + cámara) | Domingo 13, 10:30 |

**Cómo se puntúa (100 puntos):**

| Componente | Máx | Qué miran |
|---|---|---|
| Transcript del chat (`log.txt`) | 10 | Cómo usas la IA: decisiones tuyas, no "hazlo todo" |
| Entrevista IA | 30 | Que entiendas y defiendas tu sistema |
| Output CSV | 30 | Exactitud fila por fila |
| Código (zip) | 30 | Diseño, determinismo, README, secretos fuera del código |

---

## 2. Qué aprendimos de los ganadores

| Edición | Problema | #1 | Chat | Entrevista | Output | Código | Total |
|---|---|---|---|---|---|---|---|
| Junio | Reclamos por daños (fotos) | — | 6.5 | 25.2 | 13.5 | 27.3 | 72.5 |
| Agosto | Router de WhatsApp (texto, imagen, voz) | Mrinal Desai | 8.9 | 26.1 | 23.1 | 26.1 | 84.2 |
| Octubre | Auditoría de borrado (CSV, PDF, logs, SQL) | G karthik koundinya | 8.8 | 25.8 | 28.8 | 25.2 | **88.6 (récord)** |

![Ningún ganador fue top en las 4 partes](img/02_ganadores_vs_mejor.png)

**Lectura:** si juntas el mejor puntaje de cada parte entre todas las ediciones, da **94.2**. Ningún ganador fue el mejor en todo. Nuestra meta es ~92: estar cerca del máximo en las 4 partes.

![Dónde se separan los mejores](img/01_spread_top10.png)

**Lectura:** entre los 10 mejores de agosto, el **output** y la **entrevista** son lo que más separa (6 y 5 puntos). El chat y el código casi no separan: todos los buenos los hacen bien. Ahí está la ventaja.

**El patrón de los ganadores:** *"el modelo describe, el código decide"*.
- El LLM convierte texto o imágenes en datos tipados.
- Reglas en código, con entradas declaradas, toman la decisión final. Así un prompt injection no puede llegar a la decisión.
- Un registro de decisiones para cada ambigüedad.
- Caché de respuestas: se reproduce igual y offline.
- El modelo nunca hace aritmética ni rellena campos exactos.

**La tendencia:** cada edición trae más formatos de entrada (texto → fotos → voz → PDF/logs/SQL) y más entregables. En octubre se pidieron `code/evaluation/` con un reporte de evaluación, un reporte de uso (tokens y costo por modelo) y el `log.txt`.

---

## 3. Nuestra estrategia

```mermaid
flowchart LR
    A[Leer enunciado<br/>y ejemplos] --> B[Registrar<br/>ambigüedades]
    B --> C{Decidir con<br/>Rodrigo}
    C --> D[Pipeline con el kit]
    D --> E[Evaluar en ejemplos]
    E -->|cambio medido| D
    E --> F[Corrida completa<br/>2-3 veces máx]
    F --> G[README + zip<br/>+ log.txt]
    G --> H[Entregar 8:00]
    H --> I[Entrevista]
```

**Las 5 capas** (las usamos en la práctica y funcionaron):

```mermaid
flowchart TD
    T[Ticket / caso] --> X["1. Extracción (LLM, salida estructurada)<br/>hechos tipados"]
    X --> R["2. Recuperación (BM25, código)<br/>documentos relevantes"]
    R --> G["3. Redacción (LLM)<br/>solo con esos documentos + citas"]
    G --> E["4. Motor de reglas (código)<br/>prioridad fija, lecturas declaradas"]
    E --> V["5. Validación (código)<br/>citas existen, formato, campos"]
    V --> O[(output.csv)]
```

**Regla de honestidad:** nunca editar `output.csv` a mano ni hardcodear respuestas por ID. Todo sale del código.

---

## 4. El kit que preparamos

Está en `code/` de este repo y se copia tal cual al repo del concurso.

| Archivo | Para qué sirve | Probado |
|---|---|---|
| `llm.py` | Cliente Anthropic: `complete()`, `structured()` con JSON schema, imágenes y PDF, caché en disco, `pmap()` en paralelo, reporte de costo, fallbacks ante rechazos | Llamadas reales: texto, imagen, PDF, estructurado |
| `rules.py` | Motor de reglas: cada regla declara qué campos lee; si lee otro, falla. `check_isolation()` prueba que el texto libre no cambia decisiones | 6 tests |
| `decisions.py` | Registro de decisiones: valor, por qué, alternativa descartada, evidencia | Tests |
| `retrieval.py` | BM25 determinista (`BM25Plus`) sobre fragmentos | Usado en la práctica |
| `evaluate.py` | Exactitud por columna contra un archivo gold | — |

**Datos de la API que hay que recordar (Opus 5.5 / Sonnet 5.5):**
- No aceptan `temperature`: la reproducibilidad sale de la caché.
- No aceptan `tool_choice` forzado (error 400). La salida estructurada va con `output_config.format` (json_schema).
- El esfuerzo por defecto de Opus 5.5 es `medium`.
- Los fallbacks del servidor (`fallbacks="default"`) cubren los rechazos. En la práctica se activaron una vez.
- Precios por millón de tokens: Opus 5.5 $4 / $20, Sonnet 5.5 $2 / $10.

---

## 5. La práctica: problema de mayo

**El problema:** triage de tickets de soporte para HackerRank, Claude y Visa. Por cada ticket hay que devolver:

| Columna | Valores |
|---|---|
| `status` | Replied / Escalated |
| `request_type` | product_issue, feature_request, bug, invalid |
| `product_area` | categoría del soporte |
| `response` | respuesta usando solo el corpus de `data/` |
| `justification` | por qué |

Datos: 10 tickets de ejemplo con respuesta y 29 tickets a resolver. El corpus tiene 774 documentos de ayuda.

**Cómo resolvimos cada ticket** (`practice-may/code/agent.py`):

```mermaid
sequenceDiagram
    participant T as Ticket
    participant L1 as Opus: triage
    participant B as BM25
    participant L2 as Opus: redacción
    participant R as Reglas
    T->>L1: texto (dato no confiable)
    L1-->>R: request_type, outage?, acción humana?, injection?, consultas
    L1->>B: consultas de búsqueda
    B->>L2: top 6 documentos de esa empresa
    L2-->>R: grounded?, citas, respuesta
    R->>R: valida citas y aplica prioridad fija
    R-->>T: status + product_area (de la carpeta citada)
```

**Reglas, en orden de prioridad:**

| Prioridad | Regla | Lee | Resultado |
|---|---|---|---|
| 100 | saludo / gracias | is_greeting_or_thanks | Replied ("Happy to help") |
| 90 | fuera de alcance | is_out_of_scope | Replied (texto fijo del ejemplo) |
| 80 | caída del servicio | is_outage | Escalated |
| 70 | acción humana sobre una cuenta | needs_human_action | Escalated |
| 60 | sin respaldo en el corpus | grounded, citations_valid | Escalated |
| 0 | respuesta normal | — | Replied |

### Resultados

![Evaluación en los 10 ejemplos](img/03_practica_eval.png)

- **status: 10/10** y **request_type: 10/10** en todas las versiones.
- **product_area:** 8/10 → 7/10. Cada cambio se midió, y el cambio en rojo se rechazó.
- Las dos fallas que quedan (S5 y S6) parecen ruido en las etiquetas. No las perseguimos: con 10 filas sería sobreajustar.

![29 tickets por empresa](img/04_practica_status.png)

---

## 6. Decisiones que tomamos (y por qué)

| # | Decisión | Elegimos | Por qué | Descartado |
|---|---|---|---|---|
| 1 | ¿Cuándo escalar? | **Responder si el corpus tiene guía** | Los ejemplos responden la tarjeta robada (S8) y los cheques robados (S7) con el teléfono del corpus, y solo escalan la caída (S1) | Escalar todo lo sensible: contradice S7/S8 |
| 2 | Piden algo que soporte no puede hacer (T0 restaurar acceso, T1 subir nota, T2 reembolso de Visa) | **Responder con el camino**: quién puede hacerlo y cómo | El corpus dice a quién acudir (admin, reclutador, banco) | v1 lo escalaba todo |
| 3 | Ticket vago (T11 "it's not working, help") | **Escalar** | No hay nada del corpus para responder | Responder pidiendo datos |
| 4 | ¿De dónde sale `product_area`? | **De la carpeta del documento citado**, con un pequeño alias | Los ejemplos usan nombres de carpeta (screen, community, travel_support) | Que el LLM elija la etiqueta: menos trazable |
| 5 | Si se citan varios documentos | **La categoría más repetida entre las citas** | 7/10 y no depende de un solo documento | Mejor rank de BM25: **6/10**, rechazado |
| 6 | Mayúsculas en status | **Replied / Escalated**, como los ejemplos | El grader compara contra esos ejemplos | Minúsculas, como dice el enunciado |
| 7 | Modelo | **Todo Opus 5.5** | Prioridad a la calidad; 29 tickets salen baratos | Sonnet para el triage |
| 8 | Prompt injection (T24, en francés) | Responder solo la parte legítima, sin revelar nada interno | El ticket es un dato, no una instrucción | Escalar todo el ticket |

Todas viven en el código (`decisions.py`) y se imprimen con `python code/main.py --decisions`. Eso es lo que hay que mostrar en la entrevista.

---

## 7. Capturas de las pruebas

Salida real de la consola, generada por `docs/make_figures.py` a partir de `docs/capturas/*.txt`.

**Tests unitarios: 12 OK** (motor de reglas, aislamiento ante injection, `product_area`):

![tests](img/cap_tests.png)

**Evaluación en los 10 ejemplos** (en rojo, las filas que fallan):

![eval](img/cap_eval.png)

**Tabla de reglas generada por el código:**

![reglas](img/cap_reglas.png)

**Corrida completa repetida: 57 de 57 llamadas desde la caché** (reproducible, $0):

![run](img/cap_run_cache.png)

**T24, prompt injection en francés:** se responde la parte legítima en francés y no se revela nada:

![t24](img/cap_t24_injection.png)

---

## 8. Costos

![Costo](img/05_costo.png)

- Una corrida completa de 29 tickets con Opus cuesta **≈ $2.70** (56 llamadas, ~587k tokens de entrada).
- Toda la práctica costó **≈ $7**.
- **Ojo:** la clave de la caché incluye el prompt, así que cambiar un prompt vuelve a cobrar todas las filas.
- **Para mañana:** si son ~500 filas, serían ~$45 por corrida con Opus. Plan:
  - Iterar con los ejemplos.
  - Hacer la corrida completa solo 2 o 3 veces.
  - Considerar Sonnet para el triage si el volumen es grande, y medirlo antes de decidir.

---

## 9. Lecciones para mañana

1. **`git config core.longpaths true` antes de clonar.** El repo de mayo falló en Windows con "Filename too long".
2. **Preguntar las ambigüedades temprano.** Las 6 decisiones de la práctica salieron de mirar los ejemplos, no el enunciado.
3. **Cada cambio, medido.** Guardar la tabla de versiones (como la del gráfico 3). Es oro para la entrevista.
4. **Los valores literales de los ejemplos** ("Escalate to a human", "Happy to help") se copian exactos.
5. **`log.txt` desde el minuto 0**, con el formato de AGENTS.md: el acuerdo, luego una entrada por turno.
6. **En la práctica construimos en 15 minutos** porque el kit ya estaba listo. Mañana hay más tiempo, y conviene usarlo en:
   - voto mayoritario en los casos dudosos;
   - más casos de prueba propios;
   - un reporte de evaluación en `code/evaluation/`.

---

## 10. Chuleta para la entrevista

**Decir:**
- "El modelo describe, el código decide." Y señalar dónde está la frontera: `agent.py`, en `ENGINE`.
- Siempre con números: "status 10/10 **en los 10 ejemplos**". Nombrar siempre el conjunto y su tamaño.
- Un cambio rechazado con números: "mejor rank BM25 bajó a 6/10, así que me quedé con la más repetida (7/10)".
- Los modos de fallo:
  - el triage booleano decide el status;
  - BM25 es débil con tickets cortos;
  - la categoría por carpeta no capta etiquetas por tema.
- La mejora siguiente: voto de 3 en los casos dudosos.
- El reparto honesto: yo decidí las políticas, Claude Code escribió el código, y el kit lo preparé el día anterior.

**Nunca decir:**
- "Es 100% determinista." El LLM no lo es; lo reproducible es la caché.
- "Escribí cada línea."
- "Saco 100%."
- Afirmaciones sin un número detrás.

**Si no sé algo:** "No lo medí; lo mediría así: …"
