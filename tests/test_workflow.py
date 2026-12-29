import unittest, copy, tempfile
from workflow import *
from fixture import SOURCE, fixture_artifact
from app import offline_demo, report
class WorkflowTests(unittest.TestCase):
 def pilot(self):return make_project("VertexCloud",SOURCE,"fixture",False)
 def test_approval_gates_and_complete(self):
  p=self.pilot()
  for key,_,_ in STAGES:
   if key=="ai":continue
   self.assertEqual(STAGES[p["stage"]][0],key)
   run_stage(p)
   if key in GATES:
    self.assertEqual(p["status"],"approval")
    with self.assertRaises(ValueError):run_stage(p)
    human_decision(p,"approve")
  self.assertEqual(p["status"],"complete")
  self.assertEqual(len(p["artifacts"]),7);self.assertEqual(len(p["reviews"]),7)
  self.assertTrue(qa_check(p)["passed"]);self.assertIn("Interactive workflow demo",offline_demo(p));self.assertIn("€3,234",report(p))
  self.assertEqual(sum(e["action"]=="PM_APPROVED" for e in p["audit"]),4)
 def test_bad_evidence(self):
  p=self.pilot();a=fixture_artifact("discovery");a["items"][0]["evidence"]=["L9999"]
  self.assertIn("Unknown transcript evidence reference",validate_artifact(p,"discovery",a))
 def test_invalid_goal_and_demo(self):
  p=self.pilot();run_stage(p);human_decision(p,"approve")
  a=fixture_artifact("engineering");a["demo"]["rows"][0][4]="Unknown";a["demo"]["goal_ids"]=["G99"]
  self.assertIn("All records need an allowed status",validate_artifact(p,"engineering",a))
  self.assertIn("Demo references unknown goals",validate_artifact(p,"engineering",a))
 def test_revision_and_gate(self):
  p=self.pilot();run_stage(p);human_decision(p,"revise","Clarify duration");self.assertEqual(p["stage"],0);self.assertNotIn("discovery",p["artifacts"]);run_stage(p);human_decision(p,"approve");self.assertEqual(p["stage"],1)
 def test_live_requires_consent(self):
  with self.assertRaises(ValueError):make_project("Customer","notes","live",False)
 def test_rework_escalation(self):
  class BadProvider:
   def generate(self,prompt,context,schema,name):return {}
  p=make_project("Customer","notes","live",True)
  for _ in range(3):run_stage(p,BadProvider())
  self.assertEqual(p["status"],"escalated");self.assertEqual(p["stage"],0)
  with self.assertRaises(ValueError):human_decision(p,"approve")
  human_decision(p,"revise","Clarify evidence");self.assertEqual(p["status"],"rework")
 def test_leader_rework(self):
  class Provider:
   def generate(self,prompt,context,schema,name):
    if name=="specialist_artifact":return fixture_artifact("discovery")
    return {"decision":"REWORK","reason":"Missing root cause evidence","corrections":["Investigate"],"goal_alignment":["G1"]}
  p=make_project("Customer",SOURCE,"live",True);run_stage(p,Provider())
  self.assertEqual(p["status"],"rework");self.assertNotIn("discovery",p["artifacts"])
 def test_optional_ai(self):
  p=self.pilot();p["stage"]=3;p["status"]="approval";p["artifacts"]["architecture"]={"use_ai":True};human_decision(p,"approve",allow_ai=True);self.assertEqual(p["stage"],4);next_stage(p);self.assertEqual(p["stage"],5)
 def test_persistence(self):
  with tempfile.TemporaryDirectory() as td:
   s=Store(td);p=self.pilot();s.save(p);self.assertEqual(s.get(p["id"]),p);self.assertEqual(s.list()[0]["id"],p["id"])
   with self.assertRaises(ValueError):s.get("../private")
 def test_status_changes_are_isolated(self):
  p={"artifacts":{"engineering":fixture_artifact("engineering")}};before=copy.deepcopy(p);self.assertTrue(qa_check(p)["passed"]);self.assertEqual(p,before)
if __name__=="__main__":unittest.main()
