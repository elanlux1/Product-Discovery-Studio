"use strict";
function el(tag,txt,cls){const n=document.createElement(tag);if(txt!==undefined)n.textContent=txt;if(cls)n.className=cls;return n}
function renderDemo(root,spec){
 root.replaceChildren();let rows=spec.rows.map(r=>[...r]),selected=null;const col=spec.columns.indexOf(spec.status_column);
 root.append(el("h2",spec.title),el("p",spec.description,"muted"),el("p","Synthetic data • changes are session-only","tag good"));
 const controls=el("div",undefined,"demo-controls");const sl=el("label","Search "+spec.entity);const q=el("input");q.placeholder="Search all fields";sl.append(q);
 const fl=el("label","Filter by "+spec.status_column);const f=el("select");let all=el("option","All statuses");all.value="";f.append(all);spec.status_options.forEach(s=>{const o=el("option",s);o.value=s;f.append(o)});fl.append(f);controls.append(sl,fl);root.append(controls);
 const count=el("p",undefined,"muted");const tablewrap=el("div",undefined,"tablewrap");const tbl=el("table");const detail=el("div",undefined,"detail");detail.hidden=true;root.append(count,tablewrap,detail);tablewrap.append(tbl);
 function redraw(){
  tbl.replaceChildren();const head=el("thead"),tr=el("tr");spec.columns.forEach(c=>tr.append(el("th",c)));tr.append(el("th","Action"));head.append(tr);tbl.append(head);const tbody=el("tbody");let n=0;
  rows.forEach((r,i)=>{if((f.value&&r[col]!==f.value)||!r.join(" ").toLowerCase().includes(q.value.toLowerCase()))return;n++;const tr=el("tr");r.forEach(v=>tr.append(el("td",v)));const td=el("td"),b=el("button","View");b.onclick=()=>{selected=i;showDetail()};td.append(b);tr.append(td);tbody.append(tr)});tbl.append(tbody);count.textContent=n+" of "+rows.length+" records";if(!n)count.textContent="No matching records";
 }
 function showDetail(){detail.replaceChildren();detail.hidden=false;detail.append(el("h3",spec.entity+" details"));spec.columns.forEach((c,j)=>detail.append(el("p",c+": "+rows[selected][j])));const l=el("label","Update "+spec.status_column),sel=el("select");spec.status_options.forEach(s=>{const o=el("option",s);o.value=s;sel.append(o)});sel.value=rows[selected][col];l.append(sel);const b=el("button","Save status","primary");b.onclick=()=>{rows[selected][col]=sel.value;redraw();showDetail();detail.append(el("p","Synthetic record updated.","tag good"))};detail.append(l,b)}
 q.oninput=redraw;f.onchange=redraw;redraw();
}
