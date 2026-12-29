"use strict";
const $=id=>document.getElementById(id);let meta,p=null,busy=false,activeArtifact=null;
function button(label,fn,cls=""){const b=el("button",label,cls);b.onclick=fn;return b}
function card(...children){const c=el("section",undefined,"card");c.append(...children);return c}
function tag(t,c=""){return el("span",t,"tag "+c)}
function notice(t){$("notice").textContent=t;$("notice").hidden=!t}
async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json","X-Workspace-Request":"1"},body:JSON.stringify(body)});const d=await r.json();if(!r.ok)throw Error(d.error||"Request failed");return d}
async function refresh(){meta=await api("/api/projects");$("projects").replaceChildren();meta.projects.forEach(x=>{const b=button(x.name+" · "+x.status,()=>openProject(x.id),"navbutton"+(p?.id===x.id?" active":""));$("projects").append(b)});$("new").className="navbutton"+(!p?" active":"")}
async function openProject(id){if(busy)return;try{notice("");p=await api("/api/projects/"+id);activeArtifact=null;await refresh();render()}catch(e){notice(e.message)}}
async function action(path,body,loading){if(busy)return;busy=true;notice(loading);document.querySelectorAll("button").forEach(b=>b.disabled=true);try{p=await api(path,body);activeArtifact=null;await refresh();notice("");render()}catch(e){notice(e.message);if(p){try{p=await api("/api/projects/"+p.id);await refresh()}catch(_){} }render()}finally{busy=false;document.querySelectorAll("button").forEach(b=>b.disabled=false)}}
function createView(){
 $("page-title").textContent="Start a discovery";$("subtitle").textContent="Turn a customer interview into an evidence-led product demo.";$("mode").textContent=meta.live_configured?"LIVE CONFIGURED":"LOCAL · FIXTURE READY";
 const form=card(el("h2","New customer project"),el("p","Paste interview notes or upload a transcript. For recordings, authorize transcription first.","muted"));
 const name=el("input");name.placeholder="Customer or project name";const nl=el("label","Project name");nl.append(name);
 const src=el("textarea");src.placeholder="Paste interview transcript or notes here…";const sl=el("label","Interview transcript");sl.append(src);
 const consent=el("input");consent.type="checkbox";const cl=el("label",undefined,"check");cl.append(consent,el("span","I have permission to process this material with OpenAI and understand that live processing uses my configured API account."));
 const upload=el("input");upload.type="file";upload.accept=".txt,.md,.srt,.vtt,.mp3,.wav,.m4a,.mp4,.mov,.webm,.mkv,.flac,.ogg,.mpeg,.mpga";
 const ul=el("label","Upload transcript or recording (100 MB recording limit)");ul.append(upload);const state=el("p","Text files are read locally. Recordings are transcribed via the API only after consent.","meta");
 upload.onchange=async()=>{if(!upload.files.length||busy)return;const file=upload.files[0];try{if(/\.(txt|md|srt|vtt)$/i.test(file.name)){src.value=await file.text();state.textContent="Transcript loaded. Review before starting.";return}if(!consent.checked)throw Error("Authorize API processing first.");if(file.size>100000000)throw Error("Recording exceeds 100 MB.");busy=true;state.textContent="Transcribing recording…";const encoded=await new Promise((ok,no)=>{const reader=new FileReader();reader.onload=()=>ok(reader.result.split(",")[1]);reader.onerror=no;reader.readAsDataURL(file)});const r=await api("/api/transcribe",{name:file.name,data:encoded,consent:true});src.value=r.text;state.textContent="Transcription ready. Review and correct speaker labels or timestamps before starting."}catch(e){state.textContent=e.message}finally{busy=false}};
 const launch=button("Create live project",()=>action("/api/projects",{name:name.value,source:src.value,mode:"live",consent:consent.checked},"Creating private project…"),"primary");
 form.append(nl,sl,cl,ul,state,el("div",undefined,"separator"),launch);
 const pilot=card(el("h2","Explore the fictional pilot"),el("p","VertexCloud • SaaS onboarding operations"),el("p","Follow the complete workflow with prewritten synthetic agent outputs. No API key, external processing or costs.","muted"),button("Start VertexCloud pilot",()=>action("/api/projects",{mode:"fixture"},"Creating synthetic pilot…"),"primary"),el("div",undefined,"separator"),el("h3","Agent Team Leader"),el("p","Reviews each agent before handoff. You approve discovery, scope, implementation and the final demo.","muted"),el("h3","Your role"),el("p","Product Manager: approve, request revision, or stop when evidence is insufficient.","muted"));
 const grid=el("div",undefined,"grid");grid.append(form,pilot);$("content").replaceChildren(grid);
}
function displayArtifact(key,a){
 const c=card(el("h2",meta.stages.find(s=>s[0]===key)?.[1]||key),el("p",a.summary));
 a.goals.forEach(g=>{const x=el("div",undefined,"item");x.append(el("h3",g.id+" · "+g.statement),el("p",g.success_measure),el("p","Evidence: "+g.evidence.join(", "),"meta"));c.append(x)});
 a.items.forEach(i=>{const x=el("div",undefined,"item");x.append(tag(i.classification,i.classification==="evidence"?"good":""),el("h3",i.title),el("p",i.detail),el("p","Goals: "+(i.goals.join(", ")||"—")+" | Evidence: "+(i.evidence.join(", ")||"—"),"meta"));c.append(x)});
 if(a.questions.length){c.append(el("h3","Open questions"));const ul=el("ul");a.questions.forEach(q=>ul.append(el("li",q)));c.append(ul)}
 if(key==="architecture")c.append(el("p","AI proposed: "+(a.use_ai?"Yes":"No"),"tag"));
 return c;
}
function render(){
 if(!p){createView();return}
 $("page-title").textContent=p.name;$("subtitle").textContent=p.mode==="fixture"?"Fictional practice project · prewritten outputs, no live AI":"Live discovery project · API-backed specialist and leader calls";$("mode").textContent=p.mode==="fixture"?"SIMULATION":"LIVE";
 const root=$("content");root.replaceChildren();let stage=meta.stages[p.stage];const metrics=el("div",undefined,"metrics");
 [[Object.keys(p.artifacts).length+"/8","Specialist outputs"],[Object.values(p.reviews).reduce((a,r)=>a+r.length,0),"Leader reviews"],[p.status.replace("_"," "),"Workflow status"]].forEach(([v,l])=>{const c=el("div",undefined,"metric");c.append(el("b",String(v)),el("small",l));metrics.append(c)});root.append(metrics);
 const lead=card(el("h2","Agent Team Leader"),el("p","Independent review at every handoff. No downstream agent runs without a PASS; the Product Manager owns approvals.","muted"));lead.classList.add("leader");root.append(lead);
 const steps=el("div",undefined,"agentlist");meta.stages.forEach(([key,role,desc],i)=>{const done=!!p.artifacts[key],cur=p.stage===i,skip=key==="ai"&&p.stage>i&&!p.ai_approved;const s=el("div",undefined,"step"+(cur?" current":done?" done":""));s.append(el("b",(i+1)+". "+role),el("small",desc),tag(skip?"SKIPPED":cur?p.status.toUpperCase():done?"PASSED":"PENDING",skip?"":cur?"wait":done?"good":""));steps.append(s)});root.append(steps);
 const control=card(el("h2",p.status==="complete"?"Ready for leadership review":p.status==="stopped"?"Project stopped":stage?.[1]||"Complete"));
 if(p.status==="ready"||p.status==="rework"){control.append(el("p",p.status==="rework"?"Revision required: "+p.feedback:"Run automatically through validated handoffs until your next approval or escalation."),button("Run to next approval",()=>action("/api/projects/"+p.id+"/run-to-gate",{version:p.audit.length},"Running agents and leader reviews until your next gate. Live mode may use multiple API calls…"),"primary"),button(p.status==="rework"?"Run revision":"Run agent + leader review",()=>action("/api/projects/"+p.id+"/run",{version:p.audit.length},"Agent and leader are working. Please wait…")))}
 if(p.status==="approval"||p.status==="escalated"){
  control.classList.add("gate");control.append(el("p",p.status==="approval"?meta.gates[stage[0]]:"Escalated to you: "+p.feedback));
  const note=el("textarea");note.placeholder="Your decision notes or revision instructions";const label=el("label","PM decision notes");label.append(note);control.append(label);
  const allow=el("input");allow.type="checkbox";if(p.status==="approval"&&stage[0]==="architecture"&&p.artifacts.architecture.use_ai){const l=el("label",undefined,"check");l.append(allow,el("span","Authorize AI design only (no live model embedded in prototype)"));control.append(l)}
  const buttons=el("div",undefined,"actions");const dec=d=>action("/api/projects/"+p.id+"/decision",{decision:d,note:note.value,allow_ai:allow.checked,version:p.audit.length},"Recording your decision…");
  if(p.status==="approval")buttons.append(button("Approve and continue",()=>dec("approve"),"primary"));buttons.append(button("Request revision",()=>dec("revise")),button("Stop project",()=>dec("stop")));control.append(buttons);
 }
 if(p.status==="complete"){control.append(el("p","The complete workflow has passed its current human gates. Download the private evidence report and standalone functional demo."));const b=el("div",undefined,"actions");[["Download private report","report"],["Download offline demo","demo"]].forEach(([label,path])=>{const a=el("a",label,"button primary");a.href="/api/projects/"+p.id+"/"+path;a.download="";b.append(a)});control.append(b)}
 root.append(control);
 const review=stage&&p.reviews[stage[0]]?.at(-1);if(review){const r=review.review;root.append(card(el("h2","Latest leader decision"),tag(r.decision,r.decision==="PASS"?"good":"bad"),el("p",r.reason),...r.corrections.map(x=>el("p","Correction: "+x)),...r.goal_alignment.map(x=>el("p","Goal alignment: "+x,"meta"))))}
 const keys=Object.keys(p.artifacts);if(keys.length){const tabs=el("div",undefined,"tabs");if(!activeArtifact||!keys.includes(activeArtifact))activeArtifact=keys.at(-1);const container=el("div");keys.forEach(k=>tabs.append(button(meta.stages.find(s=>s[0]===k)[1],()=>{activeArtifact=k;render()},k===activeArtifact?"selected":"")));root.append(tabs,container);container.append(displayArtifact(activeArtifact,p.artifacts[activeArtifact]))}
 if(p.artifacts.engineering){const c=card(el("div"));renderDemo(c.firstChild,p.artifacts.engineering.demo);root.append(c)}
 const e=card(el("h2","Source evidence (private)"));const t=el("details");t.append(el("summary","Show transcript with line references"),el("pre",p.source.split("\n").map((l,i)=>"L"+String(i+1).padStart(4,"0")+"  "+l).join("\n"),"transcript"));e.append(t);root.append(e);
 const audit=card(el("h2","Audit trail"));const log=el("div",undefined,"audit");[...p.audit].reverse().forEach(x=>log.append(el("p",x.time+" · "+x.action+" · "+x.detail)));audit.append(log);root.append(audit);
}
$("new").onclick=async()=>{if(busy)return;p=null;activeArtifact=null;notice("");await refresh();render()};
refresh().then(render).catch(e=>notice(e.message));
