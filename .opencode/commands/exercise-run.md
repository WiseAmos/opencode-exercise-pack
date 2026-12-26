---
description: one-prompt exercise run or follow-up iteration
agent: run
---
Treat the following as the instructor's exercise prompt and carry it as far as the current phase allows:

$ARGUMENTS

Route it yourself:
- Research phase: write/update EXERCISE-SPEC.md from the prompt, delegate RESEARCH.md to researcher, write PLAN.md + exercise.json, run research-complete, summarise findings/kill-assumptions/plan, then invoke the exact Gate 1 command so OpenCode shows its native approve/deny permission prompt. If allowed once, continue building and validating in this same run. If rejected, stop.
- Building phase: implement, delegate tester + reviewer, fix blocking findings, run-tests, build-complete, verify, summarise proof/UNPROVEN items, then invoke the exact Gate 2 command for the native approve/deny permission prompt.
- Follow-up after verify/Gate 2/approved: if the prompt changes a technique, mechanism, telemetry, detection prior art, environment/tool assumption, scope/safety boundary, or another load-bearing external fact, run `python3 scripts/exercise_control.py re-research --reason "<short reason>"` and require fresh research + Gate 1. Otherwise run `python3 scripts/exercise_control.py iterate --reason "<short prompt summary>"`, build the change, and validate again without new research.
- Gate 1 pending: never build before approval. Re-research only if the prompt changes the exercise; otherwise summarise and invoke Gate 1 for the permission prompt.
- Never approve a gate without the native permission prompt. Tell the instructor to click Allow once, not Allow always. Report route chosen, why, validation result, UNPROVEN items, and gate outcome.
