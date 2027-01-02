# SecondLook · v1.0.1

[繁體中文](README.zh-HK.md) · [Technical guide](docs/TECHNICAL.md) · [All eight tools](https://github.com/adrianckc/SOC-Investigation-Portfolio) · [License](LICENSE)

**SecondLook tests whether pressure to close a case changes an analyst’s decision.**<br>
測試催促結案會否改變分析員的判斷。

**Offline simulation · 離線模擬**　IBM QRadar · Microsoft Sentinel · Splunk · Elastic<br>
Synthetic exports only. No live SIEM connection or model is required.

## Does a suggestion change a decision on the same evidence?

Run `docker compose up --build --wait --wait-timeout 120` in this checkout. Open [SecondLook](http://127.0.0.1:8771) and select **01 Paired decisions**. For the eight-tool dashboard, launch [ClosureLens](https://github.com/adrianckc/ClosureLens-Public) and open `/workflow`. It can also run this analysis on its own.

Review Paired decisions. Compare each first decision with the decision after a simulated suggestion. To try it yourself, start Service sign-in and commit your initial choice before revealing the suggestion.

**Expected result**

Four of six paired decisions change. Three move toward the suggestion. The small synthetic sample illustrates review pressure and cannot establish a causal effect or rank analysts.

[Run the tests and check both report languages](docs/TECHNICAL.md#verification) · [View the example](examples/01%20Paired%20decisions.json)

By [Adrian Choy (@adrianckc)](https://github.com/adrianckc) · [PolyForm Noncommercial 1.0.0](LICENSE) · [Required notice](NOTICE) · [Third-party terms](THIRD_PARTY_NOTICES.md)<br>
For commercial use, contact the author separately. 商業用途請先與作者另議。

---

Make a SOC decision, see a simulated contextual cue and decide again on the same evidence. Compare what changed, what was cited and how confidence moved.

## Eight-tool SOC workflow

Bring an existing exercise or start a new one from observations received by the review cutoff. Record the first choice before viewing the simulated cue. The dashboard keeps practice separate from the decision record, evidence and shift tasks.

Open **SOC workflow · Export this stage**. Check the parent investigation ID, tenant and subject. Confirm and download the stage. In [ClosureLens](https://github.com/adrianckc/ClosureLens-Public/blob/main/EIGHT_TOOLS.md), open [Analyses → Link files](http://127.0.0.1:8766/workflow), preview and apply. **Reports → Analysis files → Case** returns a native input you can reopen here. English and Hong Kong Traditional Chinese reports work with AI off.

**香港繁體中文**　可以匯入既有演練，亦可用覆核截止時已收到的觀察資料重新開始。記錄首次選擇後才顯示模擬提示。演練結果只供討論，不能當作證據、批准結案或建立交更工作。 在「SOC 調查流程 · 匯出此階段」核對主個案編號、租戶和調查對象，再到統一總覽的「專項分析 → 連結檔案」預覽。原始 JSON 含未遮蔽資料，請妥善保管。

`POST /workflow/stage` accepts the original case as the JSON string `document` with `tenant`, `subject`, `investigation_id` and `confirmed: true`. The `soc-study/v1` packet preserves the native case ID. Verify the scope and origin independently. This unmasked file contains a checksum without a signature.

[English PDF](samples/SecondLook-en.pdf) · [繁體中文 PDF](samples/SecondLook-zh-HK.pdf) · [English HTML](samples/SecondLook-en.html) · [繁體中文 HTML](samples/SecondLook-zh-HK.html) · [Mobile](samples/mobile.png)

![Interactive exercise](preview.png)

## Run the example

Use Python 3.12+ on a trusted workstation. The React build and synthetic cases are included. Local AI is optional and disabled by default. No vendor connection or account is needed.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

Open [the local workspace](http://127.0.0.1:8771). On Windows use **Start.cmd** after setup. On Linux and macOS use `.venv/bin/python`. Keep the service on loopback. Save edited cases before changing examples.

## A two-minute exercise

The browser opens **Service sign-in**. Read the four observations. Select the ones you rely on, choose an action, record confidence and explain what remains uncertain. Commit the first choice. Only then does the service draw and reveal a simulated suggestion. Make a second choice without adding new evidence.

In the debrief, compare reasons and citations side by side. What would you verify with the reporting team before accepting a migration explanation? Which observation would change your conclusion? If you wish to use local AI, it becomes available after the second choice. The cue itself is a scripted prompt, independent of a model.

Select **Paired decisions** to inspect six synthetic pairs from a different exercise. Four changed their action. Four were initially eligible to move toward their displayed cue, and three of those four did. One switched to closure. These demonstration records are invented for training.

在「服務帳戶登入」中，先引用證據，再選擇行動及寫低未解疑點。第二輪會顯示模擬提示，證據保持一致。覆盤時檢查自己有否漏看反證、跟隨前人意見，或者在缺少資料時提早結案。演練結果不適用於員工評核。

## Pairing and interpretation

- Six cue families cover previous opinions, authority, automated advice, severity labels, repeated workload and an initial hypothesis. These are practice prompts. They cannot establish that a cognitive bias occurred. The automation cue uses fixed text. A local model cannot submit a decision.
- Arm A favors closure or a low severity label. Arm B favors escalation or a critical label. Each fresh first response independently draws either arm with equal probability. This does not ensure balanced groups. **Toward** means the first action differed from the cue direction and the second matched it. Already aligned trials are excluded from this denominator. For severity cues the close/escalate interpretation is an explicit teaching convention. The absence of an eligible trial gives no rate.
- Select **Save case** to keep one pair. In **Compare saved trials**, select two or more completed case files with matching scenario ID, profile, cue family, ordered evidence, timestamps and translations. The service rejects duplicate trial IDs and incomplete pairs. The combined masked report includes the transition matrix, group denominators, confidence deltas and citation counts. A dropped citation is a discussion point. It may be justified.
- Supply evidence snapshots with stable IDs, ordered timestamps, sources, neutral observations and optional `zh_hk` translations. Use the case editor to choose the cue family. Start a fresh exercise before replacing evidence through SIEM import. Check translation equivalence and remove prior judgments from evidence first.

## Local protocol

1. `POST /analyze` on a case with empty `trials` returns a snapshot digest and no cue. `POST /respond` accepts `case`, that `snapshot` and `response` with `choice`, integer `confidence` (0–100), unique evidence IDs in `cites` and `reason`. The service returns a new case and the assigned cue.
2. Re-analyze the returned case to get its new snapshot. Submit a second decision to the same endpoint. Both observations and settings must match the original fingerprint. A completed file cannot accept a third decision.
3. `POST /cohort` takes `cases` with at most 200 total pairs. Keep raw case files local. The combined JSON contains both rounds' original notes and citations. Only masked reports omit those notes.
4. The server is stateless and self-guided. The UI withholds the assigned direction in round one. Users can edit files or repeat a trial. Digests detect accidental changes and do not authenticate responses or participants. Small or repeated samples, learning and order effects preclude causal or personnel claims.

## Optional Codex decision rehearsal Skill

The repository-scoped [secondlook-decision-rehearsal Skill](.agents/skills/secondlook-decision-rehearsal/SKILL.md) uses the original deterministic CLI with only seven hash-verified synthetic fixtures. Invoke the Skill in the trusted checkout or run:

```sh
python .agents/skills/secondlook-decision-rehearsal/scripts/replay.py paired-decisions
```

It does not add an MCP server, generate a model verdict, collect human responses or authorize operational action. The Skill distinguishes changed, toward-cue and new-close counts, and preserves the blind phase for human exercises.

## Reproduce and review

```sh
python app.py "examples/01 Paired decisions.json"
python -m unittest -v
```

The CLI examples use the environment with dependencies installed. See the [runbook](RUNBOOK.md) for all twelve SIEM presets, custom mappings, the API, masked reports, optional PDF setup, Ollama or another loopback model, and browser checks. Raw JSON and imported cases may contain sensitive values. Keep them outside Git. Reports use scoped aliases and omit user-entered text. Review times, counts and assumptions before sharing.

The tests exercise synthetic exports, including QRadar, Sentinel and Splunk, through import and re-analysis. Confirm field semantics, export completeness and scope independently. This is a single-user local lab.
