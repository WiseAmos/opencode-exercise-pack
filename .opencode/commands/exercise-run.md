---
description: one-prompt exercise run or follow-up iteration
agent: run
---
Treat the following as the instructor's exercise prompt and carry it as far as the current phase allows:

$ARGUMENTS

Route it yourself:
- Research phase: write/update EXERCISE-SPEC.md from the prompt, delegate RESEARCH.md to researcher, write PLAN.md + exercise.json, run research-complete, then stop for instructor Gate 1.
- Building phase: implement, delegate tester + reviewer, fix blocking findings, run-tests, build-complete, verify, then stop for instructor Gate 2.
- Follow-up after verify/Gate 2/approved: if the prompt changes a technique, mechanism, telemetry, detection prior art, environment/tool assumption, scope/safety boundary, or another load-bearing external fact, run `python3 scripts/exercise_control.py re-research --reason "<short reason>"` and require fresh research + Gate 1. Otherwise run `python3 scripts/exercise_control.py iterate --reason "<short prompt summary>"`, build the change, and validate again without new research.
- Gate 1 pending: never build. Re-research only if the prompt changes the exercise; otherwise stop for Gate 1.
- Never approve Gate 1 or Gate 2 yourself. Report the route chosen, why, validation result, UNPROVEN items, and exact next gate command when paused.
