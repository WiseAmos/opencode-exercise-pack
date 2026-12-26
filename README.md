# OpenCode Exercise Pack

An OpenCode-native workflow for coding out authorised cyber-range exercises that an instructor has already designed.

It coordinates research, implementation, benign markers/canaries, telemetry, detection, scoring, reset/cleanup, tester and reviewer evidence, and instructor/IR handover. It is not for ideation, live red-teaming, or implementing attack behaviour.

## What this pack adds

Stock OpenCode provides agents, tools, permissions, commands, skills and plugins, but it does not enforce an exercise-development validation loop by default. This pack adds:

- Least-privilege researcher, plan, build, tester, reviewer, explore and escalation roles
- A phase guard for research, Gate 1, building, verification, Gate 2 and approved states
- Protected pack, state, evidence and secret paths
- A shell allowlist with chaining/redirection and direct pytest denied
- Deterministic state transitions through `scripts/exercise_control.py`
- Hash-bound tester/reviewer evidence and stale-verification detection
- VM-evidence-or-UNPROVEN separation, including a distinct `approved_unproven` terminal state
- A static verifier and canonical installer/checker

This is accident prevention and tamper evidence, not an OS security boundary. Agent and test code still run as your OS user; use git/CI re-verification, read-only mounts or a separate OS user, and VM/container execution when stronger enforcement matters.

## Requirements

- OpenCode 2.x
- An OpenCode Go subscription for the model routing in `opencode.jsonc`, or edit the model IDs for another provider
- Python 3 for the installer, control script and verifier
- Node.js if you want to run the guard unit tests

The pack was live-tested with OpenCode 2.6.7 and DeepSeek V4.1 Flash through OpenRouter. The OpenCode Go catalogue and model variants still need confirmation in your own `/models` list.

## Install into an exercise repo

Clone this pack, then install it into one exercise repository:

```bash
git clone https://github.com/WiseAmos/opencode-exercise-pack.git
mkdir -p /path/to/exercise-repo
python3 opencode-exercise-pack/scripts/install.py /path/to/exercise-repo
cd /path/to/exercise-repo
python3 scripts/install.py . --check
python3 scripts/exercise_control.py doctor
```

Do not copy only `opencode.jsonc`, `AGENTS.md` and `EXERCISE-SPEC.md`. That was the old fail-open path and leaves out the guard, commands, skills, state file, control script and verifier.

The installer refuses to overwrite differing files unless `--force` is passed after review.

## Configure OpenCode Go

1. Subscribe to OpenCode Go.
2. Leave **Use balance off** if you want the subscription to remain a hard cap.
3. In OpenCode Console → Settings → Privacy, enable **Global** regions so the DeepSeek models appear.
4. Start OpenCode from the exercise repo root.
5. Run `/connect`, select OpenCode, and sign in.
6. Run `/models` and confirm every `opencode-go/...` model and variant named in `opencode.jsonc` exists. Update renamed model IDs before building.
7. Restart OpenCode so it reloads the config, commands, skills and plugin.

## Smoke-test enforcement

Before trusting the workflow:

1. Run `/exercise-status`. It should report the research phase and a guard-health marker should exist.
2. Deliberately ask the Build agent to write `src/should-not-exist.py` before Gate 1.
3. The write must be denied.

If the write is allowed, stop. Your OpenCode version's plugin or permission semantics differ, and the workflow is prompt-only in that environment.

## Use the workflow

The default `run` agent is the one-prompt orchestrator. After installation, just type your exercise prompt in OpenCode, or use `/exercise-run <your exercise prompt>`.

It routes the work itself:

1. **Research** — turns the prompt into `EXERCISE-SPEC.md`, delegates primary-source research to the researcher, writes `PLAN.md` and `exercise.json`, then stops for your **Gate 1** approval.
2. **Build** — if you click **Allow once** on the Gate 1 permission prompt, it continues in the same run: implements in slices, delegates tests/variants to the tester and review to the reviewer, and fixes blocking findings.
3. **Validate** — runs tests through the control script, checks tester/reviewer evidence, verifies static artefacts, records VM proof or explicit UNPROVEN, then stops for your **Gate 2** approval.

