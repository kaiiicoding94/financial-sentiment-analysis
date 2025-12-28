"""
FinBERT Wrapper Module

Provides sentiment analysis using ProsusAI/finbert model.
"""

from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline
import torch

# Model identifier
FINBERT_MODEL = "ProsusAI/finbert"

# Label mapping: FinBERT outputs different labels
LABEL_MAP = {
    "positive": "positive",
    "negative": "negative", 
    "neutral": "neutral"
}


class FinBERTAnalyzer:
    """FinBERT sentiment analyzer wrapper."""
    
    def __init__(self):
        """Initialize FinBERT model and tokenizer."""
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.tokenizer = AutoTokenizer.from_pretrained(FINBERT_MODEL)
        self.model = AutoModelForSequenceClassification.from_pretrained(FINBERT_MODEL)
        self.model.to(self.device)
        self.model.eval()
        
        # Create pipeline for easier inference
        self.pipeline = pipeline(
            "sentiment-analysis",
            model=self.model,
            tokenizer=self.tokenizer,
            device=0 if self.device == "cuda" else -1,
            top_k=None  # Return all scores
        )
    
    def predict(self, text: str) -> tuple[str, float]:
        """
        Predict sentiment for given text.
        
        Args:
            text: Input text to analyze
            
        Returns:
            Tuple of (sentiment_label, confidence_score)
        """
        if not text or not text.strip():
            return "neutral", 0.0
        
        # Truncate long text (FinBERT max 512 tokens)
        text = text[:512]
        
        try:
            results = self.pipeline(text)
            # Results is a list of dicts with 'label' and 'score'
            if results and len(results) > 0:
                # Get the highest scoring label
                top_result = max(results[0], key=lambda x: x['score'])
                label = LABEL_MAP.get(top_result['label'].lower(), "neutral")
                return label, top_result['score']
        except Exception as e:
            print(f"FinBERT prediction error: {e}")
        
        return "neutral", 0.0
    
    def predict_batch(self, texts: list[str]) -> list[tuple[str, float]]:
        """
        Predict sentiment for multiple texts.
        
        Args:
            texts: List of input texts
            
        Returns:
            List of (sentiment_label, confidence_score) tuples
        """
        results = []
        for text in texts:
            results.append(self.predict(text))
        return results


# Singleton instance for caching
_analyzer_instance = None


def get_finbert_analyzer() -> FinBERTAnalyzer:
    """Get or create FinBERT analyzer instance (singleton pattern)."""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = FinBERTAnalyzer()
    return _analyzer_instance


def predict_sentiment_finbert(text: str) -> tuple[str, float]:
    """
    Convenience function for single text prediction.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Tuple of (sentiment_label, confidence_score)
    """
    analyzer = get_finbert_analyzer()
    return analyzer.predict(text)
