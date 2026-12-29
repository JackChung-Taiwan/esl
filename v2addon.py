import json,sys,subprocess as sp,base64
from pathlib import Path as P
def read2(p):return json.loads(P(p).read_text('utf-8-sig'))
def fixed():
 p=P('06_Export/ESL_Casting_Master_V2.json')
 if not p.exists():return {}
 m=read2(p)['characters']
 return {k:dict(id=x['speaker'] if k[0] in 'BG' else x['id'],style=x['style'],speaker=x['speaker'],generate=x['generate'],backup=x['backup']) for k,x in m.items()}
def expand(v):
 p=P('04_Database/v2voices.json')
 if not p.exists():return v
 m=read2('06_Export/ESL_Casting_Master_V2.json')['characters']
 for k,r in read2(p).items():
  item=m[r['name'][:3]];a=str(P(item['dir'],'preview_A.wav').resolve())
  v[k]=dict(r,original=a,preview=a,file=P(a).name,drive=None,lang='en',words='',f0=None,rangeHz=None,clip=0,floor=-50,centroid=2400,sha=item['hash']+k,reason='外師專用',pause=None,lufs=None)
 return v
def synth(k,txt,s):
 if k not in fixed() or not isinstance(txt,str) or not 1<=len(txt.strip())<=220 or txt.startswith('-'):raise ValueError('請提供 1–220 字元的英文台詞')
 p=sp.run([str(P('.v2/Scripts/python.exe').resolve()),'-B','voice_manager.py','--character',k,'--text',txt,'--style','natural'],capture_output=True,timeout=240)
 if p.returncode:raise RuntimeError('模型未就緒、未鎖定或聲音不符')
 path=P(p.stdout.decode('utf8').strip().splitlines()[-1]).resolve()
 if path.parent!=P('08_Voice_Previews').resolve() or path.suffix!='.wav':raise ValueError('輸出路徑異常')
 return dict(url='data:audio/wav;base64,'+base64.b64encode(path.read_bytes()).decode())

def unseal(data):
 b=base64.b64decode(data,validate=True)
 if len(b)>3000000:raise ValueError('過大')
 u=sp.run([str(P('.v2/Scripts/python.exe').resolve()),'-B','-c',"from makev2 import *; b=sys.stdin.buffer.read();sys.stdout.buffer.write(cipher()[0].decrypt(b[:12],b[12:],None))"],input=b,capture_output=True,timeout=20,check=True)
 return json.loads(u.stdout)
