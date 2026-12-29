"""Run locally: python app.py. No package installation required."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json, os, sys, base64, html, argparse
from pathlib import Path
from urllib.parse import urlparse
from workflow import *
from fixture import SOURCE
MAX_BODY=140_000_000
def report(p):
 chunks=[f"# {p['name']} — discovery-to-demo report",f"Mode: {p['mode']} | Status: {p['status']}\nGenerated: {timestamp()}","**Prototype only. No customer integrations or production security certification.**"]
 for key,role,_ in STAGES:
  if key not in p["artifacts"]:continue
  a=p["artifacts"][key];chunks.extend([f"## {role}",a["summary"]])
  for g in a["goals"]:chunks.append(f"- **{g['id']}** {g['statement']} | {g['success_measure']} | Sources: {', '.join(g['evidence'])}")
  for i in a["items"]:chunks.append(f"- **{i['title']}** ({i['classification']}): {i['detail']} | Goals: {', '.join(i['goals'])} | Sources: {', '.join(i['evidence'])}")
  if a["questions"]:chunks.extend(["Open questions:"]+["- "+q for q in a["questions"]])
 if "engineering" in p["artifacts"]:chunks.extend(["## Deterministic prototype checks"]+["- "+s for s in qa_check(p)["checks"]])
 chunks.extend(["## Governance log"]+[f"- {e['time']} {e['action']}: {e['detail']}" for e in p["audit"]])
 chunks.extend(["## Evidence register (private; do not share without permission)"]+[f"- {k}: {v}" for k,v in numbered(p["source"]).items()])
 return "\n\n".join(chunks)+"\n"
def offline_demo(p):
 d=p["artifacts"]["engineering"]["demo"]
 def safe(x):return json.dumps(x,ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
 css=(BASE/"web"/"style.css").read_text()
 js=(BASE/"web"/"demo.js").read_text()
 return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; script-src \'unsafe-inline\'; connect-src \'none\'; form-action \'none\'; base-uri \'none\'"><title>Customer prototype</title><style>'+css+'</style><body><main class="export"><header><p class="eyebrow">CUSTOMER PROTOTYPE · SYNTHETIC DATA</p><h1>Interactive workflow demo</h1><p>No live systems connected. Changes last only until reload.</p></header><div id="prototype"></div></main><script>'+js+'\nrenderDemo(document.getElementById("prototype"),'+safe(d)+');</script></body></html>'
def handler_factory(store):
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,fmt,*args):pass # do not print customer identifiers
  def send(self,data,code=200,ctype="application/json; charset=utf-8",filename=None):
   if isinstance(data,(dict,list)):data=json.dumps(data,ensure_ascii=False).encode()
   elif isinstance(data,str):data=data.encode()
   self.send_response(code);self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Referrer-Policy","no-referrer");self.send_header("X-Frame-Options","DENY")
   if not filename:self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
   if filename:self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
   self.end_headers();self.wfile.write(data)
  def guard(self):
   host=self.headers.get("Host","").split(":")[0]
   if host not in ("localhost","127.0.0.1"):raise PermissionError("Localhost only")
   origin=self.headers.get("Origin")
   if origin and urlparse(origin).netloc!=self.headers.get("Host"):raise PermissionError("Cross-origin requests blocked")
  def body(self):
   self.guard()
   if self.headers.get("X-Workspace-Request")!="1" or not self.headers.get("Content-Type","").startswith("application/json"):raise PermissionError("Invalid request origin or content type")
   n=int(self.headers.get("Content-Length","0"))
   if n<1 or n>MAX_BODY:raise ValueError("Invalid or oversized request")
   obj=json.loads(self.rfile.read(n))
   if not isinstance(obj,dict):raise ValueError("Expected object")
   return obj
  def do_GET(self):
   try:
    self.guard();path=urlparse(self.path).path
    if path in ("/","/style.css","/app.js","/demo.js"):
     name="index.html" if path=="/" else path[1:]
     typ={"index.html":"text/html","style.css":"text/css","app.js":"text/javascript","demo.js":"text/javascript"}[name]
     return self.send((BASE/"web"/name).read_bytes(),ctype=typ+"; charset=utf-8")
    if path=="/api/projects":
     with LOCK:return self.send({"projects":store.list(),"stages":STAGES,"gates":GATES,"live_configured":bool(os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_MODEL"))})
    parts=path.strip("/").split("/")
    if len(parts)>=3 and parts[:2]==["api","projects"]:
     with LOCK:p=store.get(parts[2])
     if len(parts)==3:return self.send(p)
     if len(parts)==4 and parts[3]=="report":
      if p["status"]!="complete":raise ValueError("Final report requires PM approval.")
      return self.send(report(p),ctype="text/markdown; charset=utf-8",filename="discovery-report.md")
     if len(parts)==4 and parts[3]=="demo":
      if p["status"]!="complete":raise ValueError("Export requires final PM approval.")
      return self.send(offline_demo(p),ctype="text/html; charset=utf-8",filename="customer-demo.html")
    self.send({"error":"Not found"},404)
   except FileNotFoundError:self.send({"error":"Project not found"},404)
   except PermissionError as e:self.send({"error":str(e)},403)
   except (ValueError,KeyError) as e:self.send({"error":str(e)},400)
  def do_POST(self):
   try:
    body=self.body();path=urlparse(self.path).path
    if path=="/api/projects":
     mode=body.get("mode","live")
     if mode=="fixture":p=make_project("VertexCloud • fictional pilot",SOURCE,"fixture",False)
     else:p=make_project(str(body.get("name","")),str(body.get("source","")),mode,body.get("consent") is True)
     with LOCK:store.save(p)
     return self.send(p,201)
    if path=="/api/transcribe":
     if body.get("consent") is not True:raise ValueError("Permission for API processing is required.")
     data=base64.b64decode(body.get("data",""),validate=True)
     if len(data)>100_000_000:raise ValueError("Recording exceeds the local 100 MB upload limit.")
     return self.send({"text":OpenAIProvider().transcribe(str(body.get("name","")),data)})
    parts=path.strip("/").split("/")
    if len(parts)==4 and parts[:2]==["api","projects"]:
     with LOCK:
      p=store.get(parts[2])
      # Optimistic version: prevent duplicate actions or stale approval from another tab.
      if body.get("version")!=len(p["audit"]):raise ValueError("Workspace changed; reload before taking another action.")
      if parts[3]=="run":run_stage(p)
      elif parts[3]=="run-to-gate":
       if p["status"] not in ("ready","rework"):raise ValueError("Resolve the current approval or escalation first.")
       for _ in range(len(STAGES)*(1+MAX_REWORK)):
        run_stage(p);store.save(p)
        if p["status"] not in ("ready","rework"):break
      elif parts[3]=="decision":human_decision(p,body.get("decision"),str(body.get("note",""))[:3000],body.get("allow_ai") is True)
      else:return self.send({"error":"Not found"},404)
      store.save(p)
     return self.send(p)
    self.send({"error":"Not found"},404)
   except FileNotFoundError:self.send({"error":"Project not found"},404)
   except PermissionError as e:self.send({"error":str(e)},403)
   except (ValueError,KeyError,TypeError) as e:self.send({"error":str(e)},400)
   except RuntimeError as e:self.send({"error":str(e)},502)
   except Exception:self.send({"error":"Unexpected error. No workflow handoff recorded."},500)
 return Handler
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--port",type=int,default=8765);parser.add_argument("--data",default=str(BASE/"data"));args=parser.parse_args()
 srv=ThreadingHTTPServer(("127.0.0.1",args.port),handler_factory(Store(args.data)))
 print(f"Discovery Studio running at http://127.0.0.1:{args.port} (local only)",flush=True)
 try:srv.serve_forever()
 except KeyboardInterrupt:pass
