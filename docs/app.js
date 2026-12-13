"use strict";
const $ = selector => document.querySelector(selector);
const methods = catalog.methods;
const pretty = data => JSON.stringify(data, null, 2);
const title = slug => slug.split("-").map((word,i) =>
  ["bmi","ada","kdm","qtc","homa1","cvd","quicki","tdee","findrisc","who"].includes(word)
    ? word.toUpperCase() : i ? word : word[0].toUpperCase()+word.slice(1)
).join(" ");
const illustrations = {
  "lipid-panel": {
    asset:"ldl", alt:"Friedewald 150.00, Sampson–NIH 154.18 and Martin–Hopkins 163.85 mg/dL.",
    caption:"Choose an equation to see how the LDL estimate changes with identical measurements.",
    read:r=>r.equation ? `Estimated LDL   ${r.ldl_mg_dl.toFixed(2)} mg/dL` : `Non-HDL   ${r.non_hdl_mg_dl} mg/dL · LDL unspecified`
  },
  "meal-nutrients": {
    asset:"meal", alt:"A blank fiber field leaves the total unknown. Zero gives 6 g and 2 g gives 8 g.",
    caption:"One portion supplies 6 g of fiber. Switch the second label between missing, zero and 2 g.",
    read:r=>`${r.amounts.energy_kcal} kcal · ${r.known.fiber_g} g known fiber · ${r.amounts.fiber_g === null ? "Total unknown" : r.amounts.fiber_g + " g total"}`
  },
  "sleep-variability": {
    asset:"sleep", alt:"At 23:50 and 00:10 linear clock-time SD is 710 minutes. Circular SD is about 10 minutes.",
    caption:"The clock wraps at midnight. Two nights illustrate the arithmetic of clock times.",
    read:r=>`Circular bedtime SD   ${(60*r.onset_sd_hours).toFixed(1)} min · Mean interval   ${r.mean_hours} h`
  }
};
let language = "python";
const compact = matchMedia("(max-width: 767px)");
function browse(open){
  $("#index").hidden=compact.matches && !open;
  $("#browse").hidden=!compact.matches;
  $("#browse").setAttribute("aria-expanded",String(!$("#index").hidden));
  $("#browse").textContent=open?"Hide calculator list":"Show calculator list";
}
compact.addEventListener("change",()=>browse(false));
$("#browse").onclick=()=>browse($("#index").hidden);
for (const name of [...new Set(methods.map(m=>m.category))].sort()) {
  $("#category").add(new Option(title(name),name));
}
function selected() {
  return methods.find(m=>m.id===location.hash.slice(1)) || methods.find(m=>m.id==="lipid-panel");
}
function filter() {
  const cat=$("#category").value, query=$("#query").value.trim().toLowerCase();
  const matches=methods.filter(m=>(!cat||cat===m.category)&&[title(m.id),m.id,m.method,m.category,...m.references,...m.scenarios.map(s=>s.label)].join(" ").toLowerCase().includes(query));
  $("#count").textContent=matches.length+" / "+methods.length;
  $("#index").replaceChildren(...matches.map(m=>{
    const a=document.createElement("a");
    a.href="#"+m.id;a.textContent=title(m.id);
    if(m.id===selected().id)a.setAttribute("aria-current","page");
    return a;
  }));
  if(!matches.length){
    const reset=document.createElement("button");
    reset.textContent="Clear filters";
    reset.onclick=()=>{$("#query").value=$("#category").value="";filter();$("#query").focus()};
    $("#index").append("No matching calculators. ",reset);
  }
}
function sample(){
  const m=selected();
  const example=m.scenarios[Number($("#scenario").value)];
  $("#example").textContent=example.examples[language];
  $("#output").textContent=pretty(example.response);
  for(const lang of ["curl","json","python"])$("#"+lang).setAttribute("aria-pressed",String(lang===language));
  const required=Object.keys(example.response.evidence.datasets).filter(k=>catalog.optional.includes(k));
  const note=$("#requires");
  note.replaceChildren();
  note.hidden=!required.length && m.category!=="optimization";
  if(required.length){
    const link=document.createElement("a");
    link.href="methods."+(document.body.dataset.pages ? "html" : "md")+"#optional-reference-files";
    link.textContent="Set up reference files";
    note.append("This example needs "+required.join(", ")+". ",link);
  } else if(m.category==="optimization"){
    const code=document.createElement("code");
    code.textContent='python -m pip install "biomathkit[optimization]"';
    note.append("Install the optional solver with ",code);
  }
  const guide=illustrations[m.id];
  $("#reading").hidden=!guide;
  $("#reading").textContent=guide ? guide.read(example.response.result) : "";
}
function display(){
  const m=selected();
  filter();
  for(const link of document.querySelectorAll('#tour a[href^="#"]')){
    if(link.hash==="#"+m.id)link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  }
  $("#eyebrow").textContent=title(m.category)+"   /   "+m.method+"   /   rev. "+m.method_version;
  $("h1").textContent=title(m.id);
  document.title=title(m.id)+" · BioMathKit";
  $("#path code").textContent="/v2/calculate/"+m.id;
  const guide=illustrations[m.id];
  $("#chart").hidden=!guide;
  if(guide){
    $("#graphic").src="brand/example-"+guide.asset+".svg";
    $("#graphic").alt=guide.alt;
    $("#full-chart").href=$("#graphic").src;
    $("#caption").textContent=guide.caption;
  }
  for(const [sel,key] of [["#formula","formula"],["#limit","limitations"],["#conditions","conditions"]])$(sel).textContent=m[key];
  const extension = document.body.dataset.pages ? "html" : "md";
  $("#manual").href="api/"+m.category+"."+extension+"#"+m.id;
  const picker=$("#scenario");
  picker.hidden=m.scenarios.length<2;
  picker.replaceChildren(...m.scenarios.map((scenario,i)=>new Option(scenario.label,String(i))));
  picker.value="0";
  sample();
  const levels=Object.values(catalog.activity).find(item=>item.calculator===m.id);
  $("#pal").hidden=!levels;
  $("#pal pre").textContent=levels ? pretty(levels) : "";
  $("#input").textContent=pretty(m.requestSchema);
  $("#schema").textContent=pretty(m.responseSchema);
  $("#version").textContent="BioMathKit "+catalog.version;
  $("#release").textContent="v"+catalog.version;
  $("#references").replaceChildren(...m.references.map(key=>{
    const li=document.createElement("li"), url=catalog.sources[key];
    if(url.startsWith("https://")){
      const a=document.createElement("a");a.href=url;a.target="_blank";a.rel="noopener noreferrer";a.textContent=key+" · "+new URL(url).hostname;li.append(a);
    }else li.textContent=url;
    return li;
  }));
}
$("#scenario").onchange=sample;
$("#query").oninput=$("#category").onchange=()=>{browse(true);filter()};
$("#query").onkeydown=e=>{
  if(e.key==="Enter")$("#index a")?.click();
  if(e.key==="Escape")browse(false);
};
function navigate(){
  browse(false);
  display();
  $("#method").focus({preventScroll:true});
  const top=$("#method").getBoundingClientRect().top;
  if(top<0 || top>window.innerHeight/2)$("#method").scrollIntoView();
}
$("#tour").onclick=e=>{
  if(e.target.matches('a[href^="#"]')){
    $("#query").value=$("#category").value="";
    filter();
  }
};
document.addEventListener("click", e=>{
  if(e.target.matches('a[href^="#"]') && e.target.hash===location.hash && e.target.closest("#tour,#index"))navigate();
});
window.onhashchange=navigate;
for(const lang of ["curl","json","python"])$("#"+lang).onclick=()=>{language=lang;sample()};
$("#copy").onclick=async()=>{
  try{await navigator.clipboard.writeText($("#example").textContent);$("#copy").textContent="Copied"}
  catch{const range=document.createRange();range.selectNodeContents($("#example"));window.getSelection().removeAllRanges();window.getSelection().addRange(range);$("#copy").textContent="Selected"}
  setTimeout(()=>$("#copy").textContent="Copy",1600)
};
browse(false);
display();
