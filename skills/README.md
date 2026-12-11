# Skills y agente para el hackathon

Instalados en `~/.claude/skills/` y `~/.claude/agents/`. Esta carpeta es una copia de respaldo.

| Comando | Parte calificada | Qué hace | ¿Gasta crédito? |
|---|---|---|---|
| `/jurado` | todas | Convoca al agente `jurado`: contexto limpio, solo lectura, argumenta en contra y da un veredicto con riesgos por puntos | No |
| `/nota-output` | Output (30) | `scripts/check_output.py`: columnas, filas, orden, enums, literales, mayúsculas contra el sample. Luego audita las filas débiles | No (avisa antes de una corrida paga) |
| `/nota-codigo` | Código (30) | `scripts/check_code.py`: secretos, zip, secciones del README, versiones fijadas, tests, no determinismo. Luego audita el diseño | No |
| `/nota-entrevista` | Entrevista (30) | Escribe `ENTREVISTA.md` con pitch, constantes, 15-20 preguntas con respuesta fuerte, preguntas difíciles y simulacro con el jurado | No |
| `/nota-chat` | Chat (10) | Releva las decisiones del chat, el registro y el log en `DECISIONES_CHAT.md`, y el jurado las califica | No |

Reinstalar en otra máquina:
    cp skills/agents/jurado.md ~/.claude/agents/
    cp -r skills/jurado skills/nota-* ~/.claude/skills/
