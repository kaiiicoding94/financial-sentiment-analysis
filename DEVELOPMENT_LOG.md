# 開發紀錄 (Development Log)

## 專案目標
基於 `financial-sentiment-analysis` 專案進行改良，開發一個「即時財經新聞情感分析儀表板」。

## 開發日誌

### Phase 1: 專案初始化與結構重整
- **動作**: 下載原始專案代碼。
- **分析**: 原始專案僅包含 Jupyter Notebook (`AnalysisPhase.ipynb`)，缺乏模組化與應用程式介面。
- **計畫**: 
    1. 將資料預處理與模型訓練邏輯抽離為 `src/train_model.py`。
    2. 使用 `Streamlit` 框架開發前端介面 `src/app.py`。
    3. 整合 `yfinance` 實現即時新聞抓取。

### Phase 2: 核心模型與 API 實作
- **實作**: 
    - 建立 `src/` 目錄。
    - 完成 `src/utils.py` (文本預處理)、`src/train_model.py` (模型訓練)。
    - 完成 `src/app.py` 雛形 (Streamlit 儀表板)。
- **技術決策**: 為了確保 Demo 的流暢性，使用 Logistic Regression 加上 TF-IDF 作為核心模型。

### Phase 3: 功能大升級 - 中文支援與股價整合
- **需求**: 擴充專案的創新性，加入即時新聞串接與跨語言分析能力。
- **實作細節**:
    1. **引入 `deep-translator`**: 實作 `utils.translate_to_english` 函式，自動偵測並翻譯中文內容，讓原有的英文模型可以直接應用於中文新聞。
    2. **整合 `yfinance` 歷史數據**: 在 `app.py` 中加入 `stock.history(period="6mo")` 抓取股價，並使用 `Plotly` 繪製 K 線圖 (Candlestick Chart)。
    3. **UI 優化**: 改為兩欄式佈局，上方顯示股價，下方顯示新聞列表。
    4. **台股優化**: 增加 Fallback 機制與 Google News RSS 整合，確保台股新聞抓取穩定。

### Phase 4: 高階決策功能 - 情緒儀表板
- **需求**: 單看新聞列表不夠直觀，需要一個「綜合指標」來告訴使用者現在該買還是該賣。
- **實作**:
    - 在 `app.py` 新增 `calculate_sentiment_score` 函式。
    - 使用 `Plotly Gauge Chart` 製作儀表板，視覺化市場情緒。
    - 加入「混合引擎 (Hybrid Engine)」：結合 AI 模型預測與關鍵字規則 (Rule-based)，大幅提升對特定財經術語（如「大跌」、「暴漲」）的判斷準確度。

### Phase 5: UI/UX 終極優化與功能迭代
- **視覺修復**:
    - 解決 Streamlit 在不同瀏覽器主題下文字顏色異常 (白底白字) 的問題，透過 CSS 強制全域深色字體。
    - 統一 KPI 卡片的字體大小與排版，提升專業感。
- **功能決策**:
    - **移除 WordCloud**: 為了版面整潔與資訊清晰度，決定移除文字雲，改以 Sentiment Trend Line (情緒趨勢圖) 呈現。
    - **新增 Competitor Analysis**: 加入多股票比較功能，並內建「台股五大權值」與「美股七大巨頭」清單。
    - **新增 High Sensitivity Mode**: 加入開關允許使用者濾除中性訊號，專注於多空對決。

### Final Phase: 系統測試與文件交付
- **測試**: 完成美股 (NVDA)、台股 (2330.TW) 及手動中文輸入的完整流程測試 (Happy Path Testing)。
- **文件**: 
    - 更新 `README.md`: 加入詳細的 Demo 測試場景指引。
    - 產出 `PRESENTATION.md` 與 `VIDEO_SCRIPT.md` 供報告使用。
- **狀態**: **專案開發完成 (v2.0)**。