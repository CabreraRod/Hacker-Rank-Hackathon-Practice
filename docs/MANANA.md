# Mañana: lecciones de la práctica y paso a paso

> Sábado 12 de diciembre de 2026. Horas en tu zona (UTC-3).
> Empieza **9:30** · meta de entrega **8:00 del domingo** · cierre 9:30 · entrevista hasta 10:30.

---

## Parte 1: Lo que aprendimos hoy (práctica de mayo)

### Sobre el output
1. **Una evaluación de 10/10 en las columnas de valores fijos puede ocultar respuestas malas.** S8 pasaba la evaluación con el teléfono equivocado. → Leer siempre a mano las respuestas de los ejemplos contra la respuesta correcta.
2. **Revisar cuánto corta el código antes de construir.** Con 1500 palabras por documento, 65 de 774 quedaban cortados. → Medir la distribución del corpus (mediana, p90, máximo) el primer día, y que el límite sea una decisión registrada.
3. **Desconfiar de los números que se ven bien.** La muestra era 9 Replied / 1 Escalated, así que "todo Replied" ya daba 9/10. → Comparar siempre contra una línea base tonta.
4. **Leer los CSV con `dtype=str, keep_default_na=False`.** Pandas convierte el texto `"None"` en un valor vacío, y eso nos engañó al jurado y a mí.
5. **Las filas que dicen "la documentación no lo cubre" son sospechosas.** Hay que buscar con grep si de verdad no está.

### Sobre el chat (log)
6. **Una entrada del log por cada mensaje tuyo, con tus palabras textuales.** Nada de un turno gigante de "construí todo"; eso dejó el chat en ~5/10.
7. **Las decisiones técnicas que tome la IA se consultan con una tarjeta.** Las que tomé solo (el límite de palabras, los ejemplos del prompt) fueron las que peor puntuaron: 0/5.
8. **Al escribir en el log, usar comillas simples.** Si no, `$7` desaparece por la expansión del shell.

### Sobre el código
9. **No escribir ejemplos en el prompt mirando el set de prueba.** El juez lo encuentra con grep. Si pasa, declararlo.
10. **Todo campo que se calcula se usa o se elimina.** `has_injection` quedó como campo muerto.
11. **No afirmar nada que no verificaste.** "Se reproduce exacto" pasó a ser verdad recién cuando lo probamos.
12. **Cambiar un prompt vuelve a cobrar todas las filas.** Lo que va después del LLM (reglas, formato, área) es gratis.

### Sobre el costo
13. **Truco de la key falsa:** `ANTHROPIC_API_KEY=sk-ant-fake...` al repetir corridas desde la caché. Si una llamada no está guardada, falla en vez de cobrar.
14. **Costo de referencia:** 29 tickets con Opus ≈ $2.70, unos $0.09 por fila. Con ~500 filas serían ~$45 por corrida con Opus, o ~$22 con Sonnet.

### Sobre el proceso
15. **El jurado independiente encuentra lo que yo no veo.** En 3 minutos encontró el error del corte.
16. **Pero el jurado también se equivoca.** El "error del None" fue una falsa alarma. → Revisión del modelo **más** chequeos deterministas, siempre las dos cosas.
17. **En Windows, `git config --global core.longpaths true`** antes de clonar.
18. **Con el kit listo, construir el pipeline toma ~15 minutos.** El tiempo se gana entendiendo el problema y verificando.

---

## Parte 2: Paso a paso para mañana

### Antes de empezar (9:00–9:30)
- [ ] Desayuno, agua y café.
- [ ] Correr una sola vez: `git config --global core.longpaths true`
- [ ] Verificar el crédito de la API. Saldo: $____
- [ ] Abrir [ESTUDIO.md](ESTUDIO.md) y este documento en otra pantalla.
- [ ] Probar la cámara y el micrófono. Tener Discord abierto por si hay anuncios.

