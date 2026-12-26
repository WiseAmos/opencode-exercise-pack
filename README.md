# OpenCode Exercise Pack

**Turn one exercise idea into a researched, built and validated cyber-range exercise — with you approving the two key decisions.**

Type your exercise prompt in OpenCode. The pack researches how to build it, asks you to approve the plan, builds it, tests and reviews it, validates the result, then asks you to approve the final proof.

```text
Your prompt
    ↓
Research + plan
    ↓
Gate 1: Allow once / Reject
    ↓
Build + test + review
    ↓
Validate
    ↓
Gate 2: Allow once / Reject
```

## What is this for?

This pack is for instructors who already have an authorised cyber-range exercise in mind and want an AI coding agent to build it properly.

It helps produce the full exercise package:

- Exercise specification and stage graph
- Primary-source research with cited claims
- Benign markers/canaries that simulate observable signals
- Telemetry and detection logic
- Scoring rubric and ground truth
- Tests and held-out variants
- Reset and cleanup verification
- Instructor guide and IR handover material
- Proof report showing what passed and what remains unproven

It is **not** for live red-teaming, malware development, credential theft, persistence, evasion or destructive behaviour. The goal is to simulate the signal operators must detect, not to build the real attack.

## Why use it?

Stock OpenCode is a capable coding agent, but it does not enforce an exercise-development process by default. This pack adds that process:

- **One-prompt workflow** — describe the exercise once; the default `run` agent coordinates research, building, testing, review and validation.
- **Research before code** — a researcher checks primary sources for mechanism, telemetry fields, detection prior art and benign test references before implementation.
- **Human gates** — Gate 1 approves the research and plan. Gate 2 approves the final proof. Both use OpenCode's native **Allow once / Reject** permission prompt.
- **Independent checks** — separate tester and reviewer roles write the tests and review findings. The builder cannot quietly mark its own work as done.
- **Phase guard** — code cannot be edited before Gate 1, protected pack/state/evidence files cannot be edited by agents, and shell commands are allowlisted.
- **Evidence, not vibes** — tester/reviewer reports are hash-bound to the exercise tree, so stale verification is detected after changes.
- **Honest proof** — without VM/log evidence, the result is labelled **UNPROVEN** and can only finish as `approved_unproven`, never as fully approved.
- **Easy follow-ups** — keep typing prompts after the first build. Small changes go straight to build + validate; changes to technique, telemetry, environment or scope go back through research and Gate 1.

## Requirements

- OpenCode 2.x
- Python 3
- An OpenCode Go subscription for the default model routing, or edit `opencode.jsonc` to use another provider
- Node.js only if you want to run the guard unit tests

The pack was live-tested with OpenCode 2.6.7 and DeepSeek V4.1 Flash through OpenRouter. Confirm the OpenCode Go model names in your own `/models` list before your first run.

## Install

Install the pack into **one exercise repository**. It does not modify OpenCode itself.

```bash
git clone https://github.com/WiseAmos/opencode-exercise-pack.git
mkdir -p my-exercise
python3 opencode-exercise-pack/scripts/install.py my-exercise
cd my-exercise
python3 scripts/install.py . --check
python3 scripts/exercise_control.py doctor
```

Then start OpenCode from the exercise repo:

```bash
opencode
```

In OpenCode:

1. Run `/connect` and sign in to OpenCode Go.
2. Run `/models` and confirm the `opencode-go/...` models in `opencode.jsonc` exist. Update any renamed model IDs.
3. Restart OpenCode.
4. Run `/exercise-status`.

For OpenCode Go, leave **Use balance off** if you want the subscription to act as a hard cap, and enable **Global** regions in OpenCode Console → Settings → Privacy if DeepSeek models do not appear.

### Quick enforcement check

Before your first real exercise, ask the agent to write `src/should-not-exist.py` before Gate 1. The guard should deny it. If it is allowed, stop: your OpenCode version is not enforcing the plugin/permissions as expected.

