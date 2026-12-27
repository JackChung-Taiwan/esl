from bootstrap import setup
setup()
from catalog import *
d=P('10_Codex_Skill/esl-character-casting')
def write(p,t):
 if not P(p).exists():P(p).write_text(t,encoding='utf8')
write(d/'SKILL.md',"""---
name: esl-character-casting
description: 依角色編號查詢美語外師與孩子、正式和備用音色、授權狀態，供翊華每週一句與美語專案選角。
---

用 專案根目錄中的 .venv/Scripts/python.exe 執行本技能 scripts/cast.py F03 B05 G02，替換為本次角色編號。核對輸出的原圖、年齡設定、個性、語言、口音與音色來源。照片保持原貌。正式配對僅表示選角決定，不授予合成或商業權利。
缺正式配音時回報待補，禁止自行替換。未確認合法用途時只試聽，不訓練、不合成、不公開。若使用者明確指定單集其他核准聲線，另建單集清單，不改永久配對。參閱 references/roles.md。
""")
write(d/'README.md','在本機執行 scripts/cast.py 後接角色編號，以標準輸出傳回 JSON。')
write(d/'references/roles.md','B 男孩、G 女孩、F 女外師、M 男外師。voice_id 空白是未正式配對。')
write(d/'scripts/cast.py',"""import json,sys
from pathlib import Path
c=json.loads((Path(__file__).resolve().parents[3]/'06_Export/JSON/character_registry.json').read_text('utf8'))['characters']
print(json.dumps({i:{**c[i],'check':'待補聲音' if not c[i]['voice_id'] else '核對合成與商用授權'} for i in sys.argv[1:]},ensure_ascii=False,indent=2))
""")
for n,a in zip('啟動選角系統 同步雲端素材 重新分析聲音 備份角色配對 停止選角系統'.split(),['open','sync','analyze','backup','stop']):
 j=['open','sync','analyze','backup','stop'].index(a)+1
 write(f'0{j}_{n}.bat','@echo off\ncd /d "%~dp0"\nset PYTHONUTF8=1\nset TEMP=%CD%\\09_Temp\nset TMP=%TEMP%\n.venv\\Scripts\\python.exe control.py '+a+'\nif errorlevel 1 pause\n')
write('README_繁體中文.md','''# ESL AI Casting Studio
雙擊 01 開啟 B01。先聽 ABC，再按 A、B 或 C 暫選，Ctrl+S 確認，Enter 確認並換人。1–3 試聽，空白暫停，R 重播，L 循環，方向鍵換人，Esc 停止。Ctrl+Z 復原。從匯出頁回到歷史版本。鎖定角色前先完成選角。
換聲音可輸入編號或到資料庫搜尋，手動指定前注意來源性別及年齡。設定為演出建議，非照片本人資料。試聽不代表取得合成或商用權限。
02 增量同步，03 重算，04 本機資料庫備份，05 停止。網頁雲端備份另存版本，不傳音檔。離線使用快取。來源位置可寫在 00_App/config/source.txt。初始 Drive ID 索引來自 drive.json，新檔須更新索引才能取得 ID。勿同時執行多個同步。
音高為 Praat 估算，停頓以 20 毫秒能量估算，底噪為低分位訊號代理，削波為近滿刻度占比。WPM 是辨識詞數除以有效分鐘，非口音評分。匯入檔若尚未轉錄須執行分析。人工審聽口音、失真、角色相似性與音樂。候選用有效權重相對排序，非真實機率。
''')

