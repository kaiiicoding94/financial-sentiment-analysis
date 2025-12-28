## 1. Database Setup
- [x] 1.1 Create `src/database.py` with SQLite connection
- [x] 1.2 Define schema: `sentiment_history(ticker, date, score, pos_count, neg_count, neu_count)`
- [x] 1.3 Implement `save_daily_sentiment()` function
- [x] 1.4 Implement `get_sentiment_history(ticker, days)` function

## 2. Data Collection
- [x] 2.1 Modify `app.py` to save sentiment after each stock query
- [x] 2.2 Add deduplication logic (one record per ticker per day)

## 3. UI - Historical Trend Tab
- [x] 3.1 Add new "📅 Historical Trend" tab in main view
- [x] 3.2 Create date range selector (30/60/90 days)
- [x] 3.3 Display sentiment trend line chart
- [x] 3.4 Add sentiment vs stock price overlay chart
- [x] 3.5 Show statistics summary (avg, min, max, volatility)

## 4. Export Feature
- [x] 4.1 Add "Export to CSV" button
- [x] 4.2 Implement CSV download with Streamlit

## 5. Testing
- [x] 5.1 Test database CRUD operations
- [x] 5.2 Test historical chart rendering
- [x] 5.3 Test CSV export
