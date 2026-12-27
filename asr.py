from pathlib import Path
import sys
cfg=Path('00_App/config/asr.txt')
if not cfg.exists() or not cfg.read_text('utf-8-sig').strip():print('未指定本機 ASR，略過轉錄');sys.exit(0)
from faster_whisper import WhisperModel
from pathlib import Path
import json,time
m=WhisperModel(cfg.read_text('utf-8-sig').strip(),device='cpu',compute_type='int8',cpu_threads=5,local_files_only=True)
for p in sorted(Path('02_Voices/Original').glob('*')):
 if Path('09_Temp',p.name+'.json').exists():continue
 while Path('pause').exists():time.sleep(.5)
 try:
  seg,i=m.transcribe(str(p),beam_size=1,condition_on_previous_text=False)
  Path('09_Temp',p.name+'.json').write_text(json.dumps([i.language,' '.join(s.text for s in seg)]),'utf8')
 except Exception as e:print(e)

