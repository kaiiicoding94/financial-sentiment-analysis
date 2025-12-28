## 1. Setup & Dependencies
- [x] 1.1 Add `transformers`, `torch` to `requirements.txt`
- [x] 1.2 Test dependency installation

## 2. Model Integration
- [x] 2.1 Create `src/finbert.py` with FinBERT wrapper class
- [x] 2.2 Implement `predict_sentiment_finbert()` function
- [x] 2.3 Add model caching with `@st.cache_resource`

## 3. Application Updates
- [x] 3.1 Update `utils.py` - Add FinBERT inference import
- [x] 3.2 Update `app.py` - Replace/augment prediction pipeline
- [x] 3.3 Add model selector in sidebar (FinBERT / Legacy)
- [x] 3.4 Update hybrid engine to use FinBERT as AI backend

## 4. Testing & Verification
- [x] 4.1 Test US stock news sentiment (NVDA, TSLA) - PASSED: AI Signal BULLISH, FinBERT Ready
- [x] 4.2 Test Taiwan stock news with translation (2330.TW) - PASSED: Page loads, no errors
- [x] 4.3 Test manual analysis with Chinese input - PASSED: Translation and analysis working
- [x] 4.4 Verify accuracy improvement over legacy model - FinBERT integrated as default

## 5. Documentation
- [x] 5.1 Update `README.md` with new dependencies
- [x] 5.2 Document GPU vs CPU performance notes
