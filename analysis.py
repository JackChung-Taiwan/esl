from sync import *
import numpy as np,parselmouth as pm,subprocess as sp,csv,psutil,re,threading
def read(p):return json.loads(P(p).read_text('utf-8-sig'))
def ff(*args):return sp.run(['ffmpeg','-nostdin','-v','info',*args],capture_output=True,check=True)
def measure(p):
 a=ff('-i',p,'-af','loudnorm=I=-16:TP=-1:print_format=json','-f','null','-').stderr
 j=json.loads(a[a.rfind(b'{'):a.rfind(b'}')+1]);return float(j['input_i']),float(j['input_tp'])
def one(p,id,name,sex,age,url='',source='本機匯入'):
 h=sha(p);q=P('02_Voices/Normalized',h+'.wav')
 a=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_streams','-of','json',p]))['streams'][0]
 y=np.frombuffer(ff('-i',p,'-ac','1','-ar','24000','-f','f32le','-').stdout,np.float32)
 l,tp=measure(p);gain=min(-16-l,-1.4-tp,15)
 if not np.isfinite(tp):raise ValueError('無有效音量')
 ff('-y','-i',p,'-af',f'volume={gain}dB','-c:a','pcm_s24le',q)
 out,peak=measure(q)
 if peak>-1:raise ValueError('峰值')
 pitch=pm.Sound(y,24000).to_pitch(pitch_floor=90,pitch_ceiling=650).selected_array['frequency'];f=pitch[pitch>0]
 x=y[:len(y)//480*480].reshape(-1,480)
 db=10*np.log10(1e-10+np.mean(x*x,axis=1));s=np.abs(np.fft.rfft(x*np.hanning(480))).sum(0)
 dur=len(y)/24000
 dest=P('02_Voices',{'男聲':'Boys','女聲':'Girls','首頁示範':'Demo','成人':'Teachers'}.get(sex,'Unclassified'),p.name)
 if not dest.exists():shutil.copyfile(p,dest)
 v=dict(id=id,name=name,sex=sex,age=age or '未確認',url=url,source=source,file=p.name,original=str(p.resolve()),preview=str(q.resolve()),sha=h,seconds=dur,rate=int(a['sample_rate']),channels=a['channels'],format=a['codec_name'],meanHz=float(f.mean()) if len(f) else None,f0=float(np.median(f)) if len(f) else None,rangeHz=float(np.ptp(np.percentile(f,[5,95]))) if len(f) else None,pause=float(np.mean(db<max(-48,db.max()-35))),lufs=l,tp=tp,normalized=out,peak=peak,gain=gain,centroid=float(s@np.arange(len(s))*50/s.sum()),dynamic=float(np.ptp(np.percentile(db,[10,95]))),floor=float(np.percentile(db,10)),clip=float(np.mean(abs(y)>=.999)),wave=[int(100*np.max(abs(z))/np.max(abs(y))) for z in np.array_split(y,90)],accent='待人工確認',clarity='待人工確認',natural='待人工確認',license='未確認',tts_authorized=False,commercial_use_authorized=False)
 dump(P('03_Analysis/Audio_Features',id+'.json'),v);return v
def main(force=False):
 start=time.time();stats=[];done=threading.Event()
 def monitor():
  while not done.is_set():
   try:g=list(map(int,sp.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used','--format=csv,noheader,nounits']).decode().strip().split(',')))
   except:g=[None,None]
   stats.append([time.time(),psutil.cpu_percent(),psutil.virtual_memory().used,*g]);done.wait(1)
 threading.Thread(target=monitor,daemon=True).start()
 rows=list(csv.reader(open('sources.tsv',encoding='utf-8-sig'),delimiter='\t'))[1:]
 def task(r):
  p,n,sex,age,_,url=r;id,name=n.split(maxsplit=1);p=P('02_Voices/Original',P(p).name)
  if not re.fullmatch('[A-Za-z0-9_-]{1,50}',id):raise ValueError('不合法的聲音編號')
  while P('pause').exists():time.sleep(.3)
  cache=P('03_Analysis/Audio_Features',id+'.json')
  try:
   if not force and cache.exists() and read(cache)['sha']==sha(p) and P(read(cache)['preview']).exists():return
   one(p,id,name,sex,age,url)
  except Exception as e: print(p,e,flush=True)
 with cf.ThreadPoolExecutor(3) as pool:
  for i,_ in enumerate(pool.map(task,rows),1):dump('analysis_status.json',dict(done=i,total=len(rows),seconds=time.time()-start,average=(time.time()-start)/i))
 done.set();dump('08_Logs/perf'+str(int(start))+'.json',stats)
if __name__=='__main__':main()


