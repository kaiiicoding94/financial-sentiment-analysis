# Project Context

## Purpose
A real-time financial sentiment analysis dashboard that performs ML-based sentiment classification on stock news headlines. The application fetches live news from Yahoo Finance, classifies sentiment (Positive/Negative/Neutral) using a trained Logistic Regression model, and displays interactive visualizations.

## Tech Stack
- **Language**: Python 3.x
- **Web Framework**: Streamlit
- **ML/NLP**: scikit-learn, NLTK, TF-IDF vectorization
- **Data & Visualization**: Pandas, Plotly, Matplotlib, WordCloud
- **Financial Data**: yfinance (Yahoo Finance API)
- **Translation**: deep-translator (for Chinese headline support)
- **News Parsing**: feedparser, newspaper3k, lxml

## Project Conventions

### Code Style
- Python PEP 8 style guidelines
- Module-based organization under `src/`
- Utility functions separated into `utils.py`
- Models stored as pickle files in `models/`

### Architecture Patterns
- Three-layer structure:
  1. `app.py` - Streamlit UI and main application logic
  2. `train_model.py` - Model training pipeline
  3. `utils.py` - Shared preprocessing and helper functions
- Pre-trained model loaded at startup for inference
- Real-time data fetching on user interaction

### Testing Strategy
- Manual testing via demo scenarios documented in README.md
- Test cases: US stocks (NVDA, TSLA), Taiwan stocks (2330.TW), manual text input
- Verify translation, sentiment classification, and visualization

### Git Workflow
- Main branch for stable releases
- Feature branches for new development
- Commit messages should be descriptive

## Domain Context
- **Financial Phrasebank**: Training dataset containing financial news sentences with sentiment labels
- **Sentiment Classes**: Positive, Negative, Neutral
- **Stock Symbols**: Supports US tickers (AAPL, TSLA) and Taiwan exchange (e.g., 2330.TW)
- **Translation**: Chinese headlines are auto-translated to English before sentiment analysis

## Important Constraints
- Model accuracy ~82% - suitable for demonstration, not production trading decisions
- Rate limits on Yahoo Finance API for news fetching
- Translation adds latency for non-English headlines

## External Dependencies
- **Yahoo Finance API** (via yfinance) - Stock prices and news
- **Google Translate** (via deep-translator) - Headline translation
- **Financial Phrasebank Dataset** - Training data in `Data/` directory
