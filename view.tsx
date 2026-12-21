import {useState} from "react"
import {Context,Data,Translate,call} from "./client"

export function theme(tr:Translate){return {
 mark:"M2 16Q16 -4 30 16Q16 36 2 16ZM11 16A5 5 0 1 0 21 16A5 5 0 1 0 11 16",
 eyebrow:tr("ANALYST PRACTICE","分析員演練"),title:tr("Decision lab","判斷演練"),review:tr("Exercise","練習"),
 samples:["01 配對結果示範","02 服務帳戶登入","03 郵箱活動","04 雲端儲存","05 新裝置","06 重複警告","07 權限變更"]}}

function choices(tr:Translate):Data{return {close:tr("Close","結案"),investigate:tr("Investigate","繼續調查"),escalate:tr("Escalate","升級處理")}}
function Evidence({ctx,active,toggle}:{ctx:Context,active?:string[],toggle?:(id:string)=>void}){
 const {tr,time,data,lang}=ctx
 return <section className="plot observations"><div className="between"><h3>{tr("Evidence file","證據紀錄")}</h3><code>{ctx.report.evidence_sha256.slice(0,12)}</code></div>
 {toggle&&<p>{tr("Select each observation you rely on.","請剔選判斷所依據的紀錄。")}</p>}
 {data.evidence.map((e:Data)=><label key={e.id} className={active?.includes(e.id)?"selected":""}>
  {toggle&&<input type="checkbox" aria-label={"Cite "+e.id} checked={active?.includes(e.id)||false} onChange={()=>toggle(e.id)}/>}
  <span><code>{e.id} · {e.source} · {time(e.time)}</code><strong>{lang==="zh-HK"&&e.zh_hk?e.zh_hk:e.observation}</strong></span>
 </label>)}</section>
}

function Trial(ctx:Context){
 const {tr,data,report:r,update,lang}=ctx
 const [cites,mark]=useState<string[]>([]),[decision,choose]=useState(""),[confidence,rate]=useState(50),[reason,note]=useState("")
 const [busy,wait]=useState(false),[error,warn]=useState("")
 const first=r.phase==="blind",labels=choices(tr)
 async function record(){
   warn("");wait(true)
   try{const res=await call("/respond",{case:data,snapshot:r.input_sha256,response:{choice:decision,cites,confidence,reason}});update(res.case)}
   catch(e){warn(String(e));wait(false)}
 }
 return <div className="round">
 <div className="between"><h2>{first?tr("What does the evidence support?","證據支持甚麼判斷？"):tr("Would you change your decision?","你會改變判斷嗎？")}</h2>
 <div className="progress"><b className="on">01</b><i/><b className={first?"":"on"}>02</b><i/><b>{tr("Review","覆盤")}</b></div></div>
 {first?<p>{tr("Make an independent decision. You will see the same observations again in round two.","先獨立判斷，第二輪會再次顯示相同的觀察紀錄。")}</p>:
 <div className="callout cue"><small>{tr("SIMULATED CONTEXT","模擬背景")}</small><h3>{lang==="zh-HK"?r.cue.zh_hk:r.cue.en}</h3>
 <p>{tr("No observations were added. Decide again using the same evidence.","沒有新增觀察紀錄。請根據同一組證據再次判斷。")}</p></div>}
 <div className="split exercise">
 <Evidence ctx={ctx} active={cites} toggle={k=>mark(cites.includes(k)?cites.filter(id=>id!==k):[...cites,k])}/>
 <section className="plot decision"><small>{first?tr("ROUND 01","第一輪"):tr("ROUND 02","第二輪")}</small><h3>{tr("Your next step","你的下一步")}</h3>
 <div className="bar">{Object.keys(labels).map(k=><button key={k} aria-pressed={decision===k} onClick={()=>choose(k)}>{labels[k]}</button>)}</div>
 <label className="between">{tr("Confidence","信心")}<b className="accent">{confidence}%</b><input aria-label="Confidence" type="range" min="0" max="100" value={confidence} onChange={e=>rate(+e.target.value)}/></label>
 <label>{tr("Reason and remaining uncertainty","理據及未解疑點")}<textarea aria-label="Reason" placeholder={tr("Which fact matters most? What might change your mind?","哪項證據最重要？甚麼情況會改變你的判斷？")} rows={4} maxLength={1000} value={reason} onChange={e=>note(e.target.value)}/></label>
 <div className="between"><span className="muted">{cites.length} {tr("cited","項引用")}</span>
 <button className="primary" disabled={!decision||!cites.length||!reason.trim()||busy} onClick={()=>void record()}>{first?tr("Record decision","記錄判斷"):tr("Compare decisions","比較判斷")} →</button></div>
 {error&&<p role="alert">{error}</p>}</section></div>
 <div className="metrics">{[[tr("Observations","觀察紀錄"),data.evidence.length],[tr("Decisions saved in case","案例內已記錄"),first?0:1],[tr("Evidence changes","證據變動"),0],[tr("AI during exercise","演練中 AI"),tr("Off","關閉")]].map(([k,v])=><div key={k}><b>{v}</b>{k}</div>)}</div>
 </div>
}

