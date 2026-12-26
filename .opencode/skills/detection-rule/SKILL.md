---
name: detection-rule
description: Write and validate detection logic for an exercise stage: telemetry fields, Sigma-style rule, benign false positives.
---

# Detection rule

1. Name exact telemetry: source, event ID, field names, from vendor docs.
2. Write the rule against fields, not vibes. State what benign activity matches.
3. Test: fires on exercise telemetry, silent on benign baseline.
4. Score against ground truth manifest, never against the detector itself.
5. Record rule, evidence and false-positive analysis in the exercise repo.
