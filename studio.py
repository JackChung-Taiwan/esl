import v2addon as fx
from catalog import *
import http.server as http,webbrowser,sys,base64,mimetypes,urllib.parse as url
from bootstrap import setup
setup()
V=pool();reload_catalog(V)
mutex=threading.RLock();job=''
def background(action):
 global job,V
 try:
  if action=='sync':sync()
  main(action=='analyze')
  if not test:
   sp.run([sys.executable,'-B','asr.py'],check=True)
  with mutex:
   V=pool();reload_catalog(V)
  job='完成'
 except Exception as e:job=str(e)
def do(d):
 global job,V
 a=d['a'];s=state();k=d.get('k','B01');c=s['chars'].get(k,{});i=d.get('i',0);v=d.get('v');C=s['chars']
 if a=='synth':return fx.synth(k,d['txt'],s)
 if a=='unseal':return fx.unseal(d['data'])
 if a=='master':
  with connect() as conn:
   last=conn.execute('select max(n) from states').fetchone()[0]
  if last!=d.get('revision'):raise ValueError('選角已變動，請重整')
  rows=d['rows'];backup=d.get('backup')
  fields='abc voice_id backup_voice_id backup2 pins locked casting_status autoInfo updated_at'.split()
  current={i:{f:r.get(f) for f in fields} for i,r in C.items()}
  prev=s.get('autoSnapshot')
  undo=bool(prev and backup is None and current==prev['after'] and rows==prev['before'])
  if set(rows)!=set(C):raise ValueError('角色庫不符')
  if not undo and backup!=prev and backup!={'before':current,'after':rows}:raise ValueError('快照不符')
  taken=set()
  for i,r in rows.items():
   old=current[i]
   if set(r)!=set(fields) or len(r['abc'])!=3:raise ValueError('配對格式錯誤')
   if not undo and (old['locked'] or old['pins'] or old['voice_id'] and not old['autoInfo']) and old!=r:raise ValueError('請先解鎖或取消人工確認')
   if old!=r and not undo:
    for vid in r['abc']+[r['voice_id'],r['backup_voice_id'],r['backup2']]:
     if not vid:continue
     f=V.get(vid,{});ages=f.get('ages',[])
     if not ages or vid in s['exclude'] or f.get('sex')!=('男聲' if i[0] in 'BM' else '女聲') or not (max(ages)<18 if i[0] in 'BG' else min(ages)>=18):raise ValueError('年齡或性別不符')
   vid=r['voice_id']
   if r['locked'] and vid not in V:raise ValueError('缺少正式聲音')
   if vid and vid in taken and not undo:raise ValueError('正式聲音不可重複')
   taken.add(vid);C[i].update(r)
  s['autoSnapshot']=backup
  save(s,'master');export(s,V);return {}

 if a=='stop':threading.Thread(target=server.shutdown).start();return {}
 if a=='status':
  try:g=sp.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used','--format=csv,noheader,nounits'],timeout=2).decode()
  except:g='N/A'
  return dict(cpu=psutil.cpu_percent(),ram=round(psutil.virtual_memory().used/2**30,2),gpu=g,free=round(shutil.disk_usage('.').free/2**30),sync=read('sync_status.json'),analysis=read('analysis_status.json'),job=job)
 if a=='state':
  with connect() as conn:h=conn.execute('select n,t,action from states order by n desc limit 100').fetchall()
  for r in C.values():r['detail']=[score(r,V[x],i,s['weights']) if x else None for i,x in enumerate(r['abc'])]
  return dict(s,V=V,history=h,fixed=fx.fixed())
 if a in ['sync','analyze']:
  assert job!='工作中','已有工作';job='工作中';threading.Thread(target=background,args=(a,)).start();return {}
 if a=='pause':P('pause').touch();return {}
 if a=='resume':P('pause').unlink(missing_ok=True);return {}
 if a in ['backup','cloud','export']:
  export(s,V)
  if a!='export':backup(a=='cloud')
  return {}
 if a=='upload':
  ext=P(d['file']).suffix.lower();assert ext in ['.mp3','.wav','.m4a','.flac']
  data=base64.b64decode(d['data']);id='U'+hashlib.sha256(data).hexdigest()[:14]
  assert not any(x['sha']==hashlib.sha256(data).hexdigest() for x in V.values()),'重複音檔'
  p=P('02_Voices/Original',id+ext);p.write_bytes(data)
  x=one(p,id,P(d['file']).stem,d['sex'],d['age'],source='自行提供')
  V=pool();reload_catalog(V);return {}
 if a=='undo' or a=='restore':
  with connect() as conn:
   r=conn.execute('select data from states order by n desc limit 1 offset 1' if a=='undo' else 'select data from states where n=?',() if a=='undo' else (d['n'],)).fetchone()
  assert r,'無紀錄';s=json.loads(r[0])
  if any(v['locked'] and v['voice_id']!=s['chars'].get(i,{}).get('voice_id') for i,v in C.items()):raise ValueError('還原前請先解鎖涉及的角色')
 elif a in ['fav','exclude']:
  assert v in V
  if v in s[a]:s[a].remove(v)
  else:s[a].append(v)
 elif a=='tag':
  assert v in V;s['tags'][v]=str(d['tag'])[:300]
 elif a=='settings':
  w=d['weights'];assert len(w)==7 and min(w)>=0 and sum(w)==100
  s.update(weights=w,share=bool(d['share']))
 else:
  assert not c['locked'] or a=='lock','角色已鎖定'
  if v:
   assert v in V
   assert (k[0] in 'BG')!=(V[v]['sex']=='成人'),'成人與兒童須分開'
  if a=='edit':
   for f in 'character_name age_setting notes personality'.split():c[f]=d[f]
  elif a=='lock':
   if not c['locked'] and c['voice_id'] not in V:raise ValueError('請先確認正式聲音')
   c['locked']=not c['locked']
  elif a=='pin':
   if i in c['pins']:c['pins'].remove(i)
   else:c['pins'].append(i)
  elif a=='replace':
   assert i not in c['pins'] and v not in c['abc'] and v,'已鎖定或候選重複';c['abc'][i]=v
  elif a in ['new','rank']:
   recommend(s,V,[(k,j) for j in range(3) if j not in c['pins'] and i in (-1,j)],c['abc'][:] if a=='new' else [])
  elif a=='reserve':c.update(backup_voice_id=v,autoInfo=None,backup2=None)
  elif a=='cancel':c.update(autoInfo=None,backup2=None,backup_voice_id=None,voice_id=None,casting_status='pending' if k[0] in 'BG' else 'missing')
  elif a=='confirm':
   assert v and v in c['abc']
   for key,r in C.items():
    if key!=k and r['voice_id']==v and (not s['share'] or r['locked']):raise ValueError('此聲音已由'+key+'使用，是否改用其他聲音？')
   c.update(autoInfo=None,voice_id=v,casting_status='confirmed')
   if not s['share']:
    recommend(s,V,[(key,r['abc'].index(v)) for key,r in C.items() if key!=k and v in r['abc'] and not r['locked'] and r['abc'].index(v) not in r['pins']])
  else:raise ValueError('unknown')
  c['updated_at']=now()
 save(s,k+' '+a+' '+str(v or ''));export(s,V);return {}
