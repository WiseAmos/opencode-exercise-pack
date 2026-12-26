# Supervision loop

DeepSeek researches/builds well; it does not reliably verify itself.

1. **Research:** researcher writes RESEARCH.md (strict claim table), plan writes PLAN.md + exercise.json. Control `research-complete` validates and hash-binds them, phase `gate1_pending`.
2. **Gate 1:** instructor reviews and runs `python3 scripts/exercise_control.py gate1-approve` in their own terminal. Agents are guard-denied from invoking it.
3. **Build:** build agent implements slices; tester writes tests/variants; reviewer writes reports/review.json. Tests run only via control `run-tests` in an isolated copy, producing structured tester evidence. Control `build-complete` requires current-hash tester+reviewer reports and zero open blocking findings.
4. **Verify:** control `verify` runs static/report checks, renders PROOF.md/VERIFY-REPORT.md, records VM evidence or explicit UNPROVEN, phase `gate2_pending` only on pass.
5. **Gate 2:** instructor terminal only. Proven → `approved`; unproven → `approved_unproven` with explicit acknowledgement.
6. **Fix after verify:** instructor `reopen --reason ...` returns to building and clears verify/gate2. Edits in verify/gate2/approved phases are denied.

Definition of done: static/report verify pass + VM proof or explicit UNPROVEN + instructor Gate 2. Builder never self-approves. Plausible code is not proof.
