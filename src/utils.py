import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import pickle
import os
from deep_translator import GoogleTranslator

# 下載必要的 NLTK 數據
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')
try:
    nltk.data.find('corpora/omw-1.4')
except LookupError:
    nltk.download('omw-1.4')

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

# --- 混合引擎：關鍵字庫 (Rule-based) ---
# 特別針對台股語境優化 (台灣：紅漲綠跌 / 美國：綠漲紅跌)
FINANCIAL_LEXICON = {
    'positive': [
        'surge', 'jump', 'soar', 'record high', 'profit', 'growth', 'upgrade', 'bull', 'bullish', 'optimism', 'beat', 'gain', 'boost', 'rally', 'outperform',
        '大漲', '暴漲', '新高', '獲利', '成長', '看好', '買進', '優於預期', '利多', '飆升', '強勁', '反彈', '加碼', '樂觀', '紅盤', '長紅'
    ],
    'negative': [
        'plunge', 'dive', 'crash', 'drop', 'loss', 'miss', 'downgrade', 'bear', 'bearish', 'panic', 'sell', 'weak', 'warn', 'concern', 'crisis', 'risk', 'danger', 'recession', 'inflation', 'cut', 'pressure',
        '大跌', '暴跌', '重挫', '虧損', '不如預期', '看淡', '賣出', '利空', '恐慌', '崩盤', '警告', '危機', '風險', '衰退', '通膨', '砍單', '外移', '施壓', '緊張',
        # 台股特有負面詞
        '綠了', '收綠', '翻綠', '年減', '月減', '救援', '救市', '護盤'
    ]
}

def preprocess_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', '', text)
    words = text.split()
    words = [lemmatizer.lemmatize(word) for word in words if word not in stop_words]
    return ' '.join(words)

def translate_to_english(text):
    """
    嘗試翻譯。
    """
    if not isinstance(text, str) or not text.strip():
        return text
        
    # 如果包含中文
    if re.search(r'[\u4e00-\u9fff]', text):
        try:
            # 限制長度以免 API 逾時 (取前 1000 字)
            text_to_trans = text[:1000]
            translator = GoogleTranslator(source='auto', target='en')
            translated = translator.translate(text_to_trans)
            if translated:
                return translated
        except:
            pass 
    return text

def get_hybrid_sentiment(text, ml_prediction, ml_proba=None, model_type="finbert", finbert_result=None):
    """
    混合引擎邏輯
    model_type: "finbert" or "legacy"
    finbert_result: tuple of (label, score) if using FinBERT
    """
    text_lower = text.lower()
    
    pos_score = 0
    neg_score = 0
    
    for word in FINANCIAL_LEXICON['positive']:
        if word in text_lower:
            pos_score += 1
            
    for word in FINANCIAL_LEXICON['negative']:
        if word in text_lower:
            neg_score += 1
            
    # 判定邏輯：關鍵字優先
    if pos_score > neg_score:
        return "positive", "Rule-Based (Keywords)"
    elif neg_score > pos_score:
        return "negative", "Rule-Based (Keywords)"
    
    # 如果沒關鍵字或分數相同，使用選擇的模型
    if model_type == "finbert" and finbert_result:
        return finbert_result[0], "FinBERT"
            
    # 回傳 Legacy 模型的結果
    return ml_prediction, "Legacy Model"

def save_object(obj, filename):
    with open(filename, 'wb') as f:
        pickle.dump(obj, f)

def load_object(filename):
    with open(filename, 'rb') as f:
        return pickle.load(f)