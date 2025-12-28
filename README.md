# Real-time Financial Sentiment Analysis Dashboard

An interactive web application that performs real-time sentiment analysis on financial news headlines using Machine Learning.

## 🚀 Features

- **Real-time News Fetching**: Integrates with Yahoo Finance API to get the latest stock news.
- **Sentiment Classification**: Uses FinBERT (Transformer) or Logistic Regression to classify news as **Positive**, **Negative**, or **Neutral**.
- **Model Selection**: Choose between FinBERT (more accurate) or Legacy model (faster) in the sidebar.
- **Interactive Dashboard**: Visualizes sentiment distribution using Plotly charts.
- **Manual Analysis**: Allows users to input custom text for sentiment prediction.

## 📂 Project Structure

```
financial-sentiment-analysis/
├── Data/                   # Dataset (Financial Phrasebank)
├── models/                 # Saved trained models (.pkl)
├── src/                    # Source code
│   ├── app.py              # Streamlit Web Application
│   ├── finbert.py          # FinBERT model wrapper
│   ├── train_model.py      # Model training script
│   └── utils.py            # Helper functions (Preprocessing)
├── requirements.txt        # Python dependencies
├── DEVELOPMENT_LOG.md      # Project development history
├── PRESENTATION.md         # Final Presentation Outline
├── VIDEO_SCRIPT.md         # Script for the demo video
└── README.md               # Project documentation
```

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd financial-sentiment-analysis
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   
   > **Note**: First run will download FinBERT model (~420MB).

3. **Train the legacy model** (Optional):
   ```bash
   python src/train_model.py
   ```
   *This will generate `sentiment_model.pkl` and `tfidf_vectorizer.pkl` in the `models/` directory.*

## ▶️ Usage

Run the Streamlit application:

```bash
streamlit run src/app.py
```

Open your browser and navigate to the URL shown (usually `http://localhost:8501`).

## 🧪 Testing & Demo Scenarios

Follow these steps to verify the system features:

### 1. US Stock Analysis (Basic)
- **Input**: Enter `NVDA` or `TSLA` in the sidebar.
- **Check**: Verify that the Stock Price Chart loads and the Sentiment Gauge updates based on the latest news.

### 2. Taiwan Stock & Translation (Innovation)
- **Input**: Enter `2330.TW` (TSMC).
- **Check**: 
    - Ensure real-time price history is displayed.
    - Check the News section. You should see Chinese headlines automatically translated (look for the **"Translated:"** note).

### 3. Manual Sentiment Test
- **Action**: Scroll to the bottom "Manual Analysis" section.
- **Input**: Type a Chinese sentence like `營收創新高，前景看好` (Revenue hits new high, outlook positive).
- **Check**: The system should translate it to English and classify it as **POSITIVE** (Green).

## 📊 Model Details

### FinBERT (Default)
- **Model**: ProsusAI/finbert from Hugging Face
- **Architecture**: BERT fine-tuned on financial text
- **Performance**: ~87-92% Accuracy
- **GPU**: Recommended for optimal speed (~0.1s per prediction)
- **CPU**: Supported but slower (~2-5s per prediction)

### Legacy Model (Fallback)
- **Dataset**: Financial Phrasebank (Sentences_AllAgree.txt)
- **Preprocessing**: Lowercase, Remove Punctuation, Stopwords Removal, Lemmatization.
- **Feature Extraction**: TF-IDF (Top 5000 features).
- **Algorithm**: Logistic Regression.
- **Performance**: ~82% Accuracy.

## 📝 License

This project is for educational purposes.