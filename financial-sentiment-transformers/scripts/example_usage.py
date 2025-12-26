"""
Example Usage Script
Demonstrates how to use the Financial Sentiment Analysis system programmatically.
"""

import os
import sys
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_stream.finnhub_api import FinnhubClient
from model.finbert_model import load_finbert_model
from model.inference import analyze_news_articles, get_overall_sentiment
from trading.signal_generation import generate_signal_with_confidence


def main():
    """Run example sentiment analysis."""
    
    # Configuration
    SYMBOL = "AAPL"
    DAYS_BACK = 7
    API_KEY = os.getenv('FINNHUB_API_KEY')
    
    if not API_KEY:
        print("ERROR: Please set FINNHUB_API_KEY environment variable")
        print("Get a free API key at: https://finnhub.io/")
        return
    
    print("=" * 60)
    print("Financial Sentiment Analysis - Example Usage")
    print("=" * 60)
    
    # Step 1: Load FinBERT Model
    print(f"\n[1/4] Loading FinBERT model...")
    tokenizer, model = load_finbert_model()
    print("✓ Model loaded successfully")
    
    # Step 2: Fetch News
    print(f"\n[2/4] Fetching news for {SYMBOL} (last {DAYS_BACK} days)...")
    client = FinnhubClient(api_key=API_KEY)
    articles = client.fetch_company_news(SYMBOL, days_back=DAYS_BACK, max_articles=20)
    print(f"✓ Found {len(articles)} articles")
    
    if not articles:
        print("No articles found. Exiting.")
        return
    
    # Step 3: Analyze Sentiment
    print(f"\n[3/4] Analyzing sentiment with FinBERT...")
    
    # Combine headline and summary for better analysis
    for article in articles:
        article['combined_text'] = f"{article['headline']} | {article['summary']}"
    
    analyzed_articles = analyze_news_articles(
        articles, 
        tokenizer=tokenizer, 
        model=model,
        text_field='combined_text'
    )
    print(f"✓ Analyzed {len(analyzed_articles)} articles")
    
    # Step 4: Generate Trading Signal
    print(f"\n[4/4] Generating trading signal...")
    sentiments = [a['sentiment'] for a in analyzed_articles if a.get('sentiment')]
    overall_sentiment = get_overall_sentiment(sentiments, method='weighted_average')
    signal_info = generate_signal_with_confidence(overall_sentiment)
    
    # Display Results
    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    
    print(f"\n📊 TRADING SIGNAL: {signal_info['signal']}")
    print(f"   Confidence: {signal_info['confidence']:.4f}")
    print(f"   Reasoning: {signal_info['reasoning']}")
    
    print(f"\n📈 SENTIMENT BREAKDOWN:")
    print(f"   Positive: {overall_sentiment['positive_score']:.2%}")
    print(f"   Negative: {overall_sentiment['negative_score']:.2%}")
    print(f"   Neutral:  {overall_sentiment['neutral_score']:.2%}")
    
    print(f"\n📰 SAMPLE ARTICLES:")
    for i, article in enumerate(analyzed_articles[:3], 1):
        sentiment = article.get('sentiment', {})
        print(f"\n   [{i}] {article['headline'][:60]}...")
        print(f"       Source: {article['source']}")
        print(f"       Sentiment: {sentiment.get('label', 'unknown').upper()} "
              f"(confidence: {sentiment.get('score', 0):.2%})")
    
    print("\n" + "=" * 60)
    print("✓ Analysis complete!")
    print("=" * 60)
    
    # Optional: Save results
    print(f"\n💾 To save results, use the dashboard's download feature")
    print(f"   Run: streamlit run src/dashboard/app.py")


if __name__ == "__main__":
    main()
