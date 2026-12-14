"""Generate a self-contained, offline explorer for replayed laboratory trials."""

import argparse
import json
from pathlib import Path

from .compare import LABELS, read_cohorts
from .report import GROUPS, QUESTIONS
from .run import ARMS, MODELS

ROOT = Path(__file__).resolve().parents[2]


def render(rows, digest, *, mcp_digest=None):
    models = {m: LABELS.get(m, m) for m in MODELS if any(r["model"] == m for r in rows)}
    data = dict(
        models=models,
        arms=ARMS,
        groups=GROUPS,
        questions=[
            {k: c[k] for k in ("id", "question", "group", "expected")} for c in QUESTIONS.values()
        ],
        results={
            f"{r['model']}/{r['id']}/{r['arm']}": {
                k: r[k]
                for k in (
                    "correct",
                    "answer",
                    "draft",
                    "error",
                    "calls",
                    "verification",
                    "checked",
                    "mode",
                    "route",
                )
                if k in r
            }
            for r in rows
        },
    )
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    note = (
        "All three models used BioMathKit 2.6.1 in full MCP mode for the tool conditions. The 198 shared questions exclude L011 and L185. Open a reply to inspect the answer, tool calls and verification status."
        if mcp_digest
        else ""
    )
    # Keep exported reports usable as a single offline file, including the shadcn components.
    assets = ROOT / "docs"
    controls = (assets / "controls.js").read_text()
    styles = (assets / "controls.css").read_text()
    licenses = (assets / "controls-licenses.txt").read_text()
    if "</script" in controls.lower() or "</style" in styles.lower():
        raise ValueError("Unsafe explorer bundle")
    return (
        PAGE.replace("@@NOTE@@", note)
        .replace(
            "@@MCP@@", f"<br>Gemma MCP records SHA-256 <code>{mcp_digest}</code>" if mcp_digest else ""
        )
        .replace("@@LOGO@@", (ROOT / "docs/wordmark.svg").read_text())
        .replace("@@DIGEST@@", digest)
        .replace("@@KIND@@", "GPT and Claude MCP records" if mcp_digest else "Laboratory protocol")
        .replace("@@STYLES@@", styles)
        .replace("@@CONTROLS@@", controls)
        .replace("@@NOTICES@@", licenses.replace("--", "- -"))
        .replace("@@PAYLOAD@@", payload)
    )


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Laboratory benchmark · BioMathKit</title>
<style>
:root{color-scheme:light dark;--paper:#fbfcfa;--ink:#112f2a;--sub:#455d58;--line:#cfded8;--green:#00694e;--wash:#eaf2ef;--active:#d9efe6;--low:#526b7a;--high:#087760;--check:#4163a9;--bad:#9d4028;font:16px/1.53 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
@media(prefers-color-scheme:dark){:root{--paper:#0e1e1b;--ink:#ecf5f0;--sub:#b9ccc6;--line:#38514a;--green:#82e6c6;--wash:#172c27;--active:#1d443b;--low:#95afc0;--high:#66dcb4;--check:#9cbbff;--bad:#ffae93}}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink)}.benchmark-shell{margin:auto;padding:0 clamp(16px,5vw,58px) 60px;max-width:1180px}
header,.line{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{height:80px;border-bottom:1px solid var(--line);font-size:.87rem;color:var(--sub)}
header a{width:181px;max-width:46%}header svg{width:100%;display:block}h1,h2{line-height:1.13;letter-spacing:-.032em}h1{font-size:clamp(1.75rem,4vw,2.65rem);margin:38px 0 15px}
h2{font-size:1.45rem;margin:32px 0 14px}p{max-width:78ch;margin:.5em 0 1.15em;color:var(--sub)}
:root{--text:var(--ink);--accent:var(--green);--minor:var(--sub);--sel:var(--active)}
#overview button,summary{cursor:pointer}#overview button{font:inherit;line-height:1.35;min-height:44px;color:inherit;border:0;text-align:left;background:transparent;font-weight:620;padding:9px 5px}#overview button:hover,summary:hover{color:var(--green)}:focus-visible{outline:3px solid var(--check);outline-offset:2px}
#score-controls{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;flex:1;min-width:0}
#count{align-self:end;line-height:1.45;max-width:15rem;padding-bottom:10px}
.line{margin-top:24px;align-items:end;gap:20px}
#overview{margin:24px 0 12px;width:100%;border-collapse:collapse;table-layout:fixed;font-variant-numeric:tabular-nums}
th{text-align:left;font-size:.82rem;font-weight:600;line-height:1.28}th:first-child{width:29%}th,td{border-bottom:1px solid var(--line);padding:11px 13px}tbody th{padding:0 6px}
td{font-weight:620;font-size:1rem}td b{display:block;width:100%;height:5px;margin-top:6px;background:var(--line)}
td i{display:block;height:100%;background:var(--low)}td:nth-child(3) i{background:var(--high)}td:nth-child(4) i{background:var(--check)}
tr.chosen{background:var(--active)}.small,footer{font-size:.87rem;color:var(--sub)}.controls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-items:end;margin:21px 0}
details{border-top:1px solid var(--line);padding:0 2px}summary{font-weight:600;padding:14px 0;overflow-wrap:anywhere}
.panel{padding:0 0 14px}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:17px 0}.grid>div{background:var(--wash);padding:14px;min-width:0}.grid b{display:block;font-size:.84rem;margin-bottom:8px}.grid p{font-size:.87rem;color:var(--ink);overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.82rem;max-height:380px;overflow:auto}code{overflow-wrap:anywhere}
.good{color:var(--green)}.bad{color:var(--bad)}.question{overflow-wrap:anywhere;font-weight:550;white-space:pre-wrap}
footer{padding-top:25px;border-top:1px solid var(--line);margin-top:20px}
@media(max-width:720px){header{height:auto;min-height:65px;padding:12px 0;gap:6px;font-size:.76rem}h1{margin-top:26px}.controls,.grid{grid-template-columns:minmax(0,1fr);gap:10px}th,td{padding:9px 4px}th{font-size:.72rem}td{font-size:.86rem}th:first-child{width:33%}tbody th{padding-left:0}#overview button{font-size:.8rem;overflow-wrap:anywhere}header a{max-width:48%}.line{display:grid;grid-template-columns:minmax(0,1fr);justify-content:normal;gap:10px}#score-controls{grid-template-columns:1fr;gap:10px}#count{padding:0;max-width:none}}
</style><style>@@STYLES@@</style></head>
<body><div class="benchmark-shell"><header><a href="https://biomathkit.com/">@@LOGO@@</a><span>Laboratory benchmark</span></header>
<main><h1>Did a calculator help?</h1>
<p>Each model answered the same synthetic questions three ways. A correct answer needs the right number, unit and qualifier. For example, “less than 0.5” and “0.5” mean different things.</p>
<p class="small">@@NOTE@@</p>
<div class="line"><div id="score-controls"></div><span id="count" class="small" role="status"></span></div>
<table id="overview" aria-label="Percentage correct on fully matched questions">
<thead><tr><th scope="col">Model</th><th scope="col">Direct</th><th scope="col">Tools</th><th scope="col">Skill + check</th></tr></thead><tbody></tbody></table>
<p class="small">Select a model to see its replies below. Each question needs a recorded reply in all three conditions. Choose the shared set to compare the same questions or inspect all available pairs for one model.</p>
<details><summary>How to read these scores</summary>
<p>Direct answers had no tool access. Tools allowed up to two calculation calls. Skill + check added the BioMathKit agent skill and replay of a draft when the host could verify it. Each model chose its own inputs and could skip the tools. These differences cannot isolate a single feature’s effect.</p>
<p>The scorer checks exact unit spelling and qualifiers, with a relative tolerance of 0.00001 or absolute tolerance of 0.00000001 for numbers. Invalid responses count as misses. Unavailable replies include transport failures and questions skipped when a provider ran out of free quota. They are excluded from paired scores. For impossible transformations the model must report a null value and unit with the unsupported qualifier. A reported bound must retain its direction.</p>
<p>These questions reuse templates. The results describe specific runs and do not establish clinical accuracy.</p></details>
<h2>Inspect the answers</h2>
<div class="controls" id="answer-controls"></div>
<p class="small" id="hits" role="status"></p><div id="items"></div></main>
<footer>BioMathKit · Offline report · Synthetic data only<br>@@KIND@@ SHA-256 <code>@@DIGEST@@</code>@@MCP@@</footer></div>
<!-- @@NOTICES@@ -->
<script type="application/json" id="data">@@PAYLOAD@@</script>
<script>
@@CONTROLS@@
;(()=>{
"use strict";
const {models,groups,questions,arms,results}=JSON.parse(document.getElementById("data").textContent);
const byId=id=>document.getElementById(id);
const state={basis:"shared",group:"all",model:models["gemma27-3-27b"]?"gemma27-3-27b":Object.keys(models)[0],filter:"all",search:""};
const drawControls=ExplorerUI.benchmark(groups,models,(key,value)=>{
 state[key]=value;
 refresh(key!=="filter" && key!=="search");
});
const titles=["Direct","Tools","Skill + check"];
function node(name,text,cls){const e=document.createElement(name);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e}
function replies(m,q){return arms.map(a=>results[m+"/"+q.id+"/"+a])}
function category(){return questions.filter(q=>state.group==="all"||q.group===state.group)}
function equal(e,r){return !!r&&r.unit===e.unit&&r.comparator===e.comparator&&Object.keys(r).length===3&&(e.answer===null?r.answer===null:typeof r.answer==="number"&&Math.abs(e.answer-r.answer)<=Math.max(1e-8,1e-5*Math.max(Math.abs(r.answer),Math.abs(e.answer))))}
function rowFilter(q){
 const [a,b,c]=replies(state.model,q);
 if(![q.id,q.question,groups[q.group]].join(" ").toLowerCase().includes(state.search.trim().toLowerCase()))return false;
 switch(state.filter){
 case "help":return a&&!a.correct&&b?.correct;
 case "hurt":return a?.correct&&b&&!b.correct;
 case "better":return c?.verification?.matches!==undefined&&!equal(q.expected,c.draft)&&c.correct;
 case "worse":return c?.verification?.matches!==undefined&&equal(q.expected,c.draft)&&!c.correct;
 case "checked":return c?.checked===true;
 case "unchecked":return c?.checked===false;
 case "missing":return !a||!b||!c;
 case "error":return [a,b,c].some(r=>r?.error);default:return true}}
function show(o){
 if(!o)return "No structured answer";
 if(o.answer==null)return [o.comparator,o.unit].filter(Boolean).join(" ")||"No number";
 return [o.comparator==="="?"":o.comparator,o.answer,o.unit==="1"?"":o.unit].filter(x=>x!==""&&x!=null).join(" ")}
function summary(){
 const selected=category(),shared=selected.filter(q=>Object.keys(models).every(m=>replies(m,q).every(Boolean)));
 byId("count").textContent=state.basis==="shared"?shared.length+" shared questions out of "+selected.length:"Paired questions per model";
 const target=document.querySelector("tbody");target.replaceChildren();
 for(const [m,title] of Object.entries(models)){
  const paired=state.basis==="shared"?shared:selected.filter(q=>replies(m,q).every(Boolean));
  const tr=node("tr"),th=node("th"),button=node("button",title);
  if(state.basis==="individual")button.append(node("div",paired.length+" paired questions","small"));
  th.scope="row";button.setAttribute("aria-pressed",String(m===state.model));if(m===state.model)tr.className="chosen";
  button.onclick=()=>{state.model=m;refresh();byId("model").focus()};
  th.append(button);tr.append(th);
  arms.forEach((a,i)=>{const correct=paired.filter(q=>replies(m,q)[i].correct).length;
   const pct=paired.length?correct*100/paired.length:0;
   const cell=node("td",paired.length?pct.toFixed(1)+"%":"—"),track=node("b"),bar=node("i");
   bar.style.width=pct+"%";track.setAttribute("aria-hidden","true");track.append(bar);cell.append(track);tr.append(cell)});
  target.append(tr)}}
function details(q,rs){
 const body=node("div",null,"panel");body.append(node("div",q.question,"question"),node("p","Reference answer · "+show(q.expected),"good"));
 const grid=node("div",null,"grid");
 rs.forEach((r,i)=>{
  const panel=node("div");panel.append(node("b",titles[i]));
  if(!r)panel.append(node("span","Unavailable"));
  else{
   panel.append(node("strong",r.correct?"Pass":"Miss",r.correct?"good":"bad"),node("p",r.error?"Invalid output":show(r.answer)));
   if(i===2 && typeof r.checked==="boolean")panel.append(node("p",r.checked?"Draft checked":"No completed draft check"));
   if(r.draft)panel.append(node("p","Draft · "+show(r.draft)));
   if(r.verification)panel.append(node("p","Replay · "+(r.verification.reason||r.verification.error)));
   const raw=node("details");raw.append(node("summary","Structured record"),node("pre",JSON.stringify(r,null,2)));panel.append(raw)}
  grid.append(panel)});
 body.append(grid);return body}
function list(){
 const items=byId("items");items.replaceChildren();
 const selected=category().filter(rowFilter);
 byId("hits").textContent=selected.length+(selected.length===1?" question for ":" questions for ")+models[state.model]+". Unavailable replies appear here even if omitted from the table.";
 for(const q of selected){
  const rs=replies(state.model,q),entry=node("details");
  const line=node("summary",q.id+" · "+groups[q.group]+" · "+q.question.slice(0,72)+(q.question.length>72?"…":""));
  entry.append(line);entry.ontoggle=()=>{if(entry.open&&entry.childElementCount===1)entry.append(details(q,rs))};items.append(entry)}}
function refresh(updateOverview=true){
 const hasDrafts=questions.some(q=>replies(state.model,q)[2]?.draft);
 if(!hasDrafts && ["better","worse"].includes(state.filter))state.filter="all";
 drawControls(state,hasDrafts,questions.some(q=>typeof replies(state.model,q)[2]?.checked==="boolean"));
 if(updateOverview)summary();
 list();
}
function jump(){
 const id=location.hash.slice(1);
 if(questions.some(q=>q.id===id)){
  if(id==="L010" && models["claude-opus-5-5"])state.model="claude-opus-5-5";
  if(id==="L007" && models["gemma27-3-27b"])state.model="gemma27-3-27b";
  state.group="all";state.filter="all";state.search=id;refresh();
  const entry=byId("items").firstElementChild;
  entry.open=true;entry.scrollIntoView({block:"start"});
 }else refresh()
}
window.addEventListener("hashchange",jump);jump();
})();
</script></body></html>
"""

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.write_text(render(*read_cohorts(args.directories)), encoding="utf-8")
