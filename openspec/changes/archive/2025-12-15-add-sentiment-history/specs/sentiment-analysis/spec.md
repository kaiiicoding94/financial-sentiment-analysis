## ADDED Requirements

### Requirement: Sentiment History Storage
The system SHALL persist daily sentiment scores to a local SQLite database for historical analysis.

#### Scenario: Save daily sentiment
- **WHEN** a stock ticker is analyzed
- **THEN** the system SHALL save the sentiment score to the database
- **AND** only one record per ticker per day SHALL be stored

#### Scenario: Query historical data
- **WHEN** user requests historical sentiment data
- **THEN** the system SHALL return sentiment records for the specified date range

---

### Requirement: Historical Trend Visualization
The system SHALL provide a dedicated tab for viewing historical sentiment trends.

#### Scenario: Display sentiment trend
- **WHEN** user navigates to the Historical Trend tab
- **THEN** the system SHALL display a line chart of sentiment scores over time
- **AND** user SHALL be able to select 30/60/90 day ranges

#### Scenario: Sentiment vs Price overlay
- **WHEN** user views historical trend
- **THEN** the system SHALL overlay stock price data on the sentiment chart
- **AND** allow toggling the price overlay on/off

---

### Requirement: Data Export
The system SHALL allow users to export historical sentiment data.

#### Scenario: Export to CSV
- **WHEN** user clicks "Export to CSV"
- **THEN** the system SHALL download a CSV file containing historical sentiment data
