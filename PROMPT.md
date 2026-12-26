# Master prompt — build my exercise

Type this as a normal prompt to the default `run` agent, or use `/exercise-run` with it. It will research, pause for Gate 1, then build and validate after approval. Fill in the bracketed parts.
Delete any line that doesn't apply; rough notes are fine, the agent will
research and structure the rest.

---

Build this cyber-range exercise for me. The idea is mine and already decided;
your job is to research how to build it correctly, then code it out.

## My plan

[DESCRIBE YOUR EXERCISE IDEA HERE — what happens, stage by stage, in your
own words. Rough is fine. Example shape: "Operators get a Windows workstation
in a finance network. Stage 1: ... Stage 2: ... They must detect X before Y."]

## Details

- Operators being tested: [e.g. SOC analysts / CII sector operators / students]
- Sector dressing: [finance / energy / healthcare / generic / other]
- Environment available: [e.g. Windows VMs + Sysmon / Linux containers / simulated logs only]
- Difficulty and duration: [e.g. intermediate, 60–90 minutes]
- Technique(s) I want tested: [names or MITRE IDs, if known]
- Anything that must NOT happen: [out-of-scope systems, actions, data]

## How to work

1. **Research first.** Researcher writes RESEARCH.md; plan writes PLAN.md + exercise.json; control research-complete hash-binds them: mechanism, exact telemetry (event IDs,
   field names), existing detection logic, and benign test references.
   Primary sources first — MITRE ATT&CK, Microsoft Learn / Sysmon / EDR docs,
   Sigma rules, Atomic Red Team, original incident reports. Write RESEARCH.md
   with every load-bearing claim cited (source URL, date accessed) and labelled
   verified, inferred, or unproven. Never code a technique from memory alone.
   If research shows part of my plan is wrong, impossible, or unsafe, stop and
   tell me before building around it.
2. **Gate 1 — stop for my approval.** Show me RESEARCH.md findings, kill-
   assumptions, and the slice list (scaffold, benign markers, telemetry,
   detection rules, scoring, reset/cleanup, tests, instructor guide).
   Do not code until I click Allow once on the Gate 1 permission prompt.
3. **Build slice by slice**, running tests after each one. Benign markers only:
   simulate the observable signal of each technique, never real malware
   behaviour, persistence, evasion, or credential theft. Scope must be an
   explicit allowlist enforced in code. Synthetic data only; no real
   credentials or sensitive data anywhere.
4. **Use the tester subagent** for tests and one held-out variant that changes
   surface details without changing the technique. Tests must prove: clean
   start, expected telemetry, correct scoring, no false positives on benign
   activity, and full reset with cleanup verification.
5. **Use the reviewer subagent** before declaring done: scope, safety, cleanup,
   detection validity, blind/fair scoring, and uncited research claims.
   Fix blocking findings; tests decide disputes, not opinions.
6. **Verify on a snapshot VM.** Setup from clean, every stage's telemetry
   checked in actual logs, detection fires on exercise and not on benign
   baseline, scoring matches ground truth (perfect/partial/none runs),
   reset + cleanup proven, second setup identical. If you cannot run the
   VM, label it UNPROVEN and give me exact commands. Never declare done
   on plausible code.
7. **Gate 2 — proof bundle.** Show verify output, reviewer findings/fixes,
   simulated-vs-real and unproven lists. I approve Gate 2 by clicking Allow once on the permission prompt; unproven work is approved_unproven only; you never self-approve.
8. **Escalate only if stuck.** If you loop on a bug or sources conflict, use
   the escalate subagent once with the evidence, then continue.

## Deliverables

- RESEARCH.md (cited claims, verified/inferred/unproven)
- Exercise code with one setup command, one reset command, one cleanup-check command
- Detection rules and scoring script (deterministic: same telemetry, same score)
- Tests, including false-positive and reset tests
- One held-out variant
- Instructor guide: setup, run, debrief, common operator mistakes, answer key

## Reporting

At the end, report plainly: what was built, what tests passed or failed, what
is simulated vs real, what remains unproven, and anything in my plan that
research contradicted. Do not present synthetic results as measured results.
Ask me only about genuine blockers; for everything else, state your assumption
and proceed.
