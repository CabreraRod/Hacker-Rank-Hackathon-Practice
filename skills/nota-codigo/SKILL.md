---
name: nota-codigo
description: Maximize the Code score (30 pts) in HackerRank Orchestrate or a similar AI-agent hackathon. Use it whenever the user asks if the code or zip is ready, wants to review architecture, README, determinism, secrets or tests, is about to package the submission, or types /nota-codigo. It runs a free checker (secrets, zip contents, README sections, pinned deps, tests, nondeterminism), then audits the design against what winning submissions had.
---

# /nota-codigo: secure the 30 code points

Graders read the zip, not your intentions. Past winners scored 25–28 here, and the gap was almost never cleverness. It was **legibility of the design**: can a reviewer see in five minutes where the model stops and the code decides, how to run it, how it was evaluated, and that it can't leak a key?

## Budget rule
This skill never runs the pipeline. Everything below is free: reading files, the bundled checker, unit tests, and printers like `--decisions`.

## 1. Free mechanical check
```
python <skill>/scripts/check_code.py --repo <repo root> --zip <zip name> --code-dir code
```
Then run the project's unit tests. Errors (secrets, `.env` in the zip, no README, no entry point) block the submission. Fix them first.

## 2. Design audit (read the code)
Check each item and cite `file:line`:
| What graders reward | What to look for |
|---|---|
| The model describes, the code decides | LLM calls return typed, schema-validated facts. Decisions live in code (rules or a table), not in a prompt. |
| Injection can't reach decisions | Rules read only declared fields, never free text. There is a test that proves it. |
| Determinism / reproducibility | A response cache, stable ordering, no unseeded randomness. A re-run from the cache gives the identical output. Say honestly where it is *not* deterministic. |
| Decision register | Every ambiguity has a chosen value, why, the rejected alternative and evidence. There are no magic constants outside it (top_k, word limits, thresholds). |
| Evaluation | A script that scores on the samples with per-column numbers. ≥3 cases of your own if asked. A table of versions including rejected changes. |
| Usage / cost | Tokens and cost per model, if asked (October required it). |
| Failure handling | A row that errors doesn't kill the run; it takes a safe path and logs it. Refusals and timeouts are covered. |
| Secrets | Read from env vars only. `.env.example` with no values. `.env` gitignored and absent from the zip. |
| README | How to run (Windows plus macOS/Linux), architecture diagram, module table, decisions, eval table, failure modes, cost, honest AI-assistance split. |
| Clean structure | One entry point, small modules, no dead facts (computed but never read), no commented-out experiments. |

Flag anything the code claims but doesn't do, for example a README that says "reproduces exactly" with no proof. Unverified claims cost more in the interview than missing features.

## 3. Report
```
## Código: <errores> bloqueantes · <avisos> avisos
| # | Problema | Evidencia (file:line) | Pts estimados | Arreglo | Min | ¿Cambia el output? |
```
Mark fixes that touch prompts or anything before the LLM: they invalidate the cache and re-bill. Prefer fixes in the README, the registry and tests the night before or under time pressure.

## 4. Package
Build the zip with code (exclude pycache, venv, `.env`). Run step 1 again on the final zip. Then call `/jurado` in `deliverables` mode for an independent last look.