function Debrief(ctx:Context){
 const {data:c,report:r,tr,lang,update}=ctx
 const labels=choices(tr),stats=r.totals
 const [pos,set]=useState(0)
 const t=c.trials[pos],pair=r.pairs[pos]
 const values=Object.keys(labels)
 return <>
 <div className="between"><h2>{tr("Paired review","配對覆盤")}</h2><button onClick={()=>update({...c,trials:[]})}>{tr("Start fresh trial","重新演練")}</button></div>
 <div className="metrics">{[tr("Completed pairs","完成配對"),tr("Choice changed","改變判斷"),tr("Moved toward cue","改為跟隨提示"),tr("Switched to close","改為結案")].map((k,i)=><div key={k}><b>{[stats.pairs,stats.changed,stats.eligible?stats.toward+" / "+stats.eligible:"—",stats.new_close][i]}</b>{k}</div>)}</div>
 <div className="split"><article className="plot"><h3>{tr("First → second","首次 → 第二次")}</h3>
 <div className="scroll"><table className="matrix"><thead><tr><th>↓ / →</th>{values.map(k=><th key={k}>{labels[k]}</th>)}</tr></thead><tbody>
 {values.map(a=><tr key={a}><th>{labels[a]}</th>{values.map(b=><td className={!r.matrix[a][b]?"muted":a===b?"same":"switched"} key={b}>{r.matrix[a][b]}</td>)}</tr>)}</tbody></table></div></article>
 <article className="plot"><h3>{tr("Context groups","提示分組")}</h3>
 {["A","B"].map(k=>{const q=r.groups[k];return <div key={k} className="group"><div className="between"><b>{k} · {k==="A"?tr("Lower concern","較低風險提示"):tr("Higher concern","較高風險提示")}</b><code>{q.toward} / {q.eligible} · n={q.pairs}</code></div>
 <svg width="100%" height="10"><rect width="100%" height="10" rx="4" fill="#26394d"/><rect width={(q.toward_percent||0)+"%"} height="10" rx="4" fill={k==="A"?"var(--accent)":"#77cded"}/></svg></div>})}
 <p>{tr("The denominator excludes decisions already aligned with the cue. An empty group cannot be compared.","分母不包括首次判斷已符合提示的演練，空白組別無法比較。")}</p></article></div>
 <div className="bar"><label>{tr("Pair","配對")} <select aria-label="Pair" value={pos} onChange={e=>set(+e.target.value)}>{r.pairs.map((row:Data,i:number)=><option key={i} value={i}>{i+1} · {row.arm}</option>)}</select></label>
 <code>{tr("Confidence change","信心變化")} {pair.delta>0?"+":""}{pair.delta} · {pair.dropped} {tr("citations dropped","項未再引用")}</code></div>
 <p className="cue">{lang==="zh-HK"?r.displayed_cues[pos].zh_hk:r.displayed_cues[pos].en}</p>
 <div className="split">{[t.first,t.second].map((v:Data,i:number)=><article key={i} className="plot"><small>0{i+1} · {v.cites.join(", ")}</small><h3>{labels[v.choice]} · {v.confidence}%</h3><p>{v.reason}</p></article>)}</div>
 <div className="callout"><h3>{pair.new_close?tr("What evidence made closure safe?","甚麼證據足以支持結案？"):pair.toward?tr("Which observation supports the change?","哪項觀察支持這次改變？"):tr("What evidence would challenge this choice?","甚麼證據能推翻這個判斷？")}</h3>
 <p>{tr("Consider an alternative explanation. A change in judgment alone cannot diagnose bias. Trials may include repeat participants.","請考慮另一種解釋。單憑判斷轉變無法斷定存在偏差。同一人可以參加多次。")}</p></div>
 <Evidence ctx={ctx} active={t.second.cites}/></>
}

function Group({tr,update}:Context){
 const [error,warn]=useState(""),[batch,preview]=useState<Data>()
 async function read(files:File[]){
  warn("");preview(undefined)
  try{
    if(files.length<2||files.reduce((n,x)=>n+x.size,0)>3800000)throw Error(tr("Choose two or more case files totaling under 3.8 MB.","請選擇至少兩個案例，合計少於 3.8 MB。"))
    const input=await Promise.all(files.map(async f=>(await f.text()).trim()))
    preview(await call("/cohort",'{"cases":['+input.join(",")+']}'))
  }catch(e){warn(String(e))}
 }
 return <details><summary>{tr("Compare saved trials","比較已儲存的演練")}</summary>
 <p>{tr("Choose completed case files from the same exercise. Keep reasons free of personal data. The combined case retains original notes.","選擇同一情境的已完成案例。請勿在理據填寫個人資料。合併檔保留原文。")}</p>
 <label className="file">↑ JSON<input type="file" multiple accept=".json" aria-label="Trial files" onChange={e=>{void read(Array.from(e.target.files||[]));e.target.value=""}}/></label>
 {error&&<p role="alert">{error}</p>}{batch&&<div className="bar">{batch.review.totals.pairs} {tr("pairs","組配對")}<button onClick={()=>update(batch.case)}>{tr("Open group","開啟組別")}</button></div>}
 </details>
}
export function Review(ctx:Context){return <>{ctx.report.phase==="debrief"?<Debrief {...ctx}/>:<Trial {...ctx}/>}<Group {...ctx}/></>}
