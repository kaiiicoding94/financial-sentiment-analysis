# Presentation — AI Financial Sentinel

## Slide 1: 封面
- **專案名稱**：AI Financial Sentinel — 即時財經情緒分析儀表板
- **團隊**：陳劭奇 / 黃子軒 / 黃凱誠
- **日期**：2025/12/17

## Slide 2: 專案目標
- **目標**：建立一套能即時抓取財經新聞並判斷新聞情緒（Positive / Neutral / Negative）的應用，提供快速且可視化的市場訊號。
- **應用價值**：
    - 降低資訊過載，協助投資人快速掌握新聞情緒。
    - 結合股價與新聞情緒，提供可操作的市場觀察指標。

## Slide 3: 系統總覽
- **資料來源**：
    - 訓練資料：專案內 Data（Financial Phrasebank 相關句庫）。
    - 即時資料：Google News RSS（關鍵字搜尋）與 `yfinance` 取得股價。
- **處理流程**：
    - 預處理：NLTK（斷詞、去停用詞、詞形還原）。
    - 翻譯：`deep-translator`（GoogleTranslator）用於中文標題翻譯以利 FinBERT 分析。
    - 特徵：TF-IDF（供 Legacy 模型使用）。
- **模型**：
    - 混合引擎（Hybrid）：Rule-based 關鍵字字典 + Legacy ML (TF-IDF + Logistic Regression) + FinBERT（Transformer）
    - 模型檔案位置：`models/sentiment_model.pkl`, `models/tfidf_vectorizer.pkl`

## Slide 4: 混合情緒判定（實作細節）
- **Rule-Based（字典）**：針對財經常見正/負向關鍵詞做快速判斷（關鍵字優先）。
- **FinBERT**：使用 `ProsusAI/finbert` 作為 Transformer 分析器（提供高品質語境理解）。
- **Legacy ML**：TF-IDF 向量化後以 Logistic Regression 做為備援與速度優先選擇。
- **翻譯 + Hybrid**：中文新聞先翻成英文，再由 FinBERT 與 Legacy 做比較，最終在 `get_hybrid_sentiment` 決定最終標籤與來源。

## Slide 5: 前端功能概覽（Streamlit）
- 主頁面（Stock Dashboard）
    - 輸入股票代碼（美股或台股，例：AAPL、2330.TW）
    - 即時抓取新聞列表（近 7 天）並逐條判斷情緒
    - KPI 卡片：當前股價、新聞量、AI 信號、Sentiment Score
    - 圖表：K 線圖（Plotly）、情緒儀表（Gauge）、日常情緒趨勢折線
    - 新聞分頁與來源篩選（Pagination、Publisher filter）
- 歷史頁（Historical Trend）
    - 從資料庫讀取每日情緒紀錄並呈現趨勢、統計量、匯出 CSV
- 競品比較與開發者工具（包含 FinBERT 測試、模型選擇、主題切換）

## Slide 6: 使用流程 Demo（簡要）
1. 使用者輸入代碼並選擇模型（FinBERT 或 Legacy）。
2. 系統抓取新聞並翻譯（必要時），進行混合判定。
3. 顯示新聞清單、情緒標籤、指標與圖表；可切換深色/淺色主題。

## Slide 7: 成果與觀察
- 系統能在短時間內呈現新聞情緒分布（positive/neutral/negative）。
- 以關鍵字規則過濾可快速識別強烈情緒訊號；FinBERT 在語境理解上提升命中率。
- 已支援將每日情緒儲存至資料庫，方便後續回測與趨勢分析。

## Slide 8: 挑戰與未來改進
- 挑戰：資料偏斜（大量 neutral）、諷刺/隱晦語句難辨、多語混合處理成本。
- 未來計畫：
    - 強化 FinBERT 快取與批次推論以加速處理。
    - 擴充事件偵測（重大財報、法說會、公告等）與情緒強度量化。
    - 加入歷史情緒視覺化（時間序列分析、回測策略指標）。

## Slide 9: 如何執行
- 開發環境：Python 3.13，依賴請參考 `requirements.txt`。
- 啟動應用：
```powershell
streamlit run src/app.py
```

---

（可在簡報中插入應用截圖、範例新聞與情緒判定示例）
