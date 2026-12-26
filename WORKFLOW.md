# Supervision loop

DeepSeek researches/builds well; it does not reliably verify itself. The default `run` agent orchestrates the loop from one prompt.

1. **Prompt:** type the exercise, or `/exercise-run <prompt>`. In research phase, `run` writes the spec, delegates RESEARCH.md to researcher, writes PLAN.md + exercise.json, and control `research-complete` validates/hash-binds them into `gate1_pending`.
2. **Gate 1:** `run` summarises research/plan and invokes the exact gate command; guard returns `ask` only in `gate1_pending`, so OpenCode shows its native Allow once / Reject prompt. Allow once continues the same run; Reject stops.
3. **Build:** continues after Gate 1 Allow once, or from a follow-up prompt. `run` implements slices; tester writes tests/variants; reviewer writes reports/review.json. Tests run only via control `run-tests` in an isolated copy. Control `build-complete` requires current-hash tester+reviewer reports and zero open blocking findings.
4. **Validate:** control `verify` runs static/report checks, renders PROOF.md/VERIFY-REPORT.md, records VM evidence or explicit UNPROVEN, and moves to `gate2_pending` only on pass.
5. **Gate 2:** native Allow once / Reject prompt, guard-`ask` only in `gate2_pending`. Proven -> `approved`; unproven -> `approved_unproven` with explicit acknowledgement in the exact command.
6. **Follow-up prompts:** keep typing in the same repo.
   - No new research needed (implementation, bug fix, refactor, tests, docs, scoring/copy within approved design, covered surface variant): control `iterate` returns verify/gate2/approved states to `building`, preserving Gate 1/research and clearing stale verification/Gate 2. Then build + validate again.
   - Research needed (technique, mechanism, telemetry/event fields, detection prior art, environment/tool presence, scope/safety, or another load-bearing external fact; uncertain counts as needed): control `re-research` returns to `research`, clears Gate 1/Gate 2/verification, and requires fresh research-complete + Gate 1 before building.

Definition of done: static/report verify pass + VM proof or explicit UNPROVEN + instructor Gate 2. Builder never self-approves. Plausible code is not proof.
