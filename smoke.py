"""Only run in a clean disposable clone with Google Chrome installed."""
import os, sys, subprocess, pathlib, time, json, urllib.request
from playwright.sync_api import sync_playwright
p=pathlib.Path("url.txt")
if p.exists(): raise SystemExit("Fresh clone required")
proc=subprocess.Popen([sys.executable,"studio.py"],env=dict(os.environ,ESL_PORT="18765"))
try:
 for i in range(100):
  if proc.poll() is not None: raise RuntimeError("startup failed")
  if p.exists() and p.read_text():break
  time.sleep(.15)
 url=p.read_text()
 assert int(url.split(":")[-1])>=18765
 def call(a):
  req=urllib.request.Request(url,data=json.dumps({"a":a}).encode(),headers={"Content-Type":"application/json"})
  data=json.load(urllib.request.urlopen(req,timeout=10))
  assert "error" not in data, data.get("error")
  return data
 assert len(call("state")["chars"])==0
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel="chrome",headless=True)
  page=b.new_page()
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.goto(url+"/#B01")
  page.wait_for_timeout(1600)
  print(page.title(),page.locator("body").inner_text()[:150])
  assert "Casting Studio" in page.title() and not errors,errors
  b.close()
 call("stop")
 assert proc.wait(10)==0
 print("PASS",url)
finally:
 if proc.poll() is None:proc.terminate()
