import json, tempfile, threading, unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from pathlib import Path
from http.server import ThreadingHTTPServer
from app import handler_factory
from workflow import Store
class HttpIntegrationTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory()
  self.server=ThreadingHTTPServer(("127.0.0.1",0),handler_factory(Store(Path(self.temp.name)/"store")))
  threading.Thread(target=self.server.serve_forever,daemon=True).start()
  self.base=f"http://127.0.0.1:{self.server.server_port}"
 def tearDown(self):
  self.server.shutdown();self.server.server_close();self.temp.cleanup()
 def request(self,path,body=None,header=True):
  headers={"Content-Type":"application/json","X-Workspace-Request":"1"} if header else {"Content-Type":"application/json"}
  return urlopen(Request(self.base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers))
 def test_http_end_to_end_auto_handoffs(self):
  self.assertIn(b"Discovery Studio",self.request("/").read())
  p=json.load(self.request("/api/projects",{"mode":"fixture"}))
  route="/api/projects/"+p["id"]
  with self.assertRaises(HTTPError) as e:self.request(route+"/demo")
  self.assertEqual(e.exception.code,400)
  for key in ["discovery","business","architecture","consultant"]:
   p=json.load(self.request(route+"/run-to-gate",{"version":len(p["audit"])}))
   self.assertEqual(p["status"],"approval");self.assertIn(key,p["artifacts"])
   with self.assertRaises(HTTPError) as e:self.request(route+"/run",{"version":len(p["audit"])})
   self.assertEqual(e.exception.code,400)
   p=json.load(self.request(route+"/decision",{"version":len(p["audit"]),"decision":"approve"}))
  self.assertEqual(p["status"],"complete")
  self.assertEqual(len(p["artifacts"]),7)
  self.assertIn(b"renderDemo",self.request(route+"/demo").read())
  self.assertIn("€3,234",self.request(route+"/report").read().decode())
  self.assertEqual(json.load(self.request(route))["status"],"complete")
 def test_request_guard_and_stale(self):
  with self.assertRaises(HTTPError) as e:self.request("/api/projects",{"mode":"fixture"},False)
  self.assertEqual(e.exception.code,403)
  p=json.load(self.request("/api/projects",{"mode":"fixture"}))
  with self.assertRaises(HTTPError) as e:self.request("/api/projects/"+p["id"]+"/run",{"version":-1})
  self.assertEqual(e.exception.code,400)
if __name__=="__main__":unittest.main()
