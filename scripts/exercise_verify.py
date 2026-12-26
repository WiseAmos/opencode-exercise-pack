#!/usr/bin/env python3
"""Static verifier wrapper. Stdlib only; VM proof is separate evidence."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exercise_control import static_checks

def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    checks = static_checks(root)
    for c in checks:
        print(f"{c['status'].upper()}  {c['detail']}")
    failed = [c for c in checks if c["status"] == "fail"]
    print(f"\n{'ALL STATIC CHECKS PASS' if not failed else str(len(failed)) + ' FAILURE(S)'} — static only; VM telemetry/cleanup proof is separate evidence")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
