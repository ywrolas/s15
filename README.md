# StudySpot Finder

依照預算、讀書氛圍與設備需求，尋找適合自己的讀書地點。

> 注意：`data/study_spots.csv` 目前是合成示範資料，僅用於測試程式流程。正式研究與交件前，必須替換為查證過的真實資料，並補上來源、查詢日期、授權及評分依據。

## 專案問題
在相同預算限制下，使用者偏好的讀書氛圍與設備條件不同，推薦排序是否會改變？權重稍微改變時，推薦結果是否穩定？

## 功能
- 依預算、區域、Wi-Fi、插座篩選。
- 依安靜、討論、明亮舒適等偏好排序。
- 使用者可調整權重。
- R 進行描述統計、基準比較與權重敏感度模擬。
- Python 提供互動介面及測試。

## 專案結構
- `app.py`：Streamlit 互動網站
- `analysis.R`：統計分析與模擬
- `test.py`：Python 功能測試
- `data/study_spots.csv`：示範資料
- `index.htm`：成果網站靜態入口
- `SKILL.md`：資料檢查 AI Skill

## Python 環境
建議 Python 3.10 或更新版本。

Windows：
```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

macOS/Linux：
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 測試
```bash
python -m unittest test.py
```

## R 分析
需安裝 R，並先安裝套件：
```r
install.packages(c("readr", "dplyr", "ggplot2"))
source("analysis.R")
```
分析會輸出區域摘要、推薦分數比較、圖表及權重敏感度結果至 `data/`。

## 評分方法
先依硬性條件篩選，再將各項偏好轉為 0 至 1 的符合程度：
`match = 1 - abs(實際評分 - 目標評分) / 5`
最後依使用者設定權重加權平均，轉成 0 至 100 分。此分數是本專題定義的排序指標，不是客觀品質或因果效果。

## 正式交件前必做
1. 以真實、可合法使用的資料替換合成資料。
2. 建立資料字典與來源／授權紀錄。
3. 由組員確認各項環境版本並建立 `renv.lock`。
4. 記錄 AI 協作、人工修改、測試輸入與實際結果。
5. 完成書面報告、簡報、影片與成果網站。
6. 建立固定交件版本並由非主要作者重新執行。

## 資料限制
目前資料為合成資料，不能支持真實店家價格、營業狀況或環境品質的結論。正式版應說明評分者、量尺、蒐集時間及缺失值處理。
