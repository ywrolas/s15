---
name: studyspot-data-audit
description: Validate the StudySpot Finder dataset and audit uncertain source claims before releasing a new version.
---
# StudySpot 資料品質檢查技能
## 適用情況
新增真實地點、修改價格、時間、設備或氛圍欄位之後；推薦結果有疑問時。

## 輸入
data/study_spots.csv、來源 URL、欄位定義 data_dictionary.md；不接受只靠店名猜測資料。

## 步驟
1. 核對名稱地址、行政區與來源；重複或已知歇業的場所不得混入。
2. 核對價格品項與年份；不能以均消、猜測或不同分店菜單假冒最低消費。
3. 核對設備、動物與限時；來源未提及標未知，寵物友善不等於店貓店狗。
4. 依公開資訊編碼氛圍：1正向證據、0明確不符、空白未知。保留理由與來源。
5. 執行 python model.py 和 python -m unittest -v test.py，檢查正常及錯誤案例。
6. 人工抽查來源；R 重算核對結果。記錄修正、執行日期、人工決策、commit。

## 輸出
資料品質通過／未通過、缺失欄位、來源衝突、改動、測試結果，未查證部分必須列明。

## 兩個實際可重跑案例
- 正常：v2 50 筆資料，檢查欄位、唯一性、日期、範圍、12區覆蓋；模型已通過（results/python_test_output.txt 的 test_real_dataset）。
- 異常：測試建立一列 cost_weekday=-1 的暫存資料；必須拒絕（test_invalid_data 已通過，錯誤資料沒有寫回正式 CSV）。 
上述為 AI 執行紀錄，組員需自行依技能再使用並保存自己的提示、實際輸入/輸出、採納原因及 commit；不能把 AI 自動測試當成人工覆核。
