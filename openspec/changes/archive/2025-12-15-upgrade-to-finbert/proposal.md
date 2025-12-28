# Change: Upgrade Sentiment Analysis to FinBERT

## Why
The current Logistic Regression + TF-IDF model achieves ~82% accuracy but lacks contextual understanding for complex financial sentences. FinBERT, a BERT model pre-trained on financial text, can better understand nuanced language like "Despite revenue decline, profits hit record high" and improve accuracy to 87-92%.

## What Changes
- **NEW**: Add FinBERT model wrapper using Hugging Face transformers
- **MODIFIED**: Update `train_model.py` to support FinBERT fine-tuning (optional)
- **MODIFIED**: Update `utils.py` to add FinBERT inference function
- **MODIFIED**: Update `app.py` to use FinBERT for sentiment prediction
- **MODIFIED**: Update `requirements.txt` with transformers and torch dependencies
- Add model selection option (keep legacy model as fallback)

## Impact
- **Affected specs**: sentiment-analysis
- **Affected code**: 
  - `src/app.py` - Model loading and prediction pipeline
  - `src/utils.py` - New FinBERT inference function
  - `src/train_model.py` - Optional fine-tuning support
  - `requirements.txt` - New dependencies
- **Performance**: First load may take 30-60 seconds (model download ~420MB)
- **Compatibility**: Requires GPU for optimal speed; CPU fallback available
