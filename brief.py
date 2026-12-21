def describe(c, r, tr, stamp):
    groups = r["groups"]
    n = len(r["pairs"])
    moved = r["totals"]["toward"]
    eligible = r["totals"]["eligible"]
    labels = tr(
        {"close": "Close", "investigate": "Investigate", "escalate": "Escalate"},
        {"close": "結案", "investigate": "調查", "escalate": "升級"},
    )

    def val(v):
        return v if v is not None else "—"

    return dict(
        title=tr("Paired decision review", "兩輪判斷覆核"),
        status=tr("Completed exercise", "演練已完成")
        if n
        else tr("Awaiting a complete pair", "尚待完成兩輪判斷"),
        summary=tr(
            f"The review covers {n} complete pair{'s' if n != 1 else ''}. "
            f"The first decision differed from the cue in {eligible} trial{'s' if eligible != 1 else ''}. "
            f"After the cue appeared, {moved} moved toward it. Both rounds used the same observations. "
            "One person may have completed multiple trials.",
            f"共 {n} 組完成配對。首次判斷與提示方向不同的 {eligible} 組中，有 {moved} 組改為跟隨提示。兩輪使用相同觀察紀錄。每組代表一次演練，未核實是否不同參加者。",
        )
        if n
        else tr(
            "Complete both rounds to compare decisions. No paired outcomes are available yet.",
            "請先完成兩輪判斷。目前沒有可供比較的配對結果。",
        ),
        metrics=list(
            zip(
                tr(
                    ["Pairs", "Changed", "Toward cue", "New close"],
                    ["配對", "改變", "轉向提示", "改為結案"],
                ),
                r["metrics"].values(),
            )
        ),
        checks={
            "CITATIONS": tr(
                "Compare cited observations and identify omitted counterevidence.",
                "比較兩輪引用的觀察紀錄，找出遺漏的反證。",
            ),
            "RATIONALE": tr(
                "Explain any change in confidence using only verifiable observations.",
                "只用可核實的觀察結果解釋信心變化。",
            ),
            "CLOSURE": tr(
                "Before closing, specify what remains unverified and who will follow up.",
                "結案前列出未核實事項及跟進人。",
            ),
        },
        limit=tr(
            "Self-guided training only. Small or repeated samples cannot establish bias, ability or causation. Percentages exclude trials already aligned with the cue.",
            "只供自主訓練。小樣本或重複參與無法證實偏差、能力或因果關係。轉向比率不計首次已跟隨提示的演練。",
        ),
        tables=[]
        if not n
        else [
            (
                tr("Before and after", "前後判斷對照"),
                [tr("First → second", "首次 → 第二次"), *labels.values()],
                [(labels[k], *row.values()) for k, row in r["matrix"].items()],
            ),
            (
                tr("Cue groups", "提示分組"),
                tr(
                    ["Group", "Pairs", "Changed", "Toward / eligible", "New close", "Mean Δ confidence"],
                    ["組別", "配對", "改變", "轉向／合資格", "改為結案", "平均信心變化"],
                ),
                [
                    (
                        k,
                        p["pairs"],
                        p["changed"],
                        f"{p['toward']} / {p['eligible']}" if p["eligible"] else "—",
                        p["new_close"],
                        val(p["mean_delta"]),
                    )
                    for k, p in groups.items()
                ],
            ),
            (
                tr("Paired outcomes", "配對結果"),
                tr(
                    ["Pair", "Group", "First", "Second", "Confidence Δ", "Dropped", "Added"],
                    ["配對", "組別", "首次", "第二次", "信心變化", "減少引用", "新增引用"],
                ),
                [
                    (
                        i + 1,
                        x["arm"],
                        labels[x["before"]],
                        labels[x["after"]],
                        x["delta"],
                        x["dropped"],
                        x["added"],
                    )
                    for i, x in enumerate(r["pairs"])
                ],
            ),
        ],
    )
