# Exercise spec — <name>

Optional: the default `run` agent can fill this in from your prompt. If you edit it yourself, then type `continue` or `/exercise-run`. Do not tell Build to implement before Gate 1.
Keep it to one page. The agent codes; you decide.

## Objective
- Technique(s) being tested (MITRE ATT&CK IDs):
- What the operator must detect / do:
- Sector dressing (finance / energy / healthcare / generic):
- Difficulty and expected duration:

## Scope and authorisation
- Allowlisted hosts / accounts / network ranges:
- Explicitly out of scope:
- Data classification of anything used in the exercise:
- Approvals needed before live run:

## Stage graph
1. Recon marker:
2. Initial-access marker:
3. Persistence / execution marker:
4. C2-canary / objective marker:
- Noise budget (how loud may the exercise be?):
- What varies between runs (held-out variant axes):

## Benign markers
- Marker per stage (what observable signal is simulated):
- What must NOT be built (real behaviour this replaces):

## Telemetry and detection
- Log sources available to operators (Sysmon, EDR, network, app):
- Expected detection point per stage:
- Benign activity that must not false-positive:

## Scoring
- Points per stage detected / contained / reported:
- Time bonuses or penalties:
- Blind scoring: what the scorer sees, what it must not see:
- Pass mark and what failure looks like:

## Reset and cleanup
- Setup command:
- Reset command:
- Cleanup verification (how we prove nothing is left behind):

## Research questions for the agent
- What must be verified online before building (mechanism, telemetry fields,
  tool presence, detection prior art)?
- Sources to start from (ATT&CK page, vendor doc, incident report):
- Assumptions that would kill the exercise if wrong:

## Deliverables
- [ ] RESEARCH.md (claims, sources, verified/inferred/unproven)
- [ ] Exercise code
- [ ] Detection rules
- [ ] Scoring script
- [ ] Tests (clean start, telemetry, score, false positives, reset)
- [ ] Instructor guide (setup, run, debrief, common operator mistakes)
- [ ] Held-out variant(s)
