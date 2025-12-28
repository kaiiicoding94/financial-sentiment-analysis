import streamlit as st
import pandas as pd
import yfinance as yf
import os
from utils import preprocess_text, load_object, translate_to_english, get_hybrid_sentiment
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import feedparser
import urllib.parse
from newspaper import Article
from dateutil import parser
import math
import matplotlib.pyplot as plt
from finbert import predict_sentiment_finbert, get_finbert_analyzer
from database import save_daily_sentiment, get_sentiment_history, get_all_tickers, export_to_csv

# --- 頁面設定 ---
st.set_page_config(page_title="AI Financial Sentinel", layout="wide", page_icon="⚡")

# --- Theme State ---
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'

def get_theme_css():
    """Generate CSS with theme variables."""
    is_dark = st.session_state.theme == 'dark'
    
    # Theme colors
    if is_dark:
        bg_primary = '#1a1a2e'
        bg_secondary = '#16213e'
        bg_card = '#1f2937'
        text_primary = '#e2e8f0'
        text_secondary = '#94a3b8'
        border_color = '#374151'
        input_bg = '#374151'
        input_text = '#e2e8f0'
        header_gradient = 'linear-gradient(120deg, #1e3a5f, #2d5a87)'
        link_color = '#60a5fa'
        code_bg = '#374151'
        code_color = '#f87171'
    else:
        bg_primary = '#f4f6f9'
        bg_secondary = '#ffffff'
        bg_card = '#ffffff'
        text_primary = '#2c3e50'
        text_secondary = '#7f8c8d'
        border_color = '#ddd'
        input_bg = '#ffffff'
        input_text = '#000000'
        header_gradient = 'linear-gradient(120deg, #2c3e50, #4ca1af)'
        link_color = '#3498db'
        code_bg = '#e0e0e0'
        code_color = '#c0392b'
    
    return f"""
    <style>
        /* 全局設定 */
        .stApp, .stApp p, .stApp div, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{
            color: {text_primary} !important;
        }}
        .stApp {{
            background-color: {bg_primary};
        }}
        
        /* Code Block */
        code {{
            background-color: {code_bg} !important;
            color: {code_color} !important;
            font-weight: bold;
        }}
        
        /* 輸入框 */
        .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            color: {input_text} !important;
            border: 1px solid {border_color};
        }}
        
        /* MultiSelect */
        .stMultiSelect div[data-baseweb="select"] > div {{
            background-color: {input_bg} !important;
            border: 1px solid {border_color};
        }}
        .stMultiSelect div[data-baseweb="tag"] {{
            background-color: {bg_card} !important;
        }}
        .stMultiSelect div[data-baseweb="tag"] span {{
            color: {text_primary} !important;
        }}
        /* 下拉選單 */
        div[data-baseweb="popover"], div[data-baseweb="menu"], li[role="option"] {{
            background-color: {bg_secondary} !important;
            color: {text_primary} !important;
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: {bg_secondary};
            border-right: 1px solid {border_color};
        }}
        
        /* Plotly 背景透明 */
        .js-plotly-plot .plotly .main-svg {{ background: transparent !important; }}
        
        /* 分頁按鈕 */
        .stButton button {{
            background-color: {bg_card};
            color: {text_primary} !important;
            border: 1px solid {border_color};
        }}
        
        /* 標題卡片 */
        .header-box {{
            background: {header_gradient};
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 25px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.15);
        }}
        .header-box h1, .header-box p {{
            color: white !important;
        }}
        
        /* KPI 卡片 */
        .kpi-card {{
            background: {bg_card};
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,{'0.2' if is_dark else '0.05'});
            text-align: center;
            border-top: 4px solid transparent;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }}
        .kpi-title {{
            color: {text_secondary} !important;
            font-size: 0.9rem;
            text-transform: uppercase;
            font-weight: 600;
            margin-bottom: 8px;
        }}
        .kpi-value {{
            font-size: 1.6rem;
            font-weight: 700;
            color: {text_primary} !important;
        }}
        
        /* 新聞卡片 */
        .news-card-container {{
            background-color: {bg_card};
            border-radius: 10px;
            padding: 15px 20px;
            margin-bottom: 15px;
            box-shadow: 0 2px 5px rgba(0,0,0,{'0.15' if is_dark else '0.03'});
            border-left: 5px solid {border_color};
        }}
        
        a {{ color: {link_color} !important; text-decoration: none; }}
        
        /* Radio buttons */
        .stRadio label span {{
            color: {text_primary} !important;
        }}
        .stRadio div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] {{
            color: {text_primary} !important;
        }}
        /* Radio button circle styling - unselected state */
        .stRadio div[role="radiogroup"] label > div:first-child {{
            background-color: {'#374151' if is_dark else '#ffffff'} !important;
            border: 2px solid {'#64748b' if is_dark else '#cbd5e1'} !important;
        }}
        .stRadio div[role="radiogroup"] label:hover > div:first-child {{
            border-color: {'#3b82f6' if is_dark else '#64748b'} !important;
        }}
        /* Radio button selected state */
        .stRadio div[role="radiogroup"] label[data-checked="true"] > div:first-child {{
            background-color: {'#3b82f6' if is_dark else '#1e293b'} !important;
            border-color: {'#3b82f6' if is_dark else '#1e293b'} !important;
        }}
        .stRadio div[role="radiogroup"] label[data-checked="true"] > div:first-child > div,
        .stRadio div[role="radiogroup"] label[data-checked="true"] > div:first-child * {{
            background-color: #ffffff !important;
            fill: #ffffff !important;
        }}
        
        /* Checkbox styling - unselected state should be transparent/white */
        .stCheckbox label > div:first-child {{
            background-color: transparent !important;
            border: 2px solid {'#64748b' if is_dark else '#94a3b8'} !important;
        }}
        .stCheckbox label:hover > div:first-child {{
            border-color: {'#3b82f6' if is_dark else '#475569'} !important;
        }}
        /* Checkbox selected state */
        .stCheckbox label[data-checked="true"] > div:first-child {{
            background-color: {'#3b82f6' if is_dark else '#1e293b'} !important;
            border-color: {'#3b82f6' if is_dark else '#1e293b'} !important;
        }}
        .stCheckbox label[data-checked="true"] > div:first-child svg {{
            fill: #ffffff !important;
            stroke: #ffffff !important;
        }}
        
        /* Remove tooltip question mark border - target all possible elements */
        .stTooltipIcon, 
        [data-testid="stTooltipIcon"],
        [data-testid="tooltipHoverTarget"],
        .stRadio [data-testid="stTooltipIcon"],
        .stCheckbox [data-testid="stTooltipIcon"],
        div[data-baseweb="tooltip"],
        button[kind="icon"],
        [data-testid="baseButton-icon"] {{
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
            background: transparent !important;
        }}
        .stTooltipIcon svg, 
        [data-testid="stTooltipIcon"] svg,
        [data-testid="tooltipHoverTarget"] svg,
        button[kind="icon"] svg {{
            border: none !important;
            box-shadow: none !important;
        }}
        /* Target help icon container more specifically */
        .stCheckbox > div > div:last-child,
        .stRadio > div > div:last-child {{
            border: none !important;
            box-shadow: none !important;
        }}
        /* Force remove all icon button borders */
        [data-testid="stTooltipIcon"],
        [data-testid="stTooltipIcon"] * {{
            border: none !important;
            box-shadow: none !important;
            outline: none !important;
        }}
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            background-color: {bg_secondary};
        }}
        .stTabs [data-baseweb="tab"] {{
            color: {text_primary} !important;
        }}
        
        /* Expander - comprehensive fix for light/dark mode */
        .streamlit-expanderHeader {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
        }}
        .streamlit-expanderContent {{
            background-color: {bg_card} !important;
        }}
        [data-testid="stExpander"] {{
            background-color: {bg_card} !important;
            border: 1px solid {border_color} !important;
            border-radius: 8px !important;
        }}
        [data-testid="stExpander"] summary {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
            border-radius: 8px !important;
        }}
        [data-testid="stExpander"] summary:hover {{
            background-color: {'#374151' if is_dark else '#f0f2f5'} !important;
        }}
        [data-testid="stExpander"] > div {{
            background-color: {bg_card} !important;
        }}
        [data-testid="stExpander"] details {{
            background-color: {bg_card} !important;
        }}
        [data-testid="stExpander"] details > summary {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
        }}
        [data-testid="stExpander"] details[open] > summary {{
            background-color: {bg_card} !important;
            border-bottom: 1px solid {border_color} !important;
        }}
        /* Expander icon color */
        [data-testid="stExpander"] svg {{
            fill: {text_primary} !important;
        }}
        
        /* Table (st.table) - for better theme control */
        .stTable {{
            background-color: {bg_card} !important;
        }}
        .stTable table {{
            background-color: {bg_card} !important;
        }}
        .stTable th {{
            background-color: {'#374151' if is_dark else '#f0f2f5'} !important;
            color: {text_primary} !important;
        }}
        .stTable td {{
            background-color: {bg_card} !important;
            color: {text_primary} !important;
        }}
        [data-testid="stTable"] {{
            background-color: {bg_card} !important;
        }}
        [data-testid="stTable"] th, [data-testid="stTable"] td {{
            color: {text_primary} !important;
            background-color: {bg_card} !important;
        }}
        
        /* DataFrame - comprehensive fix */
        .stDataFrame, [data-testid="stDataFrame"] {{
            background-color: {bg_card} !important;
        }}
        .stDataFrame th, .stDataFrame td {{
            color: {text_primary} !important;
            background-color: {bg_card} !important;
        }}
        [data-testid="stDataFrame"] > div {{
            background-color: {bg_card} !important;
        }}
        [data-testid="stDataFrame"] [data-testid="glideDataEditor"] {{
            background-color: {bg_card} !important;
        }}
        /* Glide data editor cells */
        .dvn-scroller, .dvn-underlay {{
            background-color: {bg_card} !important;
        }}
        [data-testid="glideDataEditor"] canvas {{
            background-color: {bg_card} !important;
        }}
        /* Force light theme on dataframe in light mode */
        {'[data-testid="stDataFrame"] { --gdg-bg-cell: #ffffff !important; --gdg-text-dark: #2c3e50 !important; --gdg-bg-header: #f0f2f5 !important; --gdg-text-header: #2c3e50 !important; }' if not is_dark else ''}
        
        /* Download Button */
        .stDownloadButton button {{
            background-color: {'#2d5a87' if is_dark else '#3498db'} !important;
            color: white !important;
            border: none !important;
        }}
        .stDownloadButton button:hover {{
            background-color: {'#3d6a97' if is_dark else '#2980b9'} !important;
        }}
        
        /* Metric cards */
        [data-testid="stMetric"] {{
            background-color: {bg_card};
            padding: 10px;
            border-radius: 8px;
        }}
        [data-testid="stMetricLabel"] {{
            color: {text_secondary} !important;
        }}
        [data-testid="stMetricValue"] {{
            color: {text_primary} !important;
        }}
    </style>
    """

# Apply theme CSS
st.markdown(get_theme_css(), unsafe_allow_html=True)

# 路徑設定
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'sentiment_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'models', 'tfidf_vectorizer.pkl')

@st.cache_resource
def load_sentiment_model():
    try:
        model = load_object(MODEL_PATH)
        vectorizer = load_object(VECTORIZER_PATH)
        return model, vectorizer
    except FileNotFoundError:
        return None, None

@st.cache_resource
def load_finbert_model():
    """Load FinBERT model (cached for performance)."""
    try:
        analyzer = get_finbert_analyzer()
        return analyzer
    except Exception as e:
        st.warning(f"FinBERT load failed: {e}. Using Legacy model.")
        return None

model, vectorizer = load_sentiment_model()
finbert_analyzer = load_finbert_model()

# --- 功能函式 ---

def fetch_google_news(query):
    is_tw = False
    if ".TW" in query.upper():
        is_tw = True
        search_query = query.split('.')[0] + " 股票"
    else:
        search_query = query + " stock news"
        
    encoded_query = urllib.parse.quote(search_query)
    
    if is_tw or any(u'\u4e00' <= c <= u'\u9fff' for c in query):
        rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    else:
        rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"

    feed = feedparser.parse(rss_url)
    
    news_list = []
    limit_date = datetime.now() - timedelta(days=7)
    
    for entry in feed.entries:
        pub_date = None
        if hasattr(entry, 'published'):
            try:
                pub_date = parser.parse(entry.published)
                pub_date = pub_date.replace(tzinfo=None)
            except:
                pub_date = datetime.now()
        
        if pub_date and pub_date > limit_date:
            news_list.append({
                "title": entry.title,
                "link": entry.link,
                "publisher": entry.source.title if hasattr(entry, 'source') else "Google News",
                "published_raw": pub_date,
                "published": pub_date.strftime("%Y-%m-%d %H:%M"),
                "date_only": pub_date.strftime("%Y-%m-%d")
            })
            
    news_list.sort(key=lambda x: x['published_raw'], reverse=True)
    return news_list

