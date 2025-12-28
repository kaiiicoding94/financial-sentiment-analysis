# Change: Add Historical Sentiment Trend Analysis

## Why
目前的情緒趨勢圖僅顯示過去 7 天的資料，且不保存歷史記錄。使用者無法追蹤長期情緒變化趨勢，也無法分析情緒與股價的相關性。新增歷史情緒趨勢功能可以：
- 追蹤 30/60/90 天的情緒變化
- 發現情緒與股價的潛在關聯
- 支援更深入的投資決策

## What Changes
- **NEW**: 建立 SQLite 資料庫儲存每日情緒分數
- **NEW**: 新增歷史趨勢頁籤 (Historical Trend Tab)
- **NEW**: 情緒 vs 股價對比圖表
- **MODIFIED**: 每次查詢時自動儲存當日情緒分數
- **NEW**: 資料匯出功能 (CSV)

## Impact
- **Affected specs**: sentiment-analysis, data-persistence (new)
- **Affected code**: 
  - `src/app.py` - 新增歷史趨勢 Tab
  - `src/database.py` (NEW) - SQLite 資料庫操作
  - `data/sentiment_history.db` (NEW) - 本地資料庫檔案
- **Storage**: 每日每股票約 100 bytes，一年約 36KB/股票
- **Performance**: 讀取歷史資料 <100ms
