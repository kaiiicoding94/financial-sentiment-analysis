# Sentiment Analysis Specification

## Requirements

### Requirement: FinBERT Sentiment Classification
The system SHALL use FinBERT (ProsusAI/finbert) as the primary AI model for financial sentiment classification.

#### Scenario: Load FinBERT model
- **WHEN** the application starts
- **THEN** the system SHALL load FinBERT from Hugging Face hub
- **AND** cache the model for subsequent requests

#### Scenario: Classify English headline
- **WHEN** an English financial headline is provided
- **THEN** FinBERT SHALL return sentiment (positive/negative/neutral)
- **AND** the confidence score SHALL be available

#### Scenario: Classify translated Chinese headline
- **WHEN** a Chinese headline is translated to English
- **THEN** the translated text SHALL be analyzed by FinBERT
- **AND** the result SHALL be returned with source labeled as "FinBERT"

---

### Requirement: Model Selection
The system SHALL allow users to select between FinBERT and Legacy (Logistic Regression) models.

#### Scenario: User selects FinBERT
- **WHEN** user selects "FinBERT" in the sidebar
- **THEN** all sentiment predictions SHALL use FinBERT model

#### Scenario: User selects Legacy model
- **WHEN** user selects "Legacy" in the sidebar
- **THEN** all sentiment predictions SHALL use Logistic Regression + TF-IDF

#### Scenario: Default model selection
- **WHEN** no model is explicitly selected
- **THEN** the system SHALL default to FinBERT

---

### Requirement: Hybrid Sentiment Engine
The system SHALL use a hybrid approach combining rule-based keywords with the selected AI model (FinBERT or Legacy).

#### Scenario: Keyword match takes precedence
- **WHEN** strong financial keywords are detected (e.g., "大漲", "暴跌", "surge", "crash")
- **THEN** the keyword-based result SHALL override the AI model prediction

#### Scenario: No keyword match
- **WHEN** no strong keywords are detected
- **THEN** the selected AI model (FinBERT or Legacy) SHALL determine the sentiment

#### Scenario: Source attribution
- **WHEN** sentiment is determined
- **THEN** the system SHALL display the source ("Rule-Based (Keywords)", "FinBERT", or "Legacy Model")
