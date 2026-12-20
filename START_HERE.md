# StudySpot Finder v2｜接下來照著做

## 1. 更新 GitHub（優先，約5–10分鐘）
1. 將 ZIP 全部解壓縮至一個**新資料夾**，不要把 ZIP 本身上傳，也不要混到舊版的外層資料夾。這次打開解壓縮完成的資料夾即可直接看見 app.py、model.py、analysis.R。
2. 開啟 https://github.com/ywrolas/s15 ，確認是自己的 repository 及 main 分支。
3. 按 Add file > Upload files，從 Windows 檔案總管將解壓縮後的所有根目錄檔案拖進去（包含資料夾 data、results、.streamlit，若拖曳資料夾不成功，按下方備案）。
4. 檢查即將上傳的路徑有 data/study_spots.csv、results/score_reference.csv 等。不要讓所有檔案平鋪在根目錄；app.py 和 model.py 必須在根目錄。
5. Commit changes，訊息可填 Update to real Taipei data and preference filters v2。若 GitHub 允許選擇，直接 commit 到 main。
6. 之前的同名根目錄檔案會更新；若之前有舊 docs 資料夾，保留作歷史紀錄或確認後移除過時副本，不要刪除額外的個人紀錄。保留 GitHub 歷史。

**上傳資料夾備案**：例如 data 已存在，先點進 GitHub 的 data 資料夾，再 Add file > Upload files，選擇新資料夾 data 中的兩個 CSV；results 同理。若某資料夾還不存在，根目錄 Add file > Create new file，名稱輸入 results/score_reference.csv，貼上該檔完整文字再 Commit；其後能在資料夾下 Upload files。對 .streamlit/config.toml 可直接用 Create new file，若略過此檔，功能正常但使用預設主題。

## 2. 更新／部署 Streamlit
若之前已成功公開：不用重新建立 app。GitHub commit 後回到你自己的 .streamlit.app 網址等更新（依賴變動可能多等幾分鐘）。確保新頁標題「今天，想在哪裡讀書？」以及「50 筆真實地點」；若沒有更新可以在 Streamlit Cloud 的 My apps 點三個點 > Reboot。
若還沒部署：開 https://share.streamlit.io/ → 使用 GitHub 登入 → Create app / Yup, I have an app → repo ywrolas/s15、branch main、main file app.py → Advanced settings 選 Python 3.12（若提供）→ Deploy。成功後複製**實際**網址，手機用行動網路／無痕視窗測試，確認公開分享設定。不要使用假網址。

## 3. 在電腦本機測試（不需要重新安裝 Python）
打開新版資料夾，點檔案總管網址列、輸入 cmd、Enter。
在黑色視窗逐行輸入：
```cmd
dir
py -3.12 -m unittest -v test.py
py -3.12 export_reference.py
```
確認 dir 看得到 app.py、analysis.R，測試顯示 OK。
若只想從既有 Streamlit Cloud 驗證介面，無需本機啟動。
如果想在本機啟動新版，使用同一個已安裝的 Python 3.12 虛擬環境：在舊 CMD 停止舊網站（Ctrl+C），在其 .venv312 已啟用狀態下 cd /d "新版資料夾完整路徑"，再執行 python -m streamlit run app.py。也可在新版資料夾建立新 venv，但需再安裝套件，通常不必。

測試網站（記錄自己實際結果，而非照抄）：
- 預算0元：確認符合清單只有免費圖書館；若顯示候選，應明確說價格待確認。
- 選店貓：確認符合清單真的標示店貓為「是」。
- CE 天母店：預算200，週三可選，星期六則依250參考價排除。
- 切換安靜、多人討論，確認分數和排序有變。
- 星期一選雪咖啡並指定到訪時間，常態公休應被排除。
- 查看一筆資料來源、地圖及未知提示。

## 4. RStudio（不必重新安裝套件）
1. 開 RStudio，File > Open File，選取新版資料夾內 analysis.R。
2. 上方選單 Session > Set Working Directory > To Source File Location。
3. 在 Console 輸入 getwd()，確認最後是新版資料夾，且 data/study_spots.csv 存在。
4. 在 Console 輸入 source("analysis.R") 並 Enter。
5. 若成功顯示 Python/R cross-check passed 和 Complete，results 資料夾會出現 area_summary.csv、missingness.csv、score_comparison.csv、weight_sensitivity.csv、兩張 PNG 及 R_session.txt。這些是真正執行後的結果。
6. 透過 GitHub 的 results 資料夾再上傳這些 R 產生的檔案並 Commit。截圖 Console 結果，補上 test_log.md。

## 5. 老師指定成果首頁
index.htm 是可靜態瀏覽的首頁，不是 Streamlit 後端。開啟此檔的編輯器，搜尋「待補」及 STREAMLIT_URL，填入真實公開網址、實際組員與分工、報告、簡報、影片等實際連結。FileZilla 使用老師提供的帳密和連線設定，將完成的首頁與需要的公開成果放至本組伺服器根目錄；勿公開密碼。依老師最新教學確認。不要把未完成的模板稱作正式成果。
老師指引：
https://hmwu.idv.tw/web/teaching/115-1/StatSoftware/115-1_StatSoft_FinalProject_Guidelines_v1.1.pdf
FileZilla：
https://infostat.nccu.edu.tw/StatSoft115/filezilla.htm
