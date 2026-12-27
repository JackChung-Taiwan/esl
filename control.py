from pathlib import Path
import sys,subprocess as sp,json,urllib.request as u,webbrowser,shutil
for exe in ['ffmpeg','ffprobe']:assert shutil.which(exe),exe
cmd=sys.argv[1]
def send(a):
 addr=Path('url.txt').read_text()
 assert addr.startswith('http://127.0.0.1:') and addr.split(':')[-1].isdigit()
 r=json.load(u.urlopen(u.Request(addr,data=json.dumps({'a':a}).encode(),headers={'Content-Type':'application/json'}),timeout=10))
 if r.get('error'):raise RuntimeError(r['error'])
 return addr,r
try:
 addr,r=send('state')
 assert 'chars' in r
except (FileNotFoundError,OSError):
 if cmd=='stop':sys.exit()
 if cmd=='open':sys.exit(sp.call([sys.executable,'studio.py','--open']))
 from catalog import *
 if cmd=='backup':backup()
 else:
  if cmd=='sync':sync()
  main(cmd=='analyze')
  sp.run([sys.executable,'-B','asr.py'],check=True)
  reload_catalog(pool())
else:
 if cmd=='open':webbrowser.open(addr+'/#B01')
 else:print(send(cmd))