### Fase 1: Entender (9:30–10:30). Nada de código.
1. Clonar el repo del concurso y abrir Claude Code ahí.
2. Si existe AGENTS.md, aceptar el acuerdo del log **de inmediato** (escribiendo "I agree").
3. Leer el enunciado, los criterios, los ejemplos y la estructura de datos.
4. **Medir el material:**
   - filas de entrada;
   - tamaño de los documentos (mediana, p90, máximo);
   - tipos de archivo;
   - distribución de las etiquetas en los ejemplos;
   - costo estimado por fila × filas.
5. **Listar las ambigüedades:** el enunciado contra los ejemplos (mayúsculas, vacíos, textos literales) y las preguntas de política.
6. **Tú decides cada ambigüedad en tarjetas.** Cada decisión va al registro y al log.
7. `/jurado` en modo **decision** sobre las 2–3 decisiones de mayor impacto.

### Fase 2: Construir la v1 (10:30–12:30)
8. Copiar el kit (`llm.py`, `rules.py`, `decisions.py`, `retrieval.py`, `evaluate.py`) y el `.env`.
9. Armar el pipeline de 5 capas: extracción → recuperación → redacción → reglas → validación.
10. **Cada constante técnica** (top_k, límites, esfuerzo, modelo) **se te consulta en una tarjeta** y se registra.
11. Tests propios: reglas, aislamiento ante injection, parsers. Mínimo 3 casos.
12. Primera evaluación **solo con los ejemplos**.

### Fase 3: Medir y mejorar (12:30–17:00)
13. **La evaluación mide también el texto:** leer a mano las respuestas contra la respuesta correcta, y comparar con la línea base tonta.
14. **Un cambio, una medición.** Cada versión va a la tabla del README, también las rechazadas.
15. Corridas completas **como máximo 2–3**, y solo cuando la evaluación con los ejemplos lo justifique.
16. Cada 3–4 horas, correr `/nota-chat` para que no se acumulen huecos en el log.

### Fase 4: Endurecer (17:00–22:00)
17. `/nota-output`: chequeo gratis más búsqueda de filas débiles.
18. `/nota-codigo`: secretos, zip, README y determinismo.
19. Si hay tiempo y presupuesto: voto de 3 solo en los casos dudosos, y reportes en `code/evaluation/` (evaluación y uso).
20. **Corrida final** (si es posible, la última que cuesta). Después, chequeos de nuevo.

### Fase 5: Descanso (22:00–02:00)
21. **Dormir 3–4 horas.** El output ya está listo; lo que queda es documentar y preparar la entrevista.

### Fase 6: Cerrar (02:00–08:00)
22. Escribir el README final: arquitectura, decisiones, evaluación, fallos, costo y reparto de la IA.
23. `/jurado` en modo **deliverables**, y aplicar solo los arreglos gratis o que no cambien el output.
24. `/nota-entrevista` para generar `ENTREVISTA.md`. Hacer un simulacro con el jurado y ensayar en voz alta.
25. Armar el zip y verificar el log, el CSV y el zip con los scripts.
26. **ENTREGAR antes de las 8:00.**

### Fase 7: Entrevista (8:00–10:30)
27. 10 minutos de ensayo en voz alta: el pitch, la política principal, un cambio rechazado y el reparto de la IA.
28. Entrevista. Decir siempre los números con su conjunto y su tamaño. Admitir los fallos y explicar cómo los mediría.

---

## Reglas de oro (pegar al lado del monitor)
- **El modelo describe, el código decide.**
- **Tú decides; la IA consulta antes de elegir.**
- **Un turno = una entrada en el log, con tus palabras.**
- **Leer las respuestas, no solo las etiquetas.**
- **Nunca editar el output a mano ni hardcodear por ID.**
- **Verificar todo lo que afirmes. Si no lo mediste, decirlo.**
- **Presupuesto: avisar el costo antes de cada corrida paga.**
