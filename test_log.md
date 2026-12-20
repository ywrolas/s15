# 測試紀錄

AI 環境已執行 `python -m unittest -v test.py`，12項通過（完整輸出見 results/python_test_output.txt）。此結果只支持程式單元測試與資料欄位；不代表每筆店家現況正確，也不代表 Streamlit 或 R 已實際執行。

|測試|目標|結果|
|---|---|---|
|test_real_dataset|50筆、12區、30圖書館|AI實測通過|
|test_free_budget|0元只能確認免費場所|AI實測通過|
|test_cats|已知有店貓的結果|AI實測通過|
|test_both_animals|貓狗同時存在|AI實測通過|
|test_unknown_price|未知價不得當作0|AI實測通過|
|test_unlimited|明確不限時規則|AI實測通過|
|test_weekend_budget|CE平假日價格差|AI實測通過|
|test_region|行政區篩選|AI實測通過|
|test_overnight|跨午夜營業時間|AI實測通過|
|test_closed_and_duration|公休與停留超限|AI實測通過|
|test_score|已知與缺失氛圍分數|AI實測通過|
|test_invalid_data|錯誤負價格拒絕|AI實測通過|
|R-01|Python/R分數與覆蓋率交叉核對|待組員執行|
|R-02|R表圖及敏感度總和檢核|待組員執行|
|UI-01|打開公開網址、操作篩選及資料來源|待組員執行|
|UI-02|手機介面與連結|待組員執行|
|DATA-01|人工抽查價格及店規、來源衝突|待組員填寫實際資料|

請寫實際日期、環境版本及觀察結果，附截圖／commit；非主要作者（若有）嘗試重現。
