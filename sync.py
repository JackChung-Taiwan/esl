from pathlib import Path as P
import shutil,hashlib,json,time,concurrent.futures as cf
from PIL import Image
def source():
 cfg=P('00_App/config/source.txt')
 if not cfg.exists() or not cfg.read_text('utf-8-sig').strip():raise ValueError('請設定 00_App/config/source.txt')
 p=P(cfg.read_text('utf-8-sig').strip())
 if not p.is_absolute() or not p.is_dir():raise ValueError('請檢查來源資料夾')
 return p
folders=dict(zip('BGFM','B_Boys G_Girls F_Female_Teachers M_Male_Teachers'.split()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):
 p=P(p);tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
 for j in range(50):
  try:tmp.replace(p);return
  except PermissionError:time.sleep(.05)
 tmp.replace(p)
def setup_dirs():
 for folder in ['09_Temp','08_Logs']:P(folder).mkdir(exist_ok=True)
 for k,v in {'00_App':'frontend backend config','01_Characters':'Thumbnails '+' '.join(folders.values()),'02_Voices':'Original Boys Girls Teachers Demo Normalized Unclassified','03_Analysis':'Audio_Features Character_Profiles Voice_Profiles Recommendations','04_Database':'Backup','06_Export':'CSV JSON Reports','07_Models':'','08_Logs':'','10_Codex_Skill/esl-character-casting':'scripts references'}.items():
  for f in v.split(' '):P(k,f).mkdir(parents=True,exist_ok=True)
def sync():
 setup_dirs()
 src=source()
 assert (src/'02_原始聲音/aud').is_dir(),'離線'
 ids={n:[i,t,z] for n,i,t,z in json.loads(P('drive.json').read_text('utf-8-sig'))}
 old=P('inventory.json');data=json.loads(old.read_text('utf8')) if old.exists() else {}
 jobs=[(src/'02_原始聲音/sources.tsv',P('sources.tsv'))]
 for d in src.iterdir():
  if d.name[0] in folders and '｜' in d.name:
   jobs.extend((p,P('01_Characters',folders[d.name[0]],p.name)) for p in d.glob('*.png'))
 jobs.extend((p,P('02_Voices/Original',p.name)) for p in (src/'02_原始聲音/aud').iterdir() if p.suffix.lower() in ['.mp3','.wav','.flac','.m4a'])
 def get(job):
  p,q=job
  for i in range(3):
   try:
    st=p.stat();fid,t,z=ids.get(p.name,[None,None,None]);old=data.get(p.name,{})
    if old.get('mtime')==st.st_mtime_ns and old.get('id')==fid and old.get('time')==t and q.exists() and sha(q)==old['sha']:return 0
    tmp=P('09_Temp',p.name);shutil.copyfile(p,tmp);assert tmp.stat().st_size==st.st_size and sha(tmp)==sha(p)
    if p.suffix.lower()=='.png':
     with Image.open(tmp) as im:
      im.load(); im.thumbnail((256,384));im.save(P('01_Characters/Thumbnails',p.name))
     P('05_Selected',p.stem).mkdir(parents=True,exist_ok=True)
    if q.exists():shutil.copyfile(q,P('09_Temp',sha(q)+q.suffix))
    tmp.replace(q);P('09_Temp',p.name+'.json').unlink(missing_ok=True);data[p.name]=dict(id=fid,time=t,mtime=st.st_mtime_ns,sha=sha(q),path=str(q.resolve()),bytes=st.st_size);return 1
   except Exception as e:
    if i==2:print(p,e);return -1
    time.sleep(1)
 with cf.ThreadPoolExecutor(6) as pool:
  result=[]
  for x in pool.map(get,jobs):
   result.append(x);dump('sync_status.json',dict(done=len(result),total=len(jobs),changed=result.count(1),errors=result.count(-1),time=time.ctime()))
 dump('inventory.json',data)
if __name__=='__main__':sync()


