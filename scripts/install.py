#!/usr/bin/env python3
"""Install/check the canonical OpenCode exercise pack. Stdlib only."""
import argparse, hashlib, shutil, sys
from pathlib import Path
FILES=[
"opencode.jsonc","AGENTS.md","EXERCISE-SPEC.md","WORKFLOW.md","PROMPT.md","INSTALL.md","PACK-VERSION","PACK-MANIFEST.sha256",
".opencode/commands/exercise-run.md",".opencode/commands/exercise-research.md",".opencode/commands/exercise-approve-gate1.md",".opencode/commands/exercise-build.md",
".opencode/commands/exercise-verify.md",".opencode/commands/exercise-approve-gate2.md",".opencode/commands/exercise-status.md",
".opencode/plugins/exercise-guard/index.ts",".opencode/plugins/exercise-guard/guard.js",".opencode/plugins/exercise-guard/guard.test.js",
".opencode/skills/exercise-research/SKILL.md",".opencode/skills/detection-rule/SKILL.md",".opencode/skills/vm-verify/SKILL.md",
"scripts/exercise_control.py","scripts/exercise_verify.py","scripts/install.py",".exercise/state.json"]
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("target"); ap.add_argument("--check",action="store_true"); ap.add_argument("--force",action="store_true")
    args=ap.parse_args(); src=Path(__file__).resolve().parent.parent; dst=Path(args.target).resolve()
    if args.check:
        bad=[]
        for rel in FILES:
            if rel in (".exercise/state.json","EXERCISE-SPEC.md","opencode.jsonc"): continue
            if not (dst/rel).is_file(): bad.append(f"missing {rel}")
            elif sha(src/rel)!=sha(dst/rel): bad.append(f"differs {rel}")
        print("\n".join(bad) if bad else "pack check PASS")
        return 1 if bad else 0
    conflicts=[]
    for rel in FILES:
        if (dst/rel).exists() and sha(src/rel)!=sha(dst/rel): conflicts.append(rel)
    if conflicts and not args.force:
        print("Refusing to overwrite differing files (use --force only after review):")
        print("\n".join(conflicts)); return 1
    for rel in FILES:
        out=dst/rel; out.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src/rel,out)
    print(f"installed canonical pack into {dst}")
    print("Next: restart OpenCode there, /models, /exercise-status, deliberate pre-Gate-1 write must be denied, then type your exercise prompt or /exercise-run <prompt>.")
    return 0
if __name__=="__main__": sys.exit(main())