def process_url(url):
    try:
        article = Article(url)
        article.download()
        article.parse()
        content_snippet = article.text[:800] if article.text else ""
        return article.title, content_snippet
    except Exception as e:
        return f"Error: {str(e)}", ""

def predict_sentiment_hybrid(text, model_type="finbert"):
    """Predict sentiment using selected model (FinBERT or Legacy)."""
    translated_text = translate_to_english(text)
    combined_text = text + " " + translated_text
    
    # Get FinBERT prediction if available
    finbert_result = None
    if model_type == "finbert" and finbert_analyzer:
        finbert_result = finbert_analyzer.predict(translated_text)
    
    # Get Legacy ML prediction as fallback
    ml_pred = "neutral"
    if model and vectorizer:
        clean_text = preprocess_text(translated_text)
        vec_text = vectorizer.transform([clean_text])
        ml_pred = model.predict(vec_text)[0]
    
    # Use hybrid engine with selected model
    final_pred, source = get_hybrid_sentiment(
        combined_text, 
        ml_pred, 
        model_type=model_type, 
        finbert_result=finbert_result
    )
    return final_pred, translated_text, source

def get_stock_data(ticker):
    stock = yf.Ticker(ticker)
    try:
        hist_df = stock.history(period="6mo")
    except:
        hist_df = pd.DataFrame()
    news_list = fetch_google_news(ticker)
    return hist_df, news_list

