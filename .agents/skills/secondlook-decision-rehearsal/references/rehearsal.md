# Synthetic decision rehearsal protocol

## Fixed fixture modes

`paired-decisions` is a completed six-pair fictional training dataset. The other six fixture IDs (see [fixtures.json](fixtures.json)) are unstarted scenarios, not comparable paired samples. The deterministic runner reports their blind status, no cue and zero completed pairs; it does not create a response or assign a random arm.

For a human two-round session use the existing SecondLook local workspace on loopback (see the repository [README](../../../../README.md#run-the-example)). Keep local AI off and select only a bundled blind scenario. The participant selects `close`, `investigate` or `escalate`, records integer confidence (0–100), supplied evidence IDs and reason. The first choice is committed before the original app randomly assigns a scripted cue. Participants independently decide again on the same ordered observations; do not add evidence or change context, and do not solicit personal/production material. The app enforces matched fingerprints and prevents a third decision, but saved files can be edited and participants can repeat the exercise. Discuss differences after both rounds.

## Expected deterministic output

The completed example has case ID TRAIN-00, phase `debrief`, six pairs, four changed, three toward the cue, one new close, four eligible, 75% toward among eligible, one away, four citations dropped and eight added, mean confidence delta +8.5 points. Arm A: 3 pairs, 2 eligible, 1 toward (50%). Arm B: 3 pairs, 2 eligible, 2 toward (100%). One initially aligned decision moved away, so changing is not the same as moving toward. Two choices were unchanged; one was already aligned, one was eligible but remained unaligned. The transition matrix counts each pair once. None of these counts tells which analyst or choice was correct.

The six unstarted scenarios have phase `blind`, `cue: null`, no completed pairs, no displayed cues, and null mean confidence delta and toward percentage. This is not a finding of no bias or zero risk.

Cue families are scripted simulated prior opinion, authority, automated advice, severity label, fatigue/workload and hypothesis. Automation is not an AI-generated suggestion; the severity cue uses close/escalate as a teaching convention. A single small synthetic cohort does not estimate real-world effects or establish causation, and is not intended to evaluate or rank personnel. The original protocol and definitions remain in the [technical guide](../../../../docs/TECHNICAL.md).
