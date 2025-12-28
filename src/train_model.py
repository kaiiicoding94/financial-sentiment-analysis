import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score
from utils import preprocess_text, save_object

# 設定路徑
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'Data', 'Sentences_AllAgree.txt')
MODEL_DIR = os.path.join(BASE_DIR, 'models')

if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR)

def load_data(file_path):
    print(f"Loading data from {file_path}...")
    with open(file_path, 'r', encoding='iso-8859-1') as file:
        lines = file.readlines()
    
    # 根據 "@" 分割句子和標籤
    data = [line.strip().rsplit("@", 1) for line in lines]
    df = pd.DataFrame(data, columns=["sentence", "label"])
    return df

def train():
    # 1. 載入資料
    if not os.path.exists(DATA_PATH):
        print(f"Error: Data file not found at {DATA_PATH}")
        return

    df = load_data(DATA_PATH)
    print(f"Data loaded. Shape: {df.shape}")

    # 2. 預處理
    print("Preprocessing texts...")
    df['clean_sentence'] = df['sentence'].apply(preprocess_text)
    
    # 3. 特徵提取 (TF-IDF)
    print("Vectorizing...")
    tfidf = TfidfVectorizer(max_features=5000)
    X = tfidf.fit_transform(df['clean_sentence'])
    y = df['label']

    # 4. 分割資料集
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # 5. 訓練模型 (使用 Logistic Regression，快速且效果好)
    print("Training model...")
    model = LogisticRegression(max_iter=1000)
    model.fit(X_train, y_train)

    # 6. 評估
    y_pred = model.predict(X_test)
    print("Training Complete.")
    print(f"Accuracy: {accuracy_score(y_test, y_pred):.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # 7. 儲存模型與 Vectorizer
    print("Saving model and vectorizer...")
    save_object(model, os.path.join(MODEL_DIR, 'sentiment_model.pkl'))
    save_object(tfidf, os.path.join(MODEL_DIR, 'tfidf_vectorizer.pkl'))
    print(f"Model saved to {MODEL_DIR}")

if __name__ == "__main__":
    train()
