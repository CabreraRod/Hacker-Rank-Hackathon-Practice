---
name: nota-output
description: Maximize the Output CSV score (30 pts) in HackerRank Orchestrate or any hackathon graded row-by-row against hidden labels. Use it whenever the user asks if the output is correct, wants to check output.csv before submitting, sees eval numbers, is deciding casing, enums, empty values or literal strings, or types /nota-output. It runs a free deterministic checker, compares against the samples, finds weak rows, and proposes code-level fixes, never hand edits.
---

# /nota-output: secure the 30 output points

The output is graded row by row against hidden gold labels. It is the component that spreads the top 10 the most (about 6 points). Most lost points are boring: casing, enum spelling, column order, a literal string that differs slightly from the samples, a truncated document. Catch those for free before thinking about anything clever.

## Golden rule
Every value in the CSV comes from the code. Never hand-edit the output and never special-case a row by ID. A fix is a change to the code that generalizes, measured on the samples. Fixing one row by hand is cheating, and the interview will expose it.

## Budget rule
Re-running the pipeline costs API credit. Before any paid run, say what it will cost (from the last `usage_report`) and wait for the user's OK. Everything in step 1 and step 2 is free.

## 1. Free structural check
Run the bundled checker (path relative to this skill):
```
python <skill>/scripts/check_output.py --output <out.csv> --input <input.csv> --sample <sample.csv> \
   --columns <exact header from the spec> --key <cols shared with input> \
   --enum <col>=<values from the spec> ...
```
Take the enums and columns **from the problem statement**. Then read the samples for disagreements (casing, blanks). Every disagreement between the spec and the samples is a decision: make sure it is in the decision register with both options, and point it out to the user. Don't pick silently.

## 2. Free content audit (no API)
- **Literal strings:** the samples' fixed replies (e.g. "Escalate to a human") must match byte for byte.
- **Distribution sanity:** compare the class mix of the output with the samples. An enormous skew (everything escalated) is suspicious.
- **Weak rows:** look for rows whose answer says "the docs don't cover…" or similar, and check whether the corpus actually covers it (grep). This is how the truncation bug was found in the practice run.
- **Context limits:** check whether the code truncates documents, chunks or images. Measure how many inputs exceed the limit (`wc -w`, file sizes).
- **Samples beyond the enums:** the eval usually scores only the categorical columns. Read the free-text columns of the samples against the gold by hand. That's where silent failures live.
- **Injection rows:** make sure they answer only the legitimate part.

## 3. Report
```
## Output: <N> filas · <errores> errores · <avisos> avisos
| # | Problema | Filas afectadas | Pts estimados | Arreglo en código | ¿Cuesta API? |
```
Order the table by points per minute. For each fix, say whether it invalidates the cache (a prompt change re-bills every row; a change to code after the LLM is free).

## 4. Before the final run
Convene `/jurado` in `change` mode with the before/after numbers. Then run the pipeline once, run step 1 again on the new CSV, and record the change in the eval table of the README.
