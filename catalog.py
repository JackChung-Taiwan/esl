from analysis import *
import sqlite3,os,datetime
from scipy.optimize import linear_sum_assignment
test=os.getenv('CAST_TEST','')
base=P('09_Temp/test'+test if test else '.')
for x in '04_Database/Backup 06_Export/CSV 06_Export/JSON 06_Export/Reports 05_Selected'.split(): (base/x).mkdir(parents=True,exist_ok=True)
db=base/'04_Database/casting.db'
def now():return datetime.datetime.now().isoformat(timespec='microseconds')
def connect():
 c=sqlite3.connect(db,timeout=20);c.execute('create table if not exists states(n integer primary key,t text,action text,data text)');return c
def state():
 with connect() as c:
  r=c.execute('select data from states order by n desc limit 1').fetchone()
  return json.loads(r[0]) if r else dict(chars={},fav=[],exclude=[],share=False,weights=[25,20,15,15,10,10,5],tags={})
def save(s,act):
 with connect() as c:c.execute('insert into states(t,action,data) values(?,?,?)',(now(),act,json.dumps(s,ensure_ascii=False)))
def pool():
 inv=read('inventory.json');vs={};seen=set()
 for p in sorted(P('03_Analysis/Audio_Features').glob('*.json')):
  v=read(p);id=v['id'];a=P('09_Temp',v['file']+'.json')
  lang,words=read(a) if a.exists() else ('待確認','')
  age=list(map(int,re.findall('[0-9]+',v['age'])))
  why=next((z for b,z in [(v['sex'] not in ['男聲','女聲'],'示範或分類未定'),(v['sha'] in seen,'重複'),(not age or min(age)>12 or max(age)<6,'年齡待核對或非目標'),(lang!='en','語言 '+lang),(not v['f0'] or v['clip']>.01 or v['floor']>-23,'品質待查'),(bool(re.search('peppa|sponge|mickey|elsa|cartoon|dialogue|frosty',v['name'],re.I)),'角色或對話待核對')] if b),'')
  seen.add(v['sha']);wpm=round(60*len(words.split())/max(.1,v['seconds']*(1-v['pause'])))
  v.update(reason=why,lang=lang,wpm=wpm,words=words,ages=age,duplicate=why=='重複',drive=inv.get(v['file'],{}).get('id'),style=('活潑' if (v['rangeHz'] or 0)>160 else '沉穩')+(' 清亮' if v['centroid']>2650 else ' 柔和'))
  vs[id]=v
 import v2addon
 return v2addon.expand(vs)
def score(c,v,i,w):
 f=v['f0'] or 220;r=v['rangeHz'] or 0
 a=list(map(int,re.findall('[0-9]+',str(c['age_setting'])))) or [9]
 age=max(0,1-abs(np.mean(a)-np.mean(v['ages'] or [30]))/8) if v['ages'] else None
 target=[110,200,155][i]+(20 if '活潑' in str(c['personality']) else 0)
 style=max(0,1-abs(r-target)/350-abs(v['wpm']-[155,185,165][i])/500-max(f-300,0)/300)
 quality=max(0,1-v['clip']*15-max(0,v['floor']+50)/60)
 vals=[age,style,None,None,None,quality,min(1,abs(f-245)/100+abs(v['centroid']-2400)/4000)]
 return [round(100*sum(x*y for x,y in zip(w,vals) if y!=None)/max(1,sum(x for x,y in zip(w,vals) if y!=None)),1),vals]
def recommend(s,V,slots,avoid=()):
 for group in 'BG':
  tasks=[(s['chars'][k],i) for k,i in slots if k.startswith(group)]
  if not tasks:continue
  used={c['voice_id'] for c in s['chars'].values()} if not s['share'] else set()
  vs=[v for v in V.values() if not v['reason'] and v['sex']==('男聲' if group=='B' else '女聲') and v['id'] not in used|set(s['exclude'])]
  if not vs:continue
  for c,i in tasks:c['abc'][i]=None
  taken={a for c in s['chars'].values() for a in c['abc']}
  def rank(c,i,v):return score(c,v,i,s['weights'])[0]-100*(v['id'] in taken)-200*(v['id'] in avoid)
  rows,cols=linear_sum_assignment([[-rank(c,i,v) for v in vs] for c,i in tasks])
  for r,j in zip(rows,cols):
   c,i=tasks[r];c['abc'][i]=vs[j]['id']
  for c,i in tasks:
   if not c['abc'][i]:c['abc'][i]=max((v['id'] for v in vs if v['id'] not in c['abc']),key=lambda a:rank(c,i,V[a]),default=None)
