"use strict";
const $ = selector => document.querySelector(selector);
const methods = catalog.methods;
const pretty = data => JSON.stringify(data, null, 2);
const title = slug => slug.split("-").map(word => ["bmi","ada","kdm","qtc","homa1","cvd","quicki","tdee"].includes(word) ? word.toUpperCase() : word[0].toUpperCase()+word.slice(1)).join(" ");
let language = "curl";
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
  if(!matches.length)$("#index").textContent="No matching methods. Try another term or category.";
}
function display(){
  const m=selected();
  filter();
  $("#eyebrow").textContent=m.category+" / "+m.method+" / "+m.method_version;
  $("h1").textContent=title(m.id);
  document.title=title(m.id)+" · BioMathKit";
  $("#path code").textContent="/v2/calculate/"+m.id;
  for(const [sel,key] of [["#formula","formula"],["#limit","limitations"]])$(sel).textContent=m[key];
  $("#conditions").textContent=m.conditions;
  const extension = document.body.dataset.pages ? "html" : "md";
  $("#manual").href="api/"+m.category+"."+extension+"#"+m.id;
  const picker=$("#scenario");
  if(picker.dataset.method!==m.id){
    picker.dataset.method=m.id;
    picker.hidden=m.scenarios.length<2;
    picker.replaceChildren(...m.scenarios.map((scenario,i)=>new Option(scenario.label,String(i))));
    picker.value="0";
  }
  const example=m.scenarios[Number(picker.value)];
  $("#example").textContent=example.examples[language];
  $("#output").textContent=pretty(example.response);
  const levels=Object.values(catalog.activity).find(item=>item.calculator===m.id);
  $("#pal").hidden=!levels;
  $("#pal pre").textContent=levels ? pretty(levels) : "";
  $("#input").textContent=pretty(m.requestSchema);
  $("#schema").textContent=pretty(m.responseSchema);
  $("#version").textContent="BioMathKit "+catalog.version;
  for(const lang of ["curl","json","python"])$("#"+lang).setAttribute("aria-pressed",lang===language);
  $("#references").replaceChildren(...m.references.map(key=>{
    const li=document.createElement("li"), url=catalog.sources[key];
    if(url.startsWith("https://")){
      const a=document.createElement("a");a.href=url;a.target="_blank";a.rel="noopener noreferrer";a.textContent=key+" · "+new URL(url).hostname;li.append(a);
    }else li.textContent=url;
    return li;
  }));
}
$("#scenario").onchange=display;
$("#query").oninput=$("#category").onchange=filter;
window.onhashchange=()=>{display();$("main").scrollIntoView()};
for(const lang of ["curl","json","python"])$("#"+lang).onclick=()=>{language=lang;display()};
$("#copy").onclick=async()=>{
  try{await navigator.clipboard.writeText($("#example").textContent);$("#copy").textContent="Copied"}
  catch{const range=document.createRange();range.selectNodeContents($("#example"));window.getSelection().removeAllRanges();window.getSelection().addRange(range);$("#copy").textContent="Selected"}
  setTimeout(()=>$("#copy").textContent="Copy",1600)
};
display();
