---
name: vm-verify
description: Verify an exercise on a snapshot VM: clean setup, telemetry in actual logs, scoring, reset and cleanup proof, or label UNPROVEN.
---

# VM verify

1. Clean snapshot -> one-command setup.
2. Every stage's telemetry checked in actual logs (event IDs + fields), not assumed.
3. Detection fires on exercise, not on benign baseline.
4. Scoring matches ground truth: perfect, partial, no-detection runs.
5. Reset removes everything; cleanup check proves it. Second setup identical.
6. Cannot run the VM? Label UNPROVEN and give exact commands. Plausible code is not proof.
