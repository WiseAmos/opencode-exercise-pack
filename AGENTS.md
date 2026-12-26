# Exercise development rules

This repo builds authorised cyber-range exercises. The exercise idea comes from
the instructor; the agent's job is to code it out faithfully, safely, and with tests.

## Non-negotiables

- Benign markers only. Simulate the observable signal of a technique; never build
  real malware behaviour, persistence, evasion, credential theft, or destructive actions.
- Scope is an explicit allowlist (hosts, accounts, network ranges) in the exercise
  spec. Code must refuse to run outside it.
- Every exercise ships with: setup, stage graph, telemetry, detection logic,
  scoring rubric, reset, and cleanup verification. No exercise is done without
  a tested reset.
- Scoring is blind where operators are being assessed: the scorer sees telemetry
  and operator actions, not the exercise script.
- Held-out variants change surface details (names, timing, layout, sector dressing)
  without changing the technique, so operators cannot memorise the script.
- No real credentials, agency data, or sensitive findings in code, fixtures,
  logs, or prompts. Synthetic data only, labelled as synthetic.
- Secrets come from the environment or a vault at runtime, scoped and expiring.
  Never hardcode them, never print them.

## Research protocol

The instructor brings the idea; the agent researches how to build it correctly.

- Never code a technique from memory alone. Before building a stage, research:
  mechanism, exact telemetry (event IDs, field names), existing detection
  logic, and benign test references.
- Primary sources first: MITRE ATT&CK, platform/vendor docs (Microsoft Learn,
  Sysmon, EDR), Sigma rules, Atomic Red Team definitions, original incident
  reports. Blogs and videos are leads, not evidence.
- Separate components (storage, execution, persistence, hiding) and variants.
  Never merge two reports or campaigns into one mechanism.
- State the environment each claim assumes: privilege state (standard user,
  filtered admin token, elevated), clean install vs developer machine vs
  managed image, tool/binary presence and version. No universal claims
  without measurement.
- Record everything in `RESEARCH.md`: claim, source URL, date accessed, and
  label — verified, inferred, or unproven. The reviewer checks load-bearing
  claims against these sources.
- Research the observable signal and its detection. Do not fetch or reproduce
  malware samples or exploit code. Check licences before reusing rules/tests.

## Workflow

1. Read `EXERCISE-SPEC.md` for the current exercise. If a field is missing or
   contradictory, ask once, then proceed with the stated assumption recorded.
2. Research each stage (researcher subagent) and write `RESEARCH.md` before
   coding it. Surface mechanism or telemetry surprises to the instructor
   before building around them.
3. Implement in small slices and run tests after each: scaffold → marker →
   telemetry → detection → scoring → reset/cleanup → instructor notes.
4. Write tests before claiming a slice works: clean start, expected telemetry,
   correct score, false positives on benign activity, full reset.
5. Keep the exercise reproducible: pinned dependencies, seeded randomness,
   one command to set up, one command to reset, one command to verify cleanup.
6. Definition of done: verify passes on a snapshot VM (clean setup, stage
   telemetry in actual logs, detection fires / benign baseline does not,
   scoring vs ground truth, reset + cleanup proven, idempotent second run)
   AND instructor Gate 2 approval of the proof bundle. Builder never
   self-approves. If the VM cannot be run, label UNPROVEN with exact commands.
7. Report honestly: what passed, what failed, what is simulated vs real, and
   what remains unproven. Never present synthetic results as measured results.

## Code quality

- Backend quality first: maintainable, scalable, secure, DSA-sane. No accidental
  O(n^2) on log/telemetry paths; justify data structures for large inputs.
- Small, reviewable diffs. Match the existing stack and style of the repo.
- Deterministic scoring: same telemetry in, same score out. Log every scoring
  decision with the evidence that produced it.


## Harness enforcement
- State, evidence, PROOF.md and VERIFY-REPORT.md are written only by `scripts/exercise_control.py`. Never hand-edit them.
- Gate approvals must go through OpenCode's native permission prompt: agent invokes the exact gate command only in the correct phase, guard returns `ask`, instructor clicks Allow once or Reject. Never Allow always or auto-approve. Reopen/reset-exercise remain instructor-terminal only.
- Default `run` agent orchestrates one prompt through research -> Gate 1 permission prompt -> build -> validate -> Gate 2 permission prompt. Follow-up prompts use `iterate` when no load-bearing fact changes, or `re-research` when technique/mechanism/telemetry/detection/environment/scope facts change or are uncertain.
- Tests run only via `python3 scripts/exercise_control.py run-tests` (isolated copy). Direct pytest/shell writes are denied.
- Researcher writes RESEARCH.md only; plan writes PLAN.md/exercise.json only; tester writes tests/variants only; reviewer writes reports/review.json only; build never edits tests/reports/protected files.
- VM unavailable means explicit UNPROVEN and terminal `approved_unproven`, never `approved`.
