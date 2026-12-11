---
name: nota-entrevista
description: Prepare the participant for the 30-point AI judge interview of HackerRank Orchestrate (or any hackathon with a voice/camera interview about the submission). Use it whenever the user asks to practice, rehearse or prepare the interview, wants likely questions, a cheat sheet or "qué me van a preguntar", or types /nota-entrevista. It writes a practice document (ENTREVISTA.md) built from the actual repo, with every number taken from the code and eval outputs, and can run a mock interview with the jurado agent.
---

# /nota-entrevista: a practice document for the AI judge interview

The interview is worth 30 points and spreads the top 10 by about 5. The judge has read the code. It rewards a participant who **owns** the decisions: one who can state the constants, give numbers with their set and size, say what breaks and why, and split honestly what they did and what the AI did. It punishes vague, inflated or memorized answers. The document you write is for the participant to study and rehearse **out loud**, so write it in Spanish, in short spoken sentences, in first person ("yo decidí…").

## Budget rule
Free only: read files, run unit tests and printers (e.g. `--decisions`), and read existing eval outputs. Never re-run the pipeline to get a number. If a number isn't on disk, write "no medido" and say how it would be measured.

## 1. Gather facts from the repo (not from memory)
- The problem: the input, the output columns, and how it is graded.
- The architecture: the modules and the boundary where the model stops and the code decides (`file:line`).
- All constants and why: thresholds, top_k, word limits, priorities, models, effort. Take them from the decision register or the code.
- The decision register in full, including rejected alternatives.
- Eval numbers per version, each **with the set and its size**, including rejected changes.
- Cost and usage numbers.
- Known failure modes, open issues, and the latest `/jurado` findings, if any.
- The AI-assistance split: what the participant decided versus what the AI wrote. Use the log and the README.

## 2. Write `ENTREVISTA.md` (in the repo's docs folder, or at the root if there is none)
Use these sections, in this order:
1. **Pitch de 60 segundos.** The problem, the approach, the headline result with its set and size, and the one thing to improve.
2. **Mapa del sistema.** A small mermaid diagram and the "frontera de determinismo" in one sentence with `file:line`.
3. **Constantes que tengo que saber de memoria.** A table: constant · valor · por qué · qué pasa si la cambio.
4. **Preguntas probables con respuesta fuerte.** 15–20 of them, grouped:
   - Diseño
   - Decisiones y ambigüedades
   - Evaluación y números
   - Fallos y robustez
   - Seguridad / injection
   - Costo
   - Uso de IA
   - "¿Qué harías con 24 h más?"

   Give each one a **respuesta fuerte** of 3–5 sentences (with a number or `file:line`) and a **trampa**: what a weak answer sounds like.
5. **Preguntas difíciles específicas de esta solución.** The 5 most uncomfortable ones: overfitting to the test set, a dead field, an unverified claim, a decision that contradicts the policy. Answer each honestly: admit it, explain it, and give the fix.
6. **Frases prohibidas.** "100% determinista", "escribí cada línea", "saco 100%", numbers without a set, "no sé" without "lo mediría así".
7. **Plantilla para respuestas.** Respuesta corta → evidencia (número / archivo) → trade-off → qué haría distinto.
8. **Checklist del día.** Camera, mic, quiet room, the document open on a second screen (if allowed), water, 10 minutes of out-loud rehearsal before starting.

Every number must have a source the participant can point to. If two sources disagree, put both and flag it. Better to find that now than in front of the judge.

## 3. Mock interview (optional, when the user wants practice)
Convene the `jurado` agent in `interview` mode, giving it the repo path and the path to `ENTREVISTA.md`. It asks the 6–8 hardest questions. The participant answers in chat (ideally after saying it aloud). Then the jurado grades each answer from 0 to 5: precise, with evidence, honest, concise. The jurado also suggests a stronger version. Add any question the participant fumbled to section 5 of the document.
