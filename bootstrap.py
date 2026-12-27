from sync import setup_dirs,dump,P
def setup():
 setup_dirs()
 for n,v in [('inventory',{}),('drive',[]),('analysis_status',dict(done=0,total=0,seconds=0,average=0)),('sync_status',dict(done=0,total=0,changed=0,errors=0,time='尚未同步'))]:
  if not P(n+'.json').exists():dump(n+'.json',v)
