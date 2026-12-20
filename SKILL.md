# Skill：StudySpot CSV 資料品質檢查

## 用途
在執行 StudySpot Finder 推薦與 R 分析前，檢查地點資料是否具備必要欄位、合理範圍及唯一識別。

## 使用時機
每次新增、修改或更新 `data/study_spots.csv` 後執行。

## 輸入
CSV 至少包含：name, area, type, price_min, price_max, quiet, lighting, comfort, wifi, outlet, discussion。

## 步驟
1. 檢查必要欄位是否存在。
2. 檢查地點名稱是否重複。
3. 檢查價格不得為負，且最低價格不得高於最高價格。
4. 檢查 quiet、lighting、comfort、discussion 是否介於 0 到 5。
5. 檢查 wifi、outlet 是否為 0 或 1。
6. 輸出錯誤列與欄位，不可自行猜測或填補真實資料。

## 輸出
通過／未通過、錯誤欄位、錯誤列及建議人工確認事項。

## 禁止事項
- 不得捏造價格、營業時間、插座或 Wi-Fi 資訊。
- 不得把缺失值自動當成 0 分。
- 不得把合成示範資料稱為實際調查。
- 不得只因程式成功執行就宣稱資料正確。

## 驗證方式
使用兩組資料測試：
- 正常資料：應通過欄位、價格、分數範圍檢查。
- 異常資料：加入重複地點名稱或負價格，應回報錯誤並停止分析。