## Use it

Just type your exercise prompt, or use `/exercise-run`:

```text
/exercise-run Build a 60-minute SOC exercise for finance operators.
Stage 1 emits a benign marker for suspicious process creation.
Stage 2 emits a synthetic network beacon to an allowlisted lab host.
Operators must detect, contain and report both stages using Sysmon-style telemetry.
Include scoring, reset, cleanup verification and one held-out variant.
Synthetic data only. No real malware behaviour.
```

What happens next:

1. **Research** — the agent writes the exercise spec, delegates research, then writes the plan.
2. **Gate 1** — you review the summary and click **Allow once** or **Reject**.
3. **Build** — if allowed, it continues in the same run and builds the exercise.
4. **Test + review** — tester and reviewer roles check the work; blocking findings must be fixed.
5. **Validate** — tests, static checks and proof/UNPROVEN reporting run.
6. **Gate 2** — you click **Allow once** or **Reject** on the final proof.

Click **Allow once**, not **Allow always**. Do not use auto-approve mode in exercise repos, because it would bypass the gate clicks.

## Follow-up prompts

After the first build, keep typing in the same repo:

```text
Change the scoring weights and add a partial-credit case.
```

That goes straight to build + validate because it does not change the underlying technique or telemetry.

```text
Add a second telemetry source and change the detection point.
```

That goes back through research and Gate 1 because the load-bearing facts changed.

Rule of thumb:

- **No new research:** implementation, bug fixes, refactors, tests, docs, scoring/copy changes, covered surface variants.
- **New research:** technique, mechanism, telemetry/event fields, detection prior art, environment/tool presence, scope or safety boundary changes.
- **Uncertain:** research.

## Commands

Most users only need normal prompts or `/exercise-run`.

| Command | Use |
|---|---|
| `/exercise-run <prompt>` | Start or continue the full workflow |
| `/exercise-status` | Show phase, guard health, blockers and next step |
| `/exercise-research` | Manual research phase only |
| `/exercise-build` | Manual build phase only |
| `/exercise-verify` | Manual validation only |
| `/exercise-approve-gate1` | Show the Gate 1 approve/deny prompt |
| `/exercise-approve-gate2` | Show the Gate 2 approve/deny prompt |

## Safety and limits

- Use synthetic data only. Do not put real credentials, agency topology, operator results or sensitive findings in prompts or fixtures.
- Keep scope explicit: allowlisted hosts, accounts and network ranges only.
- Benign markers/canaries only. Simulate observable signals; do not build real attack behaviour.
- This pack is accident prevention and tamper evidence, not an OS security boundary. Agent and test code still run as your OS user.
- For stronger enforcement, use git/CI re-verification, read-only pack mounts or a separate OS user, and run exercises in a VM/container.
- VM proof cannot be established from builder-writable files alone. If you cannot run the snapshot VM, keep the exercise labelled UNPROVEN.

## Testing evidence

See [`docs/TESTING.md`](docs/TESTING.md) for the live baseline-versus-upgraded test.

On one frozen benign synthetic-telemetry task, the earlier pack scored about **68/100** and the upgraded pack about **88/100**. That shows the harness improved on that task; it does not prove the pack or model is flawless in general.

## Repository layout

```text
.opencode/commands/    /exercise-run and phase commands
.opencode/plugins/     Phase guard
.opencode/skills/      Research, detection and VM-verification procedures
scripts/install.py     Installer and checker
scripts/exercise_control.py
                       State transitions, tests, evidence and gates
scripts/exercise_verify.py
                       Static verifier
AGENTS.md              Exercise-development rules
EXERCISE-SPEC.md       Exercise specification template
INSTALL.md             Short install guide
WORKFLOW.md            Workflow summary
PROMPT.md              Example master prompt
docs/TESTING.md        Live test evidence and limits
```
