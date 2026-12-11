---
name: jurado
description: Convene an independent jury (the `jurado` agent) to audit a decision during HackerRank Orchestrate or any scored AI-agent hackathon. Use it whenever the user types /jurado, asks for an auditor, a second opinion, "qué diría el jurado", whether to keep or reject a change, whether a deliverable is ready to submit, or wants to rehearse the AI judge interview. Also use it proactively before an irreversible or high-impact step in the contest: picking an escalation or labeling policy, accepting a change that moved eval numbers, launching a full paid run, or packaging the final submission.
---

# /jurado: an independent jury for hackathon decisions

The point of a jury is **independence**. I (the main agent) helped build the solution, so I am biased toward it. The `jurado` agent starts with a clean context, reads the repo and the evidence itself, and argues against the proposal. Your job is to give it a fair, complete brief without leading it, and then bring its verdict back to the user so *they* decide.

## 1. Pick the mode
| The user wants… | Mode |
|---|---|
| to choose between options (policy, labels, model, architecture) | `decision` |
| to keep or reject a change that has before/after numbers | `change` |
| to know if the CSV, zip, README and log are ready | `deliverables` |
| to practice the interview | `interview` |

If the user's words don't make it clear, infer it from what was just happening in the conversation. Only ask if it is truly ambiguous.

## 2. Build the brief (neutral, complete, verifiable)
Write the brief so that someone who missed the whole conversation could judge it:
- **Repo root** and the key files (entry point, agent/rules, decision register, README, output, log path).
- **The question**, phrased neutrally. Write "¿A o B?" with both sides stated fairly. Don't write "confirma que A es mejor".
- **The options** and what each implies.
- **The evidence with sets and sizes**: e.g. "sample_support_tickets.csv, 10 rows: status 10/10, product_area 7/10 (v2) vs 6/10 (variant)". Include the commands that produced it, so the jury can re-check.
- **Constraints**: time left until the submit target, budget left, the user's prior decisions (so the jury doesn't relitigate them, though it may flag them as risks).
- **Billing rule**: tell it which commands are served from cache and safe, and that it must not run anything that bills the API.

Don't include your own recommendation. If you have a hunch, keep it until after the verdict comes back.

## 3. Dispatch
Call the Agent tool with `subagent_type: "jurado"`, a short description such as "Jurado: auditar política de escalado", and the brief as the prompt. For `deliverables`, it is worth running it in parallel with your own checks (row count, enums, zip listing), since the jury reads independently.

If `jurado` is not available as an agent type (agents load when a session starts, so a session opened before the file existed won't have it), use `subagent_type: "general-purpose"`. Start its prompt with: "First read ~/.claude/agents/jurado.md and adopt it fully as your role, limits and output format (ignore its YAML frontmatter)."

For a major or close call, you may convene **two** jurors in parallel with the same brief. If they disagree, show both verdicts; the disagreement itself is useful information.

## 4. Bring the verdict back
- Show the user the verdict faithfully: the verdict line, the top risks with points at stake, and the judge's question. Don't soften a RECHAZAR.
- Then give your own take in one or two lines, clearly labeled as yours, especially where you disagree with the jury and why.
- **The user decides.** Ask with one question, for example "¿Aplicamos el arreglo 1?", and act only on their answer.
- Once decided, record it:
  - in the project's decision register (`decision(...)`, using the snippet the jury proposed, adjusted to what the user chose);
  - in the log, if the contest requires a log (AGENTS.md). Note that an independent review was run and what changed because of it. This is good evidence for the chat score, because it shows the participant verifying rather than accepting.

## When not to call it
Trivial or reversible choices (a variable name, a formatting tweak) aren't worth a jury round. Spend it on choices that move points: policies, labels, accepted or rejected changes, the final package, and interview prep.

## Reference
`references/rubric.md` has the scoring components, the past winners' numbers, and the deliverables checklist the jury uses. Read it if you need to explain a verdict to the user or add an item to the brief.
