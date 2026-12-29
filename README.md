# ESL AI Casting Studio V2.0

本機安裝預設為空白庫。教師版加密載入固定選角及三種情境，原音不得再散布。自訂台詞限已配置本機模型與授權主檔的工作站。鎖定後須先解鎖才可更換。公開程式碼不含私人模型、主檔及通行碼。

# ESL AI Casting Studio V1.0

在 Windows 本機為美語教材挑選角色及聲音。公開版保留原介面與程式，首次安裝為空白資料庫。照片、試聽音檔、個人配對、雲端索引及模型須自行提供。

## 安裝與啟動

1. 安裝 64 位元 Python 3.11，確認終端機能執行 `py -3.11` 或在沒有 py 啟動器時執行 `python`。安裝 FFmpeg，確認 ffmpeg 和 ffprobe 都在 PATH。
2. 下載並解壓縮本專案至可寫入的獨立資料夾，雙擊 **00_Setup.bat**。首次連網安裝 requirements.txt 到專案 .venv。
3. 雙擊 **01_啟動選角系統.bat**。預設開啟 http://127.0.0.1:7865/ ，連接埠被佔用會順延，實際網址見 url.txt。僅供本機使用。用 **05_停止選角系統.bat** 停止。
4. 可選驗收。在全新副本安裝完成且尚未啟動時，使用已安裝 Chrome 的電腦執行 `.venv\Scripts\python.exe smoke.py`。測試使用 18765 起的獨立連接埠。test.py、extra.py 和 finalize.py 供原開發環境驗收使用，依賴特定資料，不應對正式資料執行。

## 選角工作台

首頁總覽顯示進度，分頁可瀏覽男孩、女孩、女外師、男外師、全部聲音、收藏與已確認角色。AI 角色選角提供 A/B/C 推薦與試聽，按 1、2、3 試聽，A、B、C 暫選，Ctrl+S 確認。可手動指定聲音。雲端同步、匯出與備份、系統設定另有獨立分頁。CPU 與 RAM 由 psutil 讀取，GPU 需要 nvidia-smi。推薦為相對排序，仍須人工聽辨並確認用途授權。

## Google Drive 與素材

透過 Google Drive 電腦版登入並將素材設為離線可用，也可選純本機資料夾。將 00_App/config/source.example.txt 複製為同目錄 source.txt，填入素材根目錄的絕對路徑，不填分享網址。程式透過檔案系統讀取，毋須提供 OAuth 金鑰。可選的 drive.example.json 複製至專案根目錄 drive.json，每筆依序填檔名、Drive ID、修改時間及大小。僅供本機索引。

在素材根目錄安排以下資料，分隔符號為全形直線。

- B｜男孩、G｜女孩、F｜女外師、M｜男外師，分別放 B01.png 至 B10.png、G01.png 至 G10.png、F01.png 至 F15.png、M01.png 至 M10.png。
- 02_原始聲音/aud 放 MP3、WAV、M4A 或 FLAC。將 00_App/config/sources.example.tsv 複製成 02_原始聲音/sources.tsv，使用 UTF-8 與 Tab 分欄。例如

```tsv
檔案	角色	分類	設定年齡	秒數	來源
aud/001.wav	001 Alex	男聲	6-8 歲	5	自行提供
```

雙擊 02_同步雲端素材.bat 增量同步。也可在聲音庫直接匯入音檔。需轉錄時在虛擬環境安裝 requirements-asr.txt，依 asr.example.txt 建立同目錄 asr.txt 填入本機模型路徑，再用 03_重新分析聲音.bat。未完成英文辨識時推薦可能不足。勿同時執行多個同步。

## 備份與還原

04_備份角色配對.bat 建立本機資料庫備份。匯出與備份頁可回到歷史版本。雲端備份會寫入配置的同步資料夾，操作前確認存取權限。完整備份請停機後另存整個專案及素材來源。手動還原請停機並先備份現況，使用同版本的 04_Database/Backup 內資料庫副本還原為 04_Database/casting.db，同時還原同批照片、聲音、分析、索引與設定。移機後重建 .venv 並更新來源路徑。

## 程式架構與擴充

- 00_App/frontend/index.html 負責畫面、試聽及鍵盤操作。studio.py 提供本機 HTTP 服務，control.py 對應 Windows 啟動與維護指令。
- sync.py 管理來源與增量校驗，analysis.py 和 asr.py 負責音訊分析與轉錄。catalog.py 管理 SQLite 歷史、推薦、匯出與備份。
- 05_Selected 和 06_Export 保存選角結果，10_Codex_Skill 內含選角技能。可從匯出 JSON 接下游製作，新增分類時一併調整同步、推薦及介面。
- 公開提交採 .gitignore 白名單。請勿強制加入私人資料或把真實憑證寫入範本。

## 一鍵自動配對與鎖定 2.0

網頁版開啟教師素材庫後，在首頁選「AI 自動配對20位小朋友」。先看照片、試聽 A／B／C，再按「確認全部並鎖定」。勾選「完成後直接鎖定」會略過預覽。按「復原上一次自動配對」可還原一次，若隨後已人工調整，會停止復原以保留編輯。要換人請在角色頁先解鎖，人工確認的選擇還須取消確認。固定候選需先解除固定。

首選以 Hungarian 全域最大權重計算。已鎖定及人工正式配對保留，沒有年齡、性別不符、年齡區間不交集或無法分析的錄音不會硬配。備用可跨角色共用。權重依序為年齡 25、個性 20、清晰度 15、美式發音 20、節奏 10、品質 10。只用可測項目重新加權。音量起伏、停頓、削波是估計指標，分數不代表口音正確率。美式發音請人工核聽。未使用付費或遠端模型。

網頁程式在 web/index.html，教師包僅沿用 Pages 現有的加密檔。瀏覽器教師選擇以原有 IndexedDB 加密保存，教師通行碼不會跨機同步選擇。匯出 ESL_Casting_Master.json 或 CSV，在相同版本、相同素材庫的另一台電腦匯入。這些檔案是明文私人設定，請勿放進公開版控。相對路徑為素材識別用的虛擬路徑，未內嵌素材。桌面與網頁的素材編號不同，需以私人對照表連接生成流程。

### 影片製作共用入口

六種影片流程都能在 Python 引用 from casting_voice import resolve，呼叫 resolve("B01", "ESL_Casting_Master.json", "generation.local.json")。只讀鎖定 A。不自動改用 B、C 或預覽。以正式聲音 ID 為私人清單的鍵，每筆需有 type 為 local-tts、can_generate 為 true、speaker、model、sha256，可附 reference、reference_sha256、rights、text。檔案路徑相對清單位置或為絕對路徑。需自行具備合法授權與相容推論引擎，模組只解析設定和核對雜湊。沒有模型或缺授權即停止。
