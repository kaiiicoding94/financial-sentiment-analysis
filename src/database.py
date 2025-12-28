"""
Database module for storing historical sentiment data.
Uses SQLite for local data persistence.
"""

import sqlite3
import os
from datetime import datetime, timedelta
import pandas as pd

# Database path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'data', 'sentiment_history.db')


def get_connection():
    """Get database connection, creating database if needed."""
    # Ensure data directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database schema."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sentiment_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            date TEXT NOT NULL,
            score REAL NOT NULL,
            pos_count INTEGER DEFAULT 0,
            neg_count INTEGER DEFAULT 0,
            neu_count INTEGER DEFAULT 0,
            news_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(ticker, date)
        )
    ''')
    
    # Create index for faster queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_ticker_date 
        ON sentiment_history(ticker, date)
    ''')
    
    conn.commit()
    conn.close()


def save_daily_sentiment(ticker: str, score: float, pos_count: int, 
                         neg_count: int, neu_count: int, news_count: int,
                         date: str = None):
    """
    Save or update daily sentiment score for a ticker.
    Uses UPSERT to handle duplicates (one record per ticker per day).
    
    Args:
        ticker: Stock ticker symbol
        score: Sentiment score (-1 to 1)
        pos_count: Number of positive news
        neg_count: Number of negative news
        neu_count: Number of neutral news
        news_count: Total news count
        date: Optional date string (YYYY-MM-DD). If None, uses today.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    # Use provided date or default to today
    if date is None:
        target_date = datetime.now().strftime('%Y-%m-%d')
    else:
        # Ensure date is in correct format
        target_date = str(date)[:10]  # Take first 10 chars (YYYY-MM-DD)
    
    cursor.execute('''
        INSERT INTO sentiment_history 
        (ticker, date, score, pos_count, neg_count, neu_count, news_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(ticker, date) DO UPDATE SET
            score = excluded.score,
            pos_count = excluded.pos_count,
            neg_count = excluded.neg_count,
            neu_count = excluded.neu_count,
            news_count = excluded.news_count,
            created_at = CURRENT_TIMESTAMP
    ''', (ticker.upper(), target_date, score, pos_count, neg_count, neu_count, news_count))
    
    conn.commit()
    conn.close()


def get_sentiment_history(ticker: str, days: int = 30) -> pd.DataFrame:
    """
    Get historical sentiment data for a ticker.
    
    Args:
        ticker: Stock ticker symbol
        days: Number of days of history to retrieve
        
    Returns:
        DataFrame with columns: date, score, pos_count, neg_count, neu_count, news_count
    """
    conn = get_connection()
    
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    query = '''
        SELECT date, score, pos_count, neg_count, neu_count, news_count
        FROM sentiment_history
        WHERE ticker = ? AND date >= ?
        ORDER BY date ASC
    '''
    
    df = pd.read_sql_query(query, conn, params=(ticker.upper(), start_date))
    conn.close()
    
    if not df.empty:
        try:
            # Convert date to string for Plotly compatibility
            df['date'] = df['date'].astype(str)
            
            # Helper function to safely decode potential byte values
            def safe_decode(x):
                if isinstance(x, bytes):
                    try:
                        # Try to decode as little-endian integer
                        return int.from_bytes(x, 'little')
                    except:
                        try:
                            # Try to decode as UTF-8 string then convert
                            return float(x.decode('utf-8'))
                        except:
                            return 0
                return x
            
            # Ensure numeric columns are proper types
            for col in ['score', 'pos_count', 'neg_count', 'neu_count', 'news_count']:
                if col in df.columns:
                    df[col] = df[col].apply(safe_decode)
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
            df['score'] = df['score'].astype(float)
            df['pos_count'] = df['pos_count'].astype(int)
            df['neg_count'] = df['neg_count'].astype(int)
            df['neu_count'] = df['neu_count'].astype(int)
            df['news_count'] = df['news_count'].astype(int)
        except Exception as e:
            print(f"Error processing data: {e}")
            return pd.DataFrame()
    
    return df


def get_all_tickers() -> list:
    """Get list of all tickers with historical data."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT DISTINCT ticker FROM sentiment_history ORDER BY ticker')
    tickers = [row['ticker'] for row in cursor.fetchall()]
    
    conn.close()
    return tickers


def export_to_csv(ticker: str, days: int = 90) -> str:
    """
    Export sentiment history to CSV format.
    
    Returns:
        CSV string content
    """
    df = get_sentiment_history(ticker, days)
    if df.empty:
        return ""
    return df.to_csv(index=False)


# Initialize database on module import
init_database()
