from catalog import *
from collections import Counter


V=pool()

s=state();init(s,V);export(s,V)
chars=s['chars'];abc=[a for c in chars.values() for a in c['abc'] if a]

for k,v in V.items():
 dump(P('03_Analysis/Voice_Profiles',k+'.json'),v)
 with __import__('soundfile').SoundFile(v['preview']) as f:assert len(f)>0
 assert sha(P(v['original']))==v['sha']
for k,c in chars.items():
 dump(P('03_Analysis/Character_Profiles',k+'.json'),c)
 if k[0] in 'BG':
  if not all(c['abc']):continue
  dump(P('03_Analysis/Recommendations',k+'.json'),[dict(id=x,score=score(c,V[x],i,s['weights'])) for i,x in enumerate(c['abc'])])
report=dict(照片=len(chars),原音=len(V),總候選=len(abc),不重複候選=len(set(abc)),原音分類=Counter(v['sex'] for v in V.values()),排除=Counter(v['reason'] for v in V.values() if v['reason']),正式配對=sum(bool(c['voice_id']) for c in chars.values()),分析=read('analysis_status.json'))
dump('06_Export/Reports/盤點.json',report)
print(report)
