"""Private, approval-gated discovery-to-demo orchestration."""
from __future__ import annotations
import json, os, re, threading, uuid
from datetime import datetime, timezone
from pathlib import Path
from providers import OpenAIProvider
BASE = Path(__file__).parent
STAGES = [
 ("discovery","Discovery Analyst","Discovery and customer goals"),
 ("business","Business Analyst","Requirements and business case"),
 ("ux","UX/UI Designer","Workflows and prototype design"),
 ("architecture","Solutions Architect","Architecture and feasibility"),
 ("engineering","Full-Stack Engineer","Interactive prototype"),
 ("ai","AI Engineer","Optional AI design"),
 ("qa","QA & Security Reviewer","Independent quality review"),
 ("consultant","Solutions Consultant","Leadership demo and pilot proposal"),
]
GATES = {"discovery":"Validate the customer's problems and goals", "business":"Approve the proposed MVP scope and business case", "architecture":"Approve prototype construction and any AI capability", "consultant":"Approve the final leadership demo"}
MAX_REWORK = 2
LOCK = threading.RLock()
def timestamp(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def event(p,action,detail):
 p["audit"].append({"time":timestamp(),"action":action,"detail":detail})
def schema_obj(**props):
 return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
S={"type":"string"}; B={"type":"boolean"}
def arr(x):return {"type":"array","items":x}
def enum(*x):return {"type":"string","enum":list(x)}
ITEM=schema_obj(title=S,detail=S,evidence=arr(S),goals=arr(S),classification=enum("evidence","inference","proposal","unknown"))
GOAL=schema_obj(id=S,statement=S,evidence=arr(S),success_measure=S)
DEMO=schema_obj(title=S,description=S,entity=S,columns=arr(S),rows=arr(arr(S)),status_column=S,status_options=arr(S),actions=arr(S),goal_ids=arr(S))
ART=schema_obj(summary=S,items=arr(ITEM),goals=arr(GOAL),questions=arr(S),use_ai=B,demo={"anyOf":[DEMO,{"type":"null"}]})
REVIEW=schema_obj(decision=enum("PASS","REWORK","ESCALATE"),reason=S,corrections=arr(S),goal_alignment=arr(S))
def numbered(text): return {f"L{i:04}":line.strip() for i,line in enumerate(text.splitlines(),1) if line.strip()}
def make_project(name,source,mode,consent):
 if mode not in ("fixture","live"):raise ValueError("Invalid execution mode")
 if mode=="live" and not consent:raise ValueError("Explicit permission for API processing is required.")
 if not name.strip() or len(name)>120:raise ValueError("Enter a project name (1–120 characters).")
 if not source.strip() or len(source)>100000:raise ValueError("Provide a transcript (maximum 100,000 characters).")
 p={"id":uuid.uuid4().hex,"name":name.strip(),"source":source,"mode":mode,"consent":bool(consent),"stage":0,"status":"ready","artifacts":{},"reviews":{},"attempts":{},"audit":[],"feedback":"","ai_approved":False,"created":timestamp()}
 event(p,"CREATED","Synthetic pilot" if mode=="fixture" else "Customer material authorized for model processing")
 return p
def validate_schema(data,spec,path="output"):
 typ=spec.get("type")
 if "anyOf" in spec:
  for opt in spec["anyOf"]:
   if not validate_schema(data,opt,path):return []
  return [path+": invalid structure"]
 if typ=="object":
  if not isinstance(data,dict):return [path+": expected object"]
  if set(data)!=set(spec["properties"]):return [path+": fields don't match schema"]
  return sum([validate_schema(data[k],v,path+"."+k) for k,v in spec["properties"].items()],[])
 if typ=="array":
  if not isinstance(data,list):return [path+": expected list"]
  return sum([validate_schema(x,spec["items"],path+"[]") for x in data],[])
 if typ=="string" and not isinstance(data,str):return [path+": expected string"]
 if typ=="boolean" and type(data)!=bool:return [path+": expected boolean"]
 if typ=="null" and data is not None:return [path+": expected null"]
 if "enum" in spec and data not in spec["enum"]:return [path+": invalid choice"]
 return []
def demo_checks(d):
 if not d:return ["Prototype specification missing"]
 errors=[]
 if not d["title"].strip() or not d["entity"].strip():errors.append("Empty prototype title/entity")
 cols=d["columns"]; rows=d["rows"]; opts=d["status_options"]
 if not 2<=len(cols)<=10 or len(set(cols))!=len(cols) or any(not c.strip() for c in cols):errors.append("Use 2–10 uniquely named columns")
 if d["status_column"] not in cols or not 2<=len(opts)<=8 or len(set(opts))!=len(opts) or any(not x.strip() for x in opts):errors.append("Invalid status configuration")
 if not 1<=len(rows)<=30 or any(len(r)!=len(cols) for r in rows):errors.append("Rows must match columns (1–30 rows)")
 if not errors:
  i=cols.index(d["status_column"])
  if any(r[i] not in opts for r in rows):errors.append("All records need an allowed status")
 if not d["goal_ids"]:errors.append("Demo has no goal mapping")
 if not set(d["actions"])=={"search","filter","detail","update_status"}:errors.append("Prototype must declare the four supported controls")
 return errors
def validate_artifact(p,key,a):
 errors=validate_schema(a,ART)
 if errors:return errors
 lines=numbered(p["source"])
 if not a["summary"].strip() or not a["items"]:errors.append("Summary and item list required")
 known={g["id"] for g in (a["goals"] if key=="discovery" else p["artifacts"]["discovery"]["goals"])}
 if key=="discovery":
  if not known or len(known)!=len(a["goals"]) or any(not re.fullmatch(r"G[1-9][0-9]*",g["id"]) or not g["statement"].strip() or not g["success_measure"].strip() or not g["evidence"] or not set(g["evidence"])<=lines.keys() for g in a["goals"]):errors.append("Discovery needs unique evidence-linked G1, G2... goals and success measures")
 elif a["goals"]:errors.append("Only discovery defines goals; later agents reference approved goal IDs")
 for it in a["items"]:
  if not it["title"].strip() or not it["detail"].strip():errors.append("Empty item")
  if not set(it["evidence"])<=lines.keys():errors.append("Unknown transcript evidence reference")
  if not set(it["goals"])<=known:errors.append("Unknown customer goal")
  if it["classification"]=="evidence" and not it["evidence"]:errors.append("Evidence claim needs source lines")
 if not any(it["goals"] for it in a["items"]):errors.append("No item links to a customer goal")
 if key=="engineering":
  errors+=demo_checks(a["demo"])
  if a["demo"] and not set(a["demo"]["goal_ids"])<=known:errors.append("Demo references unknown goals")
 elif a["demo"] is not None:errors.append("Only the Full-Stack Engineer creates the demo")
 if key!="architecture" and a["use_ai"]:errors.append("Only architecture proposes AI")
 return list(dict.fromkeys(errors))
def qa_check(p):
 d=p["artifacts"].get("engineering",{}).get("demo")
 errors=demo_checks(d)
 if errors:return {"passed":False,"checks":errors}
 ix=d["columns"].index(d["status_column"]); rows=[list(r) for r in d["rows"]]
 q=rows[0][0].casefold()
 search=any(q in " ".join(r).casefold() for r in rows)
 status=rows[0][ix]; filtered=[r for r in rows if r[ix]==status]
 filter_ok=bool(filtered) and all(r[ix]==status for r in filtered)
 next_status=next(x for x in d["status_options"] if x!=status)
 detail=dict(zip(d["columns"],rows[0])); rows[0][ix]=next_status
 checks=[("Schema / allowed states",True),("Search finds matching record",search),("Status filter matches selected state",filter_ok),("Detail maps columns correctly",len(detail)==len(d["columns"])),("Status edit changes only synthetic record",rows[0][ix]==next_status and d["rows"][0][ix]==status)]
 return {"passed":all(x[1] for x in checks),"checks":[f"{'PASS' if ok else 'FAIL'}: {name}" for name,ok in checks]}
def load_prompt(name):return (BASE/"agents"/f"{name}.md").read_text(encoding="utf-8")+"\n\n"+(BASE/"skills"/f"{name}.md").read_text(encoding="utf-8")
def context(p,key):
 return {"project":p["name"],"transcript_lines":numbered(p["source"]),"approved_artifacts":p["artifacts"],"current_stage":key,"revision_feedback":p["feedback"],"human_decisions":[e for e in p["audit"] if e["action"].startswith("PM_")],"ai_approved":p["ai_approved"],"qa_checks":qa_check(p) if key in ("qa","consultant") else None}
def next_stage(p):
 p["stage"]+=1
 if p["stage"]==5 and not p["ai_approved"]:
  event(p,"SKIPPED","AI Engineer: AI not approved or not needed");p["stage"]+=1
 p["feedback"]=""
 p["status"]="complete" if p["stage"]==len(STAGES) else "ready"
 if p["status"]=="complete":event(p,"COMPLETE","Human approved leadership demo; nothing deployed or sent")
def run_stage(p,provider=None):
 if p["status"] not in ("ready","rework"):raise ValueError("Resolve the current approval or escalation first.")
 key,role,_=STAGES[p["stage"]]
 count=p["attempts"].get(key,0)+1;p["attempts"][key]=count
 ctx=context(p,key)
 if p["mode"]=="fixture":
  from fixture import fixture_artifact
  a=fixture_artifact(key)
 else:
  provider=provider or OpenAIProvider()
  a=provider.generate(load_prompt(key),ctx,ART,"specialist_artifact")
 errors=validate_artifact(p,key,a)
 if key=="qa" and not qa_check(p)["passed"]:errors.append("Deterministic prototype checks failed")
 if errors:r={"decision":"REWORK","reason":"Deterministic validation failed","corrections":errors,"goal_alignment":[]}
 elif p["mode"]=="fixture":
  from fixture import fixture_review
  r=fixture_review(key,a)
 else:
  r=provider.generate(load_prompt("leader"),{**ctx,"specialist":role,"candidate":a},REVIEW,"leader_review")
  if validate_schema(r,REVIEW):r={"decision":"ESCALATE","reason":"Invalid leader response","corrections":["PM review required"],"goal_alignment":[]}
  elif r["decision"]=="PASS" and not r["goal_alignment"]:r={"decision":"REWORK","reason":"Leader did not document goal alignment","corrections":["Map each deliverable to approved goals"],"goal_alignment":[]}
 p["reviews"].setdefault(key,[]).append({"attempt":count,"review":r,"artifact":a,"time":timestamp()})
 event(p,"LEADER_"+r["decision"],role+": "+r["reason"])
 if r["decision"]=="PASS":
  p["artifacts"][key]=a
  if key in GATES:p["status"]="approval";event(p,"HUMAN_GATE",GATES[key])
  else:next_stage(p)
 else:
  p["feedback"]="; ".join([r["reason"]]+r["corrections"])
  p["status"]="escalated" if r["decision"]=="ESCALATE" or count>=1+MAX_REWORK else "rework"
 return p
def human_decision(p,decision,note="",allow_ai=False):
 if p["status"] not in ("approval","escalated"):raise ValueError("No approval or escalation pending")
 key=STAGES[p["stage"]][0]
 if decision=="approve":
  if p["status"]!="approval":raise ValueError("Escalation cannot bypass leader validation")
  if key=="architecture":
   if allow_ai and not p["artifacts"][key]["use_ai"]:raise ValueError("AI was not proposed by the architect")
   p["ai_approved"]=bool(allow_ai)
  event(p,"PM_APPROVED",key+(": "+note if note else ""));next_stage(p)
 elif decision=="revise":
  if not note.strip():raise ValueError("Explain what needs revision.")
  p["artifacts"].pop(key,None);p["feedback"]=note;p["attempts"][key]=0;p["status"]="rework";event(p,"PM_REVISION",key+": "+note)
 elif decision=="stop":
  p["status"]="stopped";event(p,"PM_STOPPED",note or key)
 else:raise ValueError("Unknown decision")
 return p
class Store:
 def __init__(self,root):self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
 def path(self,id):
  if not re.fullmatch(r"[a-f0-9]{32}",id):raise ValueError("Invalid project ID")
  return self.root/(id+".json")
 def get(self,id):return json.loads(self.path(id).read_text(encoding="utf-8"))
 def save(self,p):
  path=self.path(p["id"]);tmp=path.with_suffix(".tmp");tmp.write_text(json.dumps(p,ensure_ascii=False,indent=2),encoding="utf-8");os.replace(tmp,path)
 def list(self):
  return sorted([{"id":p["id"],"name":p["name"],"status":p["status"],"mode":p["mode"],"stage":p["stage"],"created":p["created"]} for p in (json.loads(f.read_text(encoding="utf-8")) for f in self.root.glob("*.json"))],key=lambda p:p["created"],reverse=True)