def calculate_score(df, ignore_neutral=False):
    if df.empty: return 0
    if ignore_neutral:
        filtered = df[df['Sentiment'] != 'neutral']
        if filtered.empty: return 0
        score_map = {'positive': 1, 'negative': -1}
        return filtered['Sentiment'].map(score_map).mean()
    else:
        score_map = {'positive': 1, 'neutral': 0, 'negative': -1}
        return df['Sentiment'].map(score_map).mean()

# --- 主程式 ---

if 'page_number' not in st.session_state:
    st.session_state.page_number = 0

st.markdown("""
    <div class="header-box">
        <h1>⚡ AI Financial Sentinel</h1>
        <p>Advanced Market Intelligence & Sentiment Analysis Platform</p>
    </div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3309/3309991.png", width=80)
    st.markdown("### 🔍 Analysis Controls")
    
    st.markdown("""
    <div class="input-helper">
        <b>Input Format:</b><br>
        🇺🇸 US: <code>AAPL</code>, <code>TSLA</code><br>
        🇹🇼 TW: <code>2330.TW</code>, <code>2603.TW</code>
    </div>
    """, unsafe_allow_html=True)
    
    ticker_input = st.text_input("Stock Symbol", value="NVDA").upper()
    if ticker_input != st.session_state.get('last_ticker', 'NVDA'):
        st.session_state.page_number = 0
        st.session_state.last_ticker = ticker_input
    ticker = ticker_input
    
    st.markdown("### 🤖 Model Selection")
    model_choice = st.radio(
        "Sentiment Model",
        options=["FinBERT", "Legacy"],
        index=0 if finbert_analyzer else 1,
        help="FinBERT: Transformer model (more accurate). Legacy: Logistic Regression (faster)."
    )
    selected_model = "finbert" if model_choice == "FinBERT" else "legacy"
    
    st.markdown("### ⚙️ Sensitivity")
    high_sensitivity = st.checkbox("High Sensitivity Mode", value=False, help="Filter out neutral news to highlight trends.")
    
    st.markdown("---")
    
    # Theme Toggle
    st.markdown("### 🎨 Theme")
    theme_cols = st.columns(2)
    with theme_cols[0]:
        if st.button("☀️ Light", use_container_width=True, type="primary" if st.session_state.theme == 'light' else "secondary"):
            st.session_state.theme = 'light'
            st.rerun()
    with theme_cols[1]:
        if st.button("🌙 Dark", use_container_width=True, type="primary" if st.session_state.theme == 'dark' else "secondary"):
            st.session_state.theme = 'dark'
            st.rerun()
    
    st.markdown("---")
    filter_container = st.container()
    st.markdown("---")
    model_status = "FinBERT Ready" if finbert_analyzer else "Legacy Mode"
    st.info(f"System: {model_status}")

# --- Tab 結構 ---
tab_main, tab_history, tab_compare, tab_tools = st.tabs(["📊 Stock Dashboard", "📅 Historical Trend", "⚔️ Competitor Analysis", "🧪 Developer Tools"])

# ========================
# TAB 1: Main Dashboard
# ========================
with tab_main:
    if ticker:
        with st.spinner(f'Processing market data for {ticker}...'):
            hist_df, news_items = get_stock_data(ticker)
            
        df_news = pd.DataFrame(news_items)
        total_fetched = len(df_news)
        
        available_publishers = []
        if not df_news.empty:
            available_publishers = sorted(df_news['publisher'].unique().tolist())

        with filter_container:
            st.markdown("### 📰 News Filters")
            source_filter = st.multiselect("Filter by Publisher", available_publishers)
            if source_filter != st.session_state.get('last_filter', []):
                st.session_state.page_number = 0
                st.session_state.last_filter = source_filter

        if not df_news.empty and source_filter:
            df_news = df_news[df_news['publisher'].isin(source_filter)]

        avg_score = 0
        pos_count = 0
        neg_count = 0
        neu_count = 0
        trend_data = []
        
        if not df_news.empty:
            results = df_news['title'].apply(lambda x: predict_sentiment_hybrid(x, selected_model))
            df_news['Sentiment'] = [res[0] for res in results]
            df_news['Translated'] = [res[1] for res in results]
            df_news['Source'] = [res[2] for res in results]
            
            avg_score = calculate_score(df_news, ignore_neutral=high_sensitivity)
            counts = df_news['Sentiment'].value_counts()
            pos_count = counts.get('positive', 0)
            neg_count = counts.get('negative', 0)
            neu_count = counts.get('neutral', 0)
            
            # Save sentiment data grouped by news publication date (historical backfill)
            for date_val, group_df in df_news.groupby('date_only'):
                date_score = calculate_score(group_df, ignore_neutral=high_sensitivity)
                date_counts = group_df['Sentiment'].value_counts()
                date_pos = date_counts.get('positive', 0)
                date_neg = date_counts.get('negative', 0)
                date_neu = date_counts.get('neutral', 0)
                # Save with the actual news date, not today
                save_daily_sentiment(
                    ticker, date_score, date_pos, date_neg, date_neu, len(group_df),
                    date=str(date_val)
                )
            
            # 趨勢圖數據準備
            daily_scores = df_news.groupby('date_only').apply(lambda x: calculate_score(x, ignore_neutral=True)).reset_index()
            daily_scores.columns = ['Date', 'Score']
            daily_scores = daily_scores.sort_values('Date')
            trend_data = daily_scores

        with filter_container:
            if not df_news.empty:
                st.markdown(f"""
                <div style='font-size:0.85rem; background-color:#f8f9fa; padding:10px; border-radius:5px; margin-top:5px;'>
                    <div><b>Fetched:</b> {total_fetched} | <b>Filtered:</b> {len(df_news)}</div>
                    <div style='margin-top:5px;'>
                        <span style='color:#27ae60'>Pos: {pos_count}</span> | 
                        <span style='color:#c0392b'>Neg: {neg_count}</span> | 
                        <span style='color:#7f8c8d'>Neu: {neu_count}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        threshold = 0.05
        if avg_score > threshold:
            trend_color = "#27ae60"
            trend_text = "BULLISH"
        elif avg_score < -threshold:
            trend_color = "#c0392b"
            trend_text = "BEARISH"
        else:
            trend_color = "#7f8c8d"
            trend_text = "NEUTRAL"

        # KPI
        col1, col2, col3, col4 = st.columns(4)
        price_val = f"${hist_df['Close'].iloc[-1]:.2f}" if not hist_df.empty else "N/A"
        
        with col1:
            st.markdown(f"""<div class="kpi-card" style="border-top-color: #3498db;"><div class="kpi-title">Current Price</div><div class="kpi-value">{price_val}</div></div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""<div class="kpi-card" style="border-top-color: #f1c40f;"><div class="kpi-title">News Volume (7D)</div><div class="kpi-value">{len(df_news)}</div></div>""", unsafe_allow_html=True)
        with col3:
            st.markdown(f"""<div class="kpi-card" style="border-top-color: {trend_color};"><div class="kpi-title" style="color:{trend_color} !important">AI Signal { "(High Sens.)" if high_sensitivity else ""}</div><div class="kpi-value" style="color:{trend_color} !important;">{trend_text}</div></div>""", unsafe_allow_html=True)
        with col4:
            st.markdown(f"""<div class="kpi-card" style="border-top-color: #9b59b6;"><div class="kpi-title">Sentiment Score</div><div class="kpi-value">{avg_score:.2f}</div></div>""", unsafe_allow_html=True)

        st.markdown("---")

        # Charts Area (Full Width Trend Line)
        st.subheader("📉 Price Trend")
        if not hist_df.empty:
            fig_price = go.Figure(data=[go.Candlestick(x=hist_df.index, open=hist_df['Open'], high=hist_df['High'], low=hist_df['Low'], close=hist_df['Close'])])
            fig_price.update_layout(height=400, margin=dict(l=0, r=0, t=10, b=0), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', 
                                    font=dict(color='#2c3e50'), xaxis=dict(tickfont=dict(color='#2c3e50'), showgrid=True, gridcolor='#e0e0e0'), yaxis=dict(tickfont=dict(color='#2c3e50'), showgrid=True, gridcolor='#e0e0e0'))
            st.plotly_chart(fig_price, use_container_width=True)
            
        c1, c2 = st.columns([1, 1])
        with c1:
            st.subheader("🌡️ Sentiment Gauge")
            fig_gauge = go.Figure(go.Indicator(mode = "gauge+number", value = avg_score, domain = {'x': [0, 1], 'y': [0, 1]},
                gauge = {'axis': {'range': [-1, 1], 'tickcolor': "#2c3e50"}, 'bar': {'color': trend_color}, 'bgcolor': "white", 'steps': [{'range': [-1, -0.05], 'color': "#fadbd8"}, {'range': [-0.05, 0.05], 'color': "#ecf0f1"}, {'range': [0.05, 1], 'color': "#d5f5e3"}]}))
            fig_gauge.update_layout(height=300, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#2c3e50'))
            st.plotly_chart(fig_gauge, use_container_width=True)
            
        with c2:
            st.subheader("📈 Sentiment Trend (7 Days)")
            if isinstance(trend_data, pd.DataFrame) and not trend_data.empty and len(trend_data) > 1:
                fig_trend = px.line(trend_data, x='Date', y='Score', markers=True, 
                                  title="Daily Sentiment (Noise Filtered)")
                fig_trend.update_layout(height=300, margin=dict(l=0, r=0, t=30, b=0),
                                      yaxis_range=[-1, 1], plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', 
                                      font=dict(color='#2c3e50'), xaxis=dict(tickfont=dict(color='#2c3e50')), yaxis=dict(tickfont=dict(color='#2c3e50')))
                st.plotly_chart(fig_trend, use_container_width=True)
            else:
                st.info("Not enough data history for trend line.")

        # News List with Pagination
        st.markdown("---")
        st.subheader("📰 Market Insights")
        
        if not df_news.empty:
            ITEMS_PER_PAGE = 10
            total_pages = math.ceil(len(df_news) / ITEMS_PER_PAGE)
            if st.session_state.page_number >= total_pages: st.session_state.page_number = 0
            start_idx = st.session_state.page_number * ITEMS_PER_PAGE
            end_idx = start_idx + ITEMS_PER_PAGE
            current_page_news = df_news.iloc[start_idx:end_idx]
            
            for i, row in current_page_news.iterrows():
                s = row['Sentiment']
                color_code = "#2ecc71" if s == 'positive' else "#e74c3c" if s == 'negative' else "#95a5a6"
                st.markdown(f"""<div class="news-card-container" style="border-left-color: {color_code};"><div class="news-title">{row['title']}</div><div class="news-meta"><div><span class="source-tag">{row['publisher']}</span><span style="margin-left: 10px; color: {color_code}; font-weight:bold;">{s.upper()}</span></div><div style="color: #95a5a6;">{row['published'][:16]}</div></div><div style="margin-top: 8px;"><a href="{row['link']}" target="_blank">Read Full Article &rarr;</a></div></div>""", unsafe_allow_html=True)
            
            if total_pages > 1:
                # Pagination with page selector for direct navigation
                col_prev, col_selector, col_next = st.columns([1, 2, 1])
                
                with col_prev:
                    prev_disabled = st.session_state.page_number <= 0
                    if st.button("← Prev", key="btn_prev", disabled=prev_disabled, use_container_width=True):
                        st.session_state.page_number -= 1
                        st.rerun()
                
                with col_selector:
                    page_options = [f"Page {i+1} of {total_pages}" for i in range(total_pages)]
                    selected_page = st.selectbox(
                        "Go to page",
                        options=page_options,
                        index=st.session_state.page_number,
                        label_visibility="collapsed",
                        key="page_selector"
                    )
                    # Update page if user selects a different page
                    new_page = page_options.index(selected_page)
                    if new_page != st.session_state.page_number:
                        st.session_state.page_number = new_page
                        st.rerun()
                
                with col_next:
                    next_disabled = st.session_state.page_number >= total_pages - 1
                    if st.button("Next →", key="btn_next", disabled=next_disabled, use_container_width=True):
                        st.session_state.page_number += 1
                        st.rerun()
        else:
            st.info("No news found for this selection.")

# ========================
# TAB 2: Historical Trend
# ========================
with tab_history:
    st.header("📅 Historical Sentiment Trend")
    st.markdown("Track sentiment changes over time and compare with stock price movements.")
    
    # Controls
    hist_col1, hist_col2 = st.columns([2, 1])
    with hist_col1:
        # Get available tickers from database
        available_tickers = get_all_tickers()
        if ticker.upper() not in available_tickers:
            available_tickers = [ticker.upper()] + available_tickers
        
        history_ticker = st.selectbox(
            "Select Ticker",
            options=available_tickers,
            index=0
        )
    
    with hist_col2:
        days_options = {"30 Days": 30, "60 Days": 60, "90 Days": 90}
        selected_range = st.selectbox("Date Range", list(days_options.keys()))
        days = days_options[selected_range]
    
    # Get historical data
    history_df = get_sentiment_history(history_ticker, days)
    
    if history_df.empty:
        st.info(f"No historical data for {history_ticker} yet. Analyze the stock in the Dashboard tab to start collecting data.")
    else:
        # Statistics row
        stat_cols = st.columns(5)
        with stat_cols[0]:
            st.metric("Records", len(history_df))
        with stat_cols[1]:
            st.metric("Avg Score", f"{history_df['score'].mean():.3f}")
        with stat_cols[2]:
            st.metric("Max Score", f"{history_df['score'].max():.3f}")
        with stat_cols[3]:
            st.metric("Min Score", f"{history_df['score'].min():.3f}")
        with stat_cols[4]:
            volatility = history_df['score'].std()
            st.metric("Volatility", f"{volatility:.3f}")
        
        st.markdown("---")
        
        # Sentiment Trend Chart
        st.subheader("📈 Sentiment Score Trend")
        
        # Get stock price data for overlay
        show_price = st.checkbox("Show Stock Price Overlay", value=True)
        
        fig = go.Figure()
        
        # Add sentiment line
        fig.add_trace(go.Scatter(
            x=history_df['date'],
            y=history_df['score'],
            name='Sentiment Score',
            line=dict(color='#3498db', width=3),
            mode='lines+markers'
        ))
        
        if show_price:
            # Get historical price data
            try:
                stock = yf.Ticker(history_ticker)
                price_df = stock.history(period=f"{days}d")
                if not price_df.empty:
                    # Normalize price to sentiment scale (-1 to 1)
                    price_normalized = (price_df['Close'] - price_df['Close'].min()) / (price_df['Close'].max() - price_df['Close'].min()) * 2 - 1
                    fig.add_trace(go.Scatter(
                        x=price_df.index,
                        y=price_normalized,
                        name='Price (Normalized)',
                        line=dict(color='#27ae60', width=2, dash='dot'),
                        yaxis='y'
                    ))
            except:
                pass
        
        is_dark = st.session_state.theme == 'dark'
        chart_text_color = '#e2e8f0' if is_dark else '#2c3e50'
        fig.update_layout(
            height=400,
            yaxis=dict(range=[-1.1, 1.1], title=dict(text='Sentiment Score', font=dict(color=chart_text_color)), tickfont=dict(color=chart_text_color)),
            xaxis=dict(title=dict(text='Date', font=dict(color=chart_text_color)), tickfont=dict(color=chart_text_color)),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=chart_text_color),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, font=dict(color=chart_text_color))
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Sentiment Breakdown Chart
        st.subheader("📊 Sentiment Distribution Over Time")
        
        fig_breakdown = go.Figure()
        fig_breakdown.add_trace(go.Bar(
            x=history_df['date'],
            y=history_df['pos_count'],
            name='Positive',
            marker_color='#27ae60'
        ))
        fig_breakdown.add_trace(go.Bar(
            x=history_df['date'],
            y=history_df['neu_count'],
            name='Neutral',
            marker_color='#95a5a6'
        ))
        fig_breakdown.add_trace(go.Bar(
            x=history_df['date'],
            y=history_df['neg_count'],
            name='Negative',
            marker_color='#e74c3c'
        ))
        
        fig_breakdown.update_layout(
            barmode='stack',
            height=300,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=chart_text_color),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, font=dict(color=chart_text_color)),
            xaxis=dict(tickfont=dict(color=chart_text_color)),
            yaxis=dict(tickfont=dict(color=chart_text_color))
        )
        st.plotly_chart(fig_breakdown, use_container_width=True)
        
        # Export Section
        st.markdown("---")
        st.subheader("📥 Export Data")
        
        csv_data = export_to_csv(history_ticker, days)
        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name=f"{history_ticker}_sentiment_history_{days}d.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        # Raw data preview
        with st.expander("View Raw Data"):
            st.table(history_df)