Gate approvals use OpenCode's native permission prompt. The agent invokes the exact gate command, the guard converts it to **ask** only in the correct phase, and you click **Allow once** to approve or **Reject** to stop. Do not use **Allow always**, and do not run exercise repos in auto-approve mode, because that would bypass the click. The Python commands remain as a headless/manual fallback:

```bash
python3 scripts/exercise_control.py gate1-approve
python3 scripts/exercise_control.py gate2-approve
python3 scripts/exercise_control.py gate2-approve-unproven --acknowledge-unproven
```

### Follow-up prompts

After an exercise is built or approved, keep typing prompts in the same repo. The `run` agent decides whether research is needed:

- **No new research** for implementation, bug fixes, refactors, tests, docs, scoring/copy changes within the approved design, or surface variants already covered by `RESEARCH.md`. It runs `exercise_control.py iterate`, builds the change, then tests/reviews/validates again.
- **New research** for a changed technique, mechanism, telemetry/event fields, detection prior art, environment/tool presence, scope/safety boundary, or another load-bearing external fact. It runs `exercise_control.py re-research`, updates the research/plan, and requires a fresh Gate 1 before building. If uncertain, it researches.

The older phase commands (`/exercise-research`, `/exercise-build`, `/exercise-verify`) remain available when you want manual control.

## Model routing

| Role | Default model | Writes |
|---|---|---|
| Run (default) | DeepSeek V4.1 Flash #high | Spec/plan plus exercise implementation; orchestrates the other roles |
| Plan | GLM-5.3 #high | `PLAN.md`, `exercise.json` |
| Researcher | DeepSeek V4.1 Flash #high | `RESEARCH.md` |
| Build | DeepSeek V4.1 Flash #high | Exercise implementation and instructor material |
| Tester | DeepSeek V4.1 Flash #low | `tests/`, `variants/` |
| Reviewer | GLM-5.3 #high | `reports/review.json` |
| Explore | Hy4 Flash #none | None |
| Escalate | Kimi K3.1 Pro #max | None |

The default `run` agent is phase-bound by the guard: research-phase writes are limited to spec/plan/contract, building-phase writes to exercise roots, and it still cannot write research, tests or review reports itself. Websearch is disabled because it can require unavailable input and cancel runs; researcher, plan and reviewer use webfetch against primary sources.

## Data rules

- Synthetic data only in prompts and fixtures.
- No real agency topology, operator results, credentials or findings.
- Use zero-retention models for sensitive material and verify current provider retention before use.
- Benign markers/canaries only; simulate observable signals rather than building real malware behaviour.

## Testing evidence

See [`docs/TESTING.md`](docs/TESTING.md) for the baseline-versus-upgraded live test, spend, defects found, proven behaviour and remaining limits.

One benign live task scored about 68/100 for the baseline pack and 88/100 for the upgraded pack. That is evidence the harness improved on that task, not proof that DeepSeek or the pack is flawless in general.

## Repository layout

```text
.opencode/commands/    Phase commands
.opencode/plugins/     Exercise phase guard
.opencode/skills/      Research, detection and VM-verification procedures
.exercise/state.json   Initial workflow state
scripts/install.py     Canonical installer/checker
scripts/exercise_control.py
                       Deterministic transitions, evidence and test runner
scripts/exercise_verify.py
                       Static verifier
AGENTS.md              Exercise-development rules
EXERCISE-SPEC.md       Instructor exercise specification template
INSTALL.md             Short install and smoke-test guide
WORKFLOW.md            Workflow summary
PROMPT.md              Master exercise-development prompt
docs/TESTING.md        Live test and upgrade evidence
```
