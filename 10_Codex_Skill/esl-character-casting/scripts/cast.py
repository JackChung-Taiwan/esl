import json,sys
from pathlib import Path
c=json.loads((Path(__file__).resolve().parents[3]/'06_Export/JSON/character_registry.json').read_text('utf8'))['characters']
print(json.dumps({i:{**c[i],'check':'待補聲音' if not c[i]['voice_id'] else '核對合成與商用授權'} for i in sys.argv[1:]},ensure_ascii=False,indent=2))
