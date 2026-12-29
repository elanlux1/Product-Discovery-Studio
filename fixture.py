"""Deterministic, fictional pilot artifacts: NOT a live model run."""
from pathlib import Path
SOURCE=(Path(__file__).parent/"pilots"/"vertexcloud.txt").read_text(encoding="utf-8")
def lines(*n):return [f"L{x:04}" for x in n]
def item(title,detail,refs,goals=("G1",),kind="evidence"):
 return {"title":title,"detail":detail,"evidence":lines(*refs),"goals":list(goals),"classification":kind}
def fixture_artifact(key):
 a={"summary":"","items":[],"goals":[],"questions":[],"use_ai":False,"demo":None}
 def add(title,detail,refs,goals=("G1",),kind="evidence"):a["items"].append(item(title,detail,refs,goals,kind))
 if key=="discovery":
  a["summary"]="Manual multi-system verification and delayed onboarding are the validated interview themes."
  a["goals"]=[{"id":"G1","statement":"Reduce manual cross-system verification effort","evidence":lines(3,4,8),"success_measure":"Recorded verification minutes per eligible case; target TBD"},{"id":"G2","statement":"Improve onboarding visibility and exception ownership","evidence":lines(8),"success_measure":"Share of cases with current status, owner and update log; target TBD"},{"id":"G3","statement":"Reduce onboarding cycle time","evidence":lines(6,9),"success_measure":"Completed onboarding mean cycle time, toward 7 days"}]
  add("Workload","88 of 120 cases needed verification (73.3%); 77 recorded hours across 210 timed activities.",[2,3,4])
  add("Logging gap","22/232 activities lack duration (9.5%); 15 customers affected. Cause unknown.",[4,10],("G1","G2"))
  add("Delay","12.5 days against 7-day target; handover stage exceeds its target by 2.4 days.",[6],("G3",))
  a["questions"]=["What causes missing durations?","Can we obtain 90 days of stage timestamps and case logs?","Which teams own handover?"]
 elif key=="business":
  a["summary"]="Prioritize case visibility and an exception work queue. Confirm baselines before making savings commitments."
  add("Observed labor cost","4,620 min ÷ 60 × €42 = €3,234 recorded labor cost. Excludes untimed activities.",[4])
  add("Financial impact","€1,500 service credits; €36,000 pending/deferred invoice amounts are not proven lost revenue.",[7],("G3",))
  add("MVP requirements","Search cases, filter by status, show case details/owner and update synthetic status. Acceptance: four controls work; no real system writes.",[3,8],("G1","G2"),"proposal")
  add("Pilot metric plan","Measure median verification minutes per eligible case, ownership coverage and completed cycle time over comparable cohorts; request 90 days for baseline.",[4,6,9,10],("G1","G2","G3"),"proposal")
  a["questions"]=["Confirm KPI targets with customer; determine costs and missing data."]
 elif key=="ux":
  a["summary"]="Case management workspace prioritizes operational visibility."
  add("Operator journey","Search for a case → review status, owner and exception → update status → review current list.",[3,8],("G1","G2"),"proposal")
  add("Prototype layout","Accessible status badges, search field and filter, clear detail view, visible synthetic-data notice.",[8],("G2",),"proposal")
 elif key=="architecture":
  a["summary"]="Use a local synthetic records prototype. No live integrations and no AI required for the initial workflow."
  add("Technical approach","Deterministic searchable table and local state changes; future adapters require API access, identity, permissions and event audit design.",[3,10],("G1","G2"),"proposal")
  add("Feasibility and AI decision","Rules and workflow controls are sufficient for this proof of concept; assess AI only if a validated unstructured-data need emerges.",[8,10],("G1","G2"),"proposal")
  add("Security boundary","No real credentials, production data or network requests in prototype.",[10],("G2",),"proposal")
 elif key=="engineering":
  a["summary"]="Clickable onboarding work queue using synthetic cases."
  add("Prototype delivered","Search, filter, inspect and change status on sample records. State is session-only; not connected to customer systems.",[8,10],("G1","G2"),"proposal")
  a["demo"]={"title":"Onboarding visibility workspace","description":"Synthetic cases only. Explore the workflow without modifying any live records.","entity":"onboarding case","columns":["Case","Account","Owner","Exception","Status"],"rows":[["ON-001","Example account A","Operations","Missing handover","Needs review"],["ON-002","Example account B","Customer success","None","Complete"],["ON-003","Example account C","Unassigned","Missing activity log","Needs review"],["ON-004","Example account D","Operations","Verification pending","In progress"]],"status_column":"Status","status_options":["Needs review","In progress","Complete"],"actions":["search","filter","detail","update_status"],"goal_ids":["G1","G2"]}
 elif key=="ai":
  a["summary"]="Optional AI is not required in the standard VertexCloud pilot."
  add("AI guardrail","If approved later, use a separately evaluated model to summarize unstructured notes, with evidence and human review.",[8,10],("G1",),"proposal")
 elif key=="qa":
  a["summary"]="Prototype controls are checked against the schema and deterministic logic. Production security is not certified."
  add("Functional test scope","Verify search, status filter, details and synthetic state update; see runtime test results.",[8,10],("G1","G2"),"proposal")
  add("Risk register","Missing system access, authorization, logging quality and baseline data remain unresolved. No production security claims.",[4,10],("G1","G2","G3"),"proposal")
 elif key=="consultant":
  a["summary"]="Leadership demo: use the prototype to test whether shared visibility can reduce unnecessary verification."
  add("Opening","88/120 cases required manual verification; recorded labor €3,234; 12.5-day mean versus 7-day target.",[2,3,4,6],("G1","G3"))
  add("Live demonstration","Search sample record ON-001, inspect exception and owner, change its status, then filter the work queue.",[8],("G1","G2"),"proposal")
  add("Commercial rationale","Show observed service credits separately from deferred invoices; do not claim a realized ROI.",[7],("G3",))
  add("One-month pilot proposal","Agree pilot owner, baseline and success metrics; authorize data access separately; compare measured results before any paid continuation.",[9,10],("G1","G2","G3"),"proposal")
  a["questions"]=["Leadership decision: approve a scoped pilot?","Who owns security, data access and baseline validation?"]
 return a
def fixture_review(key,a):
 return {"decision":"PASS","reason":"Synthetic fixture review: structured checks passed; no independent live model review.","corrections":[],"goal_alignment":sorted({g for it in a["items"] for g in it["goals"]})}
