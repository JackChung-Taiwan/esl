"""Read a locked casting without publishing media or selecting fallbacks."""
from pathlib import Path
import json,hashlib,sys

def resolve(role,master='ESL_Casting_Master.json',registry='generation.local.json'):
    if not Path(master).is_file():raise ValueError('請先匯出已鎖定的 ESL_Casting_Master.json')
    data=json.loads(Path(master).read_text('utf-8-sig'))
    if data.get('version')!='2.0':raise ValueError('配對版本不符')
    rows=[r for r in data['rows'] if r['id']==role]
    if len(rows)!=1 or rows[0].get('locked') is not True or not rows[0].get('A'):
        raise ValueError(role+' 尚未鎖定正式聲音，停止生成')
    vid=rows[0]['A']
    if sum(r.get('A')==vid for r in data['rows'])!=1:raise ValueError('正式聲音重複')
    root=Path(registry).resolve()
    if not root.is_file():raise ValueError('缺本機生成授權清單，試聽檔不可代替模型')
    item=json.loads(root.read_text('utf-8-sig')).get(vid,{})
    if item.get('can_generate') is not True or item.get('type')!='local-tts' or not item.get('speaker'):
        raise ValueError(vid+' 僅供試聽或缺少已授權的 TTS 設定')
    model=root.parent/item['model']
    if not model.is_file() or model.suffix.lower() not in {'.onnx','.safetensors','.gguf','.pt','.pth'}:
        raise ValueError('找不到語音模型')
    h=hashlib.sha256()
    with model.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    if h.hexdigest()!=item['sha256']:raise ValueError('模型版本不符')
    result=dict(role=role,voice_id=vid,speaker=item['speaker'],model=str(model))
    if item.get('reference'):
        ref=root.parent/item['reference']
        if not ref.is_file() or hashlib.sha256(ref.read_bytes()).hexdigest()!=item.get('reference_sha256'):
            raise ValueError('參考聲音校驗失敗')
        if item.get('rights'):
            permission=json.loads((root.parent/item['rights']).read_text('utf-8-sig'))
            if permission['voices'].get(item['speaker'])!=item['reference_sha256']:
                raise ValueError('授權清單無對應聲音')
        result.update(reference=str(ref),reference_text=item.get('text',''))
    return result

if __name__=='__main__':
    try:print(json.dumps(resolve(*sys.argv[1:]),ensure_ascii=False))
    except (OSError,ValueError,KeyError,TypeError) as e:sys.exit(str(e))
