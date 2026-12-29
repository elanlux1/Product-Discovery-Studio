"""Optional actual-browser smoke test; requires playwright + Chromium."""
import tempfile, threading, unittest, os
from http.server import ThreadingHTTPServer
from pathlib import Path
from app import handler_factory
from workflow import Store
try:
 from playwright.sync_api import sync_playwright
except ImportError:
 sync_playwright=None
@unittest.skipUnless(sync_playwright is not None and os.getenv("RUN_BROWSER_TESTS")=="1","Optional: set RUN_BROWSER_TESTS=1 with installed Chromium")
class BrowserTest(unittest.TestCase):
 def test_pilot_and_offline_demo(self):
  with tempfile.TemporaryDirectory() as td:
   server=ThreadingHTTPServer(("127.0.0.1",0),handler_factory(Store(Path(td)/"store")))
   threading.Thread(target=server.serve_forever,daemon=True).start()
   try:
    with sync_playwright() as pw:
     browser=pw.chromium.launch(headless=True,args=["--no-sandbox"])
     page=browser.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
     page.goto(f"http://127.0.0.1:{server.server_port}")
     page.get_by_role("button",name="Start VertexCloud pilot").click()
     for stage in range(4):
      page.get_by_role("button",name="Run to next approval").click()
      page.get_by_role("button",name="Approve and continue").click()
     page.get_by_text("Ready for leadership review",exact=True).wait_for()
     with page.expect_download() as downloaded:page.get_by_role("link",name="Download offline demo").click()
     path=Path(td)/"demo.html";downloaded.value.save_as(path)
     with page.expect_download() as dl:page.get_by_role("link",name="Download private report").click()
     assert "discovery-report.md"==dl.value.suggested_filename
     page.goto(path.as_uri())
     page.get_by_placeholder("Search all fields").fill("ON-001")
     page.get_by_text("1 of 4 records").wait_for()
     page.get_by_role("button",name="View",exact=True).click()
     page.get_by_label("Update Status").select_option("Complete")
     page.get_by_role("button",name="Save status").click()
     page.get_by_text("Synthetic record updated.").wait_for()
     page.get_by_label("Filter by Status").select_option("Needs review")
     page.get_by_text("No matching records").wait_for()
     self.assertFalse(errors,errors)
     browser.close()
   finally:server.shutdown();server.server_close()
if __name__=="__main__":unittest.main()
