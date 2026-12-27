from catalog import *
import sys,urllib.request as u,base64
from playwright.sync_api import sync_playwright
here=P.cwd();tmp=here/'09_Temp'/('isolate'+str(time.time_ns()));tmp.mkdir()
for name in ['sync.py','analysis.py','catalog.py','studio.py','inventory.json','00_App/frontend/index.html','03_Analysis/Audio_Features','09_Temp','sync_status.json','analysis_status.json']:
 src=here/name;dest=tmp/name;dest.parent.mkdir(parents=True,exist_ok=True)
 if name=='09_Temp':
  dest.mkdir()
  for p in src.glob('*.json'):shutil.copy(p,dest)
 elif src.is_dir():shutil.copytree(src,dest)
 else:shutil.copy(src,dest)
for path in ['02_Voices/Original','02_Voices/Normalized','02_Voices/Teachers']:(tmp/path).mkdir(parents=True,exist_ok=True)
run=sp.Popen([sys.executable,'studio.py'],cwd=tmp,env=dict(os.environ,CAST_TEST='4'))
for _ in range(50):
 if (tmp/'09_Temp/test4/url.txt').exists():break
 time.sleep(.3)
url=(tmp/'09_Temp/test4/url.txt').read_text()
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome');p=b.new_page()
  p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url+'/') else r.abort())
  p.goto(url+'/#B01');p.wait_for_selector('.portrait');ev=p.evaluate
  ev("change('confirm',{v:c.abc[0]})")
  result=ev("""async()=>{let v=c.voice_id;go(1,'B02');await change('replace',{i:0,v});try{await change('confirm',{v});return false}catch(e){return String(e)}}""")
  assert 'B01' in result;print(result)
  ev("go(6)")
  f=tmp/'test.flac'
  sp.run(['ffmpeg','-v','error','-i',next(P('02_Voices/Original').glob('*.wav')),'-t','2','-c:a','flac',f],check=True)
  p.locator('input[type=file]').set_input_files(str(f));p.wait_for_function("Object.keys(V).length===139");print('import',ev('Object.keys(V).length'))
  b.close()
finally:
 u.urlopen(u.Request(url,data=b'{"a":"stop"}',headers={'Content-Type':'application/json'}));run.wait(timeout=8)