class H(http.BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,b,t):
  self.send_response(200);self.send_header('Content-Type',t);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Frame-Options','DENY');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.headers.get('Host')!=host:return self.send_error(403)
  path=self.path.split('?')[0].strip('/').split('/')
  if path==['']:return self.send(P('00_App/frontend/index.html').read_bytes(),'text/html;charset=utf-8')
  try:
   a,k=path
   if a=='export' and k=='v2':
    self.send_response(200);self.send_header('Content-Type','application/octet-stream');self.send_header('Content-Disposition','attachment; filename=ESL_Casting_Backup_V2.enc');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(P('06_Export/ESL_Casting_Backup_V2.enc').read_bytes());return
   if a in ('take0','take1','take2') and V[k].get('teacher'):p=P(V[k]['original']).with_name('preview_'+'ABC'[int(a[-1])]+'.mp3')
   elif a=='photo':p=P(state()['chars'][k]['image_path'])
   elif a in ['original','preview']:p=P(V[k][a])
   else:raise ValueError
   self.send(p.read_bytes(),mimetypes.guess_type(p.name)[0] or 'audio/wav')
  except Exception:self.send_error(404)
 def do_POST(self):
  if self.headers.get('Host')!=host or self.headers.get('Origin',origin)!=origin or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
  try:
   n=int(self.headers['Content-Length']);assert 0<n<50000000
   d=json.loads(self.rfile.read(n))
   with mutex:r=do(d)
  except Exception as e:r=dict(error=str(e) or '操作失敗')
  self.send(json.dumps(r).encode(),'application/json')
import os
http.ThreadingHTTPServer.allow_reuse_address=False
for port in range(int(os.environ.get("ESL_PORT",7965 if test else 7865)),65536):
 try:server=http.ThreadingHTTPServer(('127.0.0.1',port),H);break
 except OSError:continue
host='127.0.0.1:'+str(port);origin='http://'+host
(base/'url.txt').write_text(origin)
if '--open' in sys.argv:webbrowser.open(origin+'/#B01')
server.serve_forever()