def init(s,V):
 inv=read('inventory.json');todo=[]
 for g,lst in zip('BGFM',['Alex Liam Noah Owen Ethan Kai Leo Finn Max Ben','Ella Mia Lily Ava Chloe Zoe Nora Lucy Sophie Ivy','Anna Rose Emma Grace Hope Helen Nina Molly Lucy Iris Kate Hannah Zoe Ella May','Jack Dan Ben Max Peter Luke Sam Henry Tom Leo']):
  for j,name in enumerate(lst.split(),1):
   k=f'{g}{j:02}'
   if test=='4' and k not in ['B01','B02','G01','G02']:continue
   if k in s['chars'] or k+'.png' not in inv:continue
   m=inv[k+'.png'];kid=g in 'BG'
   s['chars'][k]=dict(character_id=k,character_name=name,category=dict(B='boy',G='girl',F='female_teacher',M='male_teacher')[g],image_path=m['path'],image_drive_id=m['id'],voice_id=None,backup_voice_id=None,language='en-US',accent_verified=False,age_setting='6-12' if kid else '20-30',personality=['聰明好奇','活潑開朗','沉穩自然'][j%3:j%3+1],casting_status='pending' if kid else 'missing',locked=False,abc=[None]*3,pins=[],notes='',updated_at=None)
   if kid:todo.extend((k,i) for i in range(3))
 recommend(s,V,todo)
 if s['chars']!=state()['chars']:save(s,'建立候選')
def export(s,V):
 out=base/'06_Export';chars={};rec=[]
 for k,c in s['chars'].items():
  v=V.get(c['voice_id'],{});b=V.get(c['backup_voice_id'],{})
  x=dict(c,voice_name=v.get('name'),voice_path=v.get('original'),voice_drive_id=v.get('drive'),backup_path=b.get('original'),voice_source=v.get('source'),license_status='unverified',tts_authorized=False,commercial_use_authorized=False)
  import v2addon
  f2=v2addon.fixed().get(k)
  if f2 and c['locked'] and c['voice_id']==f2['id']:x.update(tts_authorized=True,license_status='V2',commercial_use_authorized=k!='F03')
  chars[k]=x
  for i,a in enumerate(c['abc']):
   if a:rec.append(dict(role=k,version='ABC'[i],id=a,name=V[a]['name'],detail=score(c,V[a],i,s['weights'])))
  dest=base/'05_Selected'/k;dest.mkdir(exist_ok=True)
  if (dest/(k+'_profile.json')).exists() and read(dest/(k+'_profile.json'))!=x:
   dest.rename(base/'04_Database/Backup'/(k+str(time.time_ns())));dest.mkdir()
  if v:
   for suffix,p in [('.png',c['image_path']),('_voice_original'+P(v['original']).suffix,v['original']),('_voice_preview.wav',v['preview']),('_backup_voice.wav',b.get('preview'))]:
    if p and not (dest/(k+suffix)).exists():shutil.copyfile(p,dest/(k+suffix))
   for ext in ['json','txt']:dump(dest/(k+'_profile.'+ext),x)
 dump(out/'JSON/character_registry.json',dict(version='2.0',characters=chars))
 for f,r in [('角色聲音配對總表',list(chars.values())),('兒童角色推薦ABC',rec),('全部聲音分析報告',list(V.values())),('待補聲音清單',[x for x in chars.values() if not x['voice_id']])]:
  with open(out/'CSV'/('ESL_'+f+'.csv'),'w',encoding='utf-8-sig',newline='') as a:
   w=csv.DictWriter(a,fieldnames=list(dict.fromkeys(k for z in r for k in z)) if r else ['character_id']);w.writeheader()
   for row in r:w.writerow({k:("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v) for k,v in row.items()})
 (out/'Reports/ESL_角色選角進度.html').write_text('<meta charset=utf-8><h1>美語角色選角進度</h1>'+''.join('<p>'+k+'　'+str(c['voice_id'] or '待選')+'</p>' for k,c in chars.items()),'utf8')
def backup(cloud=False):
 stamp=str(time.time_ns())
 with connect() as c,sqlite3.connect(base/'04_Database/Backup'/(stamp+'.db')) as b:c.backup(b)
 if cloud:
  parent=source()/'AI_Casting_Studio'
  for name in ('01_角色聲音配對表','02_已確認角色','03_角色設定JSON','04_聲音分析報告','05_歷史版本'):(parent/name).mkdir(exist_ok=True,parents=True)
  if cloud=='init':return
  out=base/'06_Export'
  for p in out.rglob('*.*'):
   if p.suffix not in ('.json','.csv','.html'):continue
   sub='03_角色設定JSON' if p.suffix=='.json' else '04_聲音分析報告' if '分析' in p.name else '01_角色聲音配對表'
   shutil.copyfile(p,parent/sub/(stamp+'_'+p.name))
  for p in (base/'05_Selected').glob('*/*_profile.json'):shutil.copyfile(p,parent/'02_已確認角色'/(stamp+p.name))
  shutil.copyfile(out/'JSON/character_registry.json',parent/'05_歷史版本'/(stamp+'.json'))

def reload_catalog(V):
 s=state()
 init(s,V)
 gaps=[(k,i) for k,c in s['chars'].items() if k[0] in 'BG' and not c['locked'] and not c['voice_id'] for i,x in enumerate(c['abc']) if not x and i not in c['pins']]
 if gaps:
  recommend(s,V,gaps)
  if s!=state():save(s,'補齊空缺候選')
 export(s,V)