# ========================
# TAB 3: Competitor Analysis
# ========================
with tab_compare:
    st.header("⚔️ Competitor Analysis Mode")
    st.markdown("Compare sentiment across multiple assets instantly.")
    
    COMPARE_GROUPS = {
        "Custom": "",
        "🇺🇸 US Tech Giants (Mag 7)": "AAPL, MSFT, NVDA, GOOGL, AMZN, META, TSLA",
        "🇹🇼 Taiwan Tech Leaders": "2330.TW, 2454.TW, 2317.TW, 2308.TW, 2382.TW",
        "🪙 Top Cryptocurrencies": "BTC-USD, ETH-USD, SOL-USD"
    }
    
    group_select = st.selectbox("Select Comparison Group:", list(COMPARE_GROUPS.keys()))
    
    if group_select == "Custom":
        comp_input = st.text_input("Enter Tickers (comma separated):", "NVDA, AMD, INTC")
    else:
        comp_input = st.text_input("Selected Tickers:", COMPARE_GROUPS[group_select])
    
    if st.button("Run Comparison", type="primary"):
        tickers = [t.strip().upper() for t in comp_input.split(",") if t.strip()]
        
        if tickers:
            st.session_state.comp_result = None
            comp_data = []
            progress_bar = st.progress(0)
            
            for i, t in enumerate(tickers):
                news = fetch_google_news(t)
                df = pd.DataFrame(news)
                score = 0
                count = 0
                if not df.empty:
                    results = df['title'].apply(lambda x: predict_sentiment_hybrid(x, selected_model))
                    df['Sentiment'] = [res[0] for res in results]
                    score = calculate_score(df, ignore_neutral=True)
                    count = len(df)
                
                comp_data.append({"Ticker": t, "Sentiment Score": score, "News Count": count})
                progress_bar.progress((i + 1) / len(tickers))
            
            st.session_state.comp_result = pd.DataFrame(comp_data)

    if st.session_state.get('comp_result') is not None:
        comp_df = st.session_state.comp_result.sort_values("Sentiment Score", ascending=False)
        st.markdown("### 🏆 Sentiment Leaderboard")
        st.caption("Score range: -1 (Negative) to +1 (Positive). Calculated using High Sensitivity Mode.")
        fig_comp = px.bar(comp_df, x="Sentiment Score", y="Ticker", orientation='h', color="Sentiment Score", color_continuous_scale=["#e74c3c", "#f4f6f6", "#2ecc71"], range_color=[-1, 1], text_auto='.2f')
        fig_comp.update_layout(height=400, font=dict(color='#2c3e50'), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', xaxis=dict(tickfont=dict(color='#2c3e50')), yaxis=dict(tickfont=dict(color='#2c3e50')))
        st.plotly_chart(fig_comp, use_container_width=True)
        st.dataframe(comp_df, use_container_width=True)

# ========================
# TAB 3: Developer Tools
# ========================
with tab_tools:
    st.subheader("🧪 Manual Analysis")
    sub_tab1, sub_tab2 = st.tabs(["📝 Text Analysis", "🔗 URL Analysis"])

    with sub_tab1:
        user_input = st.text_input("Enter Headline:", "營收大跌，投資人恐慌拋售")
        if st.button("Analyze Text", key="btn_text"):
            pred, trans, src = predict_sentiment_hybrid(user_input, selected_model)
            res_color = "#2ecc71" if pred == "positive" else "#e74c3c" if pred == "negative" else "#95a5a6"
            st.markdown(f"<h3 style='color:{res_color}'>{pred.upper()}</h3>", unsafe_allow_html=True)
            st.write(f"Translated: {trans}")
            st.write(f"Source: {src}")

    with sub_tab2:
        url_input = st.text_input("Enter Article URL:", "")
        if st.button("Analyze URL", key="btn_url"):
            if url_input:
                with st.spinner("Parsing Content..."):
                    extracted_title, extracted_text = process_url(url_input)
                    if "Error" in extracted_title:
                         st.error(extracted_title)
                    else:
                        st.info(f"**Title**: {extracted_title}")
                        with st.expander("Show Extracted Content"):
                            st.write(extracted_text[:500] + "...")
                        full_text = extracted_title + ". " + extracted_text
                        pred, trans, src = predict_sentiment_hybrid(full_text, selected_model)
                        res_color = "#2ecc71" if pred == "positive" else "#e74c3c" if pred == "negative" else "#95a5a6"
                        st.markdown(f"<h3 style='color:{res_color}'>{pred.upper()}</h3>", unsafe_allow_html=True)
                        st.write(f"Translated (Snippet): {trans[:200]}...")
                        st.write(f"Source: {src}")