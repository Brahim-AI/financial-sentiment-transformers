# Financial Sentiment Analysis - Implementation Plan

## Phase 1: Data Layer (src/data_stream/)
### finnhub_api.py
- Initialize Finnhub client with API key management
- Implement `fetch_company_news()` for real-time news articles
- Implement `fetch_price_data()` for historical prices
- Add error handling and rate limiting
- Cache recent API calls to optimize performance

## Phase 2: Preprocessing Layer (src/preprocessing/)
### text_cleaning.py
- Minimal text cleaning (preserve financial context)
- Remove URLs, HTML tags, and special characters
- Normalize whitespace WITHOUT stemming/stopword removal
- Preserve financial terms, tickers, and numbers

## Phase 3: Model Layer (src/model/)
### finbert_model.py
- Load ProsusAI/finbert with AutoTokenizer and AutoModelForSequenceClassification
- Implement model caching to avoid reloading
- Handle device placement (CPU/GPU)

### inference.py
- Implement `predict_sentiment()` returning probabilities for [Positive, Negative, Neutral]
- Batch processing support for multiple texts
- Return structured output with labels and confidence scores
- Add logging for model predictions

## Phase 4: Trading Layer (src/trading/)
### signal_generation.py
- Implement signal logic:
  * BUY: Positive score > 0.6
  * SELL: Negative score > 0.6
  * HOLD: Otherwise
- Calculate aggregate sentiment from multiple news articles
- Track signal history for backtesting
- Implement Sharpe Ratio calculation

## Phase 5: Dashboard Layer (src/dashboard/)
### app.py (Streamlit)
- **Main Page**: Real-time signal display (BUY/SELL/HOLD)
- **Sentiment Metrics Panel**: Show score distribution
- **Price vs Sentiment Chart**: Interactive plotly/matplotlib visualization
- **News Feed**: Display recent analyzed articles
- **Historical Performance**: Sharpe Ratio and signal accuracy
- **Settings Sidebar**: Stock symbol input, date range selector

## Phase 6: Integration & Testing
- Create end-to-end pipeline in notebooks/exploration.ipynb
- Implement backtesting in notebooks/training.ipynb
- Add unit tests for critical functions
- Performance optimization

## Technical Stack
- **Model**: ProsusAI/finbert (Transformers)
- **APIs**: Finnhub, yfinance (Yahoo Finance)
- **Visualization**: Streamlit, Plotly, Matplotlib
- **Data**: Pandas, NumPy
