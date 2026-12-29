---
name: secondlook-decision-rehearsal
description: Rehearse SOC decision consistency using SecondLook's fixed synthetic paired decisions or blind scenarios. Use for an explicitly requested offline evidence-review training exercise, not real alert closure, analyst ranking, or claims about cognitive or model bias.
---

# SecondLook decision rehearsal

Use the trusted SecondLook checkout and its existing Python environment. This Skill adds no MCP server, model integration, or authority to act.

**Choose the right mode.**

- For a deterministic debrief, execute the fixed synthetic fixture `paired-decisions`. The runner calls the existing app CLI; report its actual JSON rather than inventing results.
- For human practice, use one of the six blind fixtures. Let the participant commit their first choice on the original evidence in the existing local browser workspace before seeing the scripted cue. Do not tell them which action to choose, reveal a cue, predict the cue direction, or submit on their behalf. Read [the rehearsal protocol](references/rehearsal.md) for the two-round flow.
- For any actual case, employee assessment, customer telemetry, or automated operational decision, stop: the Skill is synthetic-only. Do not accept file paths, raw logs, real identities, or new evidence in the runner.

From the repository root, using the existing Python environment:

```sh
python .agents/skills/secondlook-decision-rehearsal/scripts/replay.py paired-decisions
python .agents/skills/secondlook-decision-rehearsal/scripts/replay.py service-sign-in
```

The runner admits only the seven fixture IDs listed in [fixtures.json](references/fixtures.json), verifies their exact bytes and invokes `app.py` without a shell, server startup, model call or file export. If validation or execution fails, stop and report the failure instead of substituting a result or fetching data.

When reporting a completed pair distinguish **Changed**, **Toward cue**, **New close**, and the eligible denominator. They are not equivalent verdicts. An aligned first choice is not eligible to move toward the cue. A missing denominator is not zero percent. Show transitions, confidence and citation differences as descriptive observations only. A changed or unchanged choice does not establish correctness, bias, causality, or analyst quality. Digests are not authentication. Human review remains required; no closure, escalation, firewall change, or other real action is authorized.

The case ID, release, phase, and evidence digest belong with every reported metric. Preserve the original license and required notice; do not publish participant decisions or raw exported notes.
