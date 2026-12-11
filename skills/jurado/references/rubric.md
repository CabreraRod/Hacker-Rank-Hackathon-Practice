# Rúbrica del jurado — HackerRank Orchestrate

## Puntaje (100)
| Componente | Máx | #1 agosto | #1 octubre | Mejor histórico |
|---|---|---|---|---|
| Chat (`log.txt`) | 10 | 8.9 | 8.8 | 9.9 |
| Entrevista IA | 30 | 26.1 | 25.8 | 27.0 |
| Output CSV | 30 | 23.1 | 28.8 | 29.1 |
| Código | 30 | 26.1 | 25.2 | 28.2 |
| **Total** | 100 | 84.2 | **88.6** | 94.2 (suma de los mejores) |

En el top 10 de agosto, la diferencia entre el #1 y el #10 fue de 6.0 en el output, 5.1 en la entrevista, 2.1 en el código y 1.1 en el chat.

## Checklist de entregables
**Output CSV**
- [ ] Columnas exactas, en el orden del enunciado; mismo número de filas que la entrada, en el mismo orden.
- [ ] Los enums son válidos. Las mayúsculas siguen la decisión registrada (enunciado vs ejemplos).
- [ ] Ningún campo obligatorio vacío, salvo donde los ejemplos lo dejan vacío.
- [ ] Los textos literales son idénticos a los de los ejemplos.
- [ ] Se generó con el código y no se editó a mano. No hay respuestas hardcodeadas por ID.

**Código / zip**
- [ ] Un punto de entrada claro, y el README dice cómo correrlo.
- [ ] `requirements.txt` con versiones fijas.
- [ ] Los secretos solo vienen de variables de entorno. Ni `.env` ni claves en el zip.
- [ ] Determinismo: caché, reglas en código, orden estable.
- [ ] Evaluación con números, nombrando el conjunto y su tamaño, y con los cambios rechazados.
- [ ] Reporte de uso: tokens y costo por modelo, si se pide.
- [ ] Tests propios (≥3 casos si se pide).
- [ ] El README cubre: arquitectura, decisiones, modos de fallo, costo y el reparto honesto de qué hizo la IA.

**Log / chat**
- [ ] Existe el acuerdo y hay una entrada por turno con el formato de AGENTS.md.
- [ ] Muestra decisiones del participante, verificación y correcciones.

**Tiempo**
- [ ] ≥1 hora de margen antes del cierre. La entrevista va después de entregar.

## Lo que el juez de la entrevista castiga
- "100% determinista", "escribí cada línea", "saco 100%".
- Números sin decir el conjunto ni su tamaño.
- No saber las constantes propias (top_k, umbrales, prioridades).
- No poder decir qué pasa si falla X.
