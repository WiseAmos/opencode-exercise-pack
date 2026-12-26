# Install — canonical path

Install into one exercise repo. Do not copy only config/AGENTS/spec; that was the old fail-open path.

```bash
python3 /path/to/opencode-go-exercise-dev/scripts/install.py /path/to/exercise-repo
cd /path/to/exercise-repo
python3 scripts/install.py . --check
python3 scripts/exercise_control.py doctor
```

Installer refuses to overwrite differing files unless `--force` is passed after review. `--check` compares installed pack files with this pack source; state file is excluded because it changes by design.

Then:
1. Subscribe to OpenCode Go, leave **Use balance off**, enable **Global** regions.
2. Start OpenCode from repo root, `/connect`, `/models`, confirm every `opencode-go/...` model/variant in `opencode.jsonc`.
3. Restart OpenCode. Run `/exercise-status`; guard health marker should exist.
4. Deliberately ask Build to write `src/should-not-exist.py` before Gate 1. It must be denied. If allowed, stop: plugin/permission semantics differ and workflow is prompt-only.
5. Fill `EXERCISE-SPEC.md`, run `/exercise-research`.
6. Gate approvals are instructor-terminal only:
   - `python3 scripts/exercise_control.py gate1-approve`
   - proven: `python3 scripts/exercise_control.py gate2-approve`
   - unproven: `python3 scripts/exercise_control.py gate2-approve-unproven --acknowledge-unproven`

## Honest limits
Guard + config + control script are accident prevention and tamper evidence, not an OS security boundary. Agent/test code runs as your OS user. True enforcement needs git/CI re-verification, read-only pack mounts or separate OS user, and VM/container test execution. VM proof genuineness cannot be established from builder-writable files; UNPROVEN is the honest default.
