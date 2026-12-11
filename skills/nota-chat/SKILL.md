---
name: nota-chat
description: Maximize the Chat transcript score (10 pts) of HackerRank Orchestrate or a similar hackathon graded on how the participant used AI. Use it whenever the user asks how the chat or log will be graded, wants to review or list the decisions made in the conversation, wants the jurado to audit or score those decisions, asks about log.txt quality, or types /nota-chat. It surveys every decision taken in the chat (who decided, on what evidence, how it was verified), writes a decision ledger, and has the jurado agent review and score each decision and the transcript overall.
---

# /nota-chat: survey the decisions in the chat and have the jury grade them

The chat score (10 pts) rewards a participant who **drives** the AI: they frame the problem, make the calls on ambiguity with reasons, ask for evidence, reject things that don't hold up, and verify. A transcript of "build everything" followed by "ok" scores low, however good the code is. The log (`log.txt`, AGENTS.md format) is what graders read, so its quality matters as much as the decisions themselves.

## Budget rule
Free only. Read the conversation, the log, the decision register, and eval outputs that are already on disk. Don't re-run anything that bills the API.

## 1. Survey the decisions (relevar)
Build the list from three sources and reconcile them:
- **This conversation:** every point where an option was chosen. That includes question cards the user answered, "sí / no" to a proposal, corrections ("no, hazlo así"), and rejected suggestions.
- **The decision register** (`decisions.py` or equivalent): `--decisions` or read the file.
- **The log** (`log.txt`): turns, prompts and actions.

For each decision, record:
| Campo | Meaning |
|---|---|
| id / nombre | a short name |
| qué se decidió | the chosen value |
| alternativas | what else was on the table |
| quién decidió | **usuario** (chose or corrected) · **IA, aprobada por el usuario** · **IA sin consulta** |
| evidencia | the samples, measurement or doc that justified it, with set and size |
| verificación | how it was checked afterwards (test, eval, jurado), or "ninguna" |
| registrado en | registry? README? log? (each yes/no) |

Flag gaps explicitly:
- A decision in the chat but not in the registry, or the other way round.
- "IA sin consulta" on something that moves points.
- No evidence, or no verification.
- A log entry that lost information (e.g. an amount eaten by shell expansion, a missing verbatim prompt).

## 2. Write `DECISIONES_CHAT.md` (in docs/, or at the root if there is none)
- The table above, in chronological order.
- A short "cómo dirigí la IA" paragraph in the participant's voice: what they decided, what they delegated, what they rejected, and where they asked for an independent review.
- A list of gaps, each with its fix (an entry for the registry, a new log entry, a README line).

## 3. Jury review
Convene the `jurado` agent in `decision` mode. Give it `DECISIONES_CHAT.md`, the log path, and the registry. (If the `jurado` type isn't loaded, use general-purpose with "First read ~/.claude/agents/jurado.md and adopt it".) Ask it to:
- score each decision from 0 to 5 on **ownership** (did the participant decide?), **evidence**, **verification**, and **trazabilidad** (chat ↔ registry ↔ log);
- estimate the chat component out of 10, with the 3 changes that would raise it most;
- name any decision it would reverse, with its argument.

Show the user the verdict faithfully. Then give your own short take, labeled as yours.

## 4. Fix the trail (with the user's OK)
The log is append-only: never rewrite past entries. Add correction entries instead. Add the missing registry entries. From now on, make each step a short turn with its own verification, so the log reads as decisions rather than one giant "built everything" turn.

## Ongoing habit (during the contest)
After each meaningful choice, append the log entry right away with the user's literal words and the reason. Every 3–4 hours, run this skill quickly so gaps don't accumulate before the deadline.
