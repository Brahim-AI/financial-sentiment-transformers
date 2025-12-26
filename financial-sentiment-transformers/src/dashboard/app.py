"""
Financial Sentiment Analysis Dashboard
Modern real-time trading signals dashboard with premium design.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import sys
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_stream.finnhub_api import FinnhubClient
from preprocessing.text_cleaning import clean_text, combine_headline_summary
from model.finbert_model import load_finbert_model
from model.inference import predict_sentiment, analyze_news_articles, get_overall_sentiment
from trading.signal_generation import generate_signal, generate_signal_with_confidence, calculate_sharpe_ratio
from notifications.telegram_service import TelegramNotifier

# Page configuration
st.set_page_config(
    page_title="FinSentiment | Real-Time Trading Signals",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Dark Mode CSS with Glassmorphism
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
    
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #0f0f23 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Main Header */
    .main-header {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-radius: 20px;
        padding: 2rem 3rem;
        margin-bottom: 2rem;
        backdrop-filter: blur(20px);
        text-align: center;
    }
    
    .main-header h1 {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 50%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin: 0;
        letter-spacing: -0.5px;
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.7);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    
    /* Live Indicator */
    .live-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(239, 68, 68, 0.2);
        border: 1px solid rgba(239, 68, 68, 0.5);
        padding: 6px 16px;
        border-radius: 50px;
        font-size: 0.85rem;
        color: #ef4444;
        font-weight: 600;
        margin-left: 1rem;
    }
    
    .live-dot {
        width: 8px;
        height: 8px;
        background: #ef4444;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.5; transform: scale(1.2); }
    }
    
    /* Glass Card */
    .glass-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        backdrop-filter: blur(20px);
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .glass-card:hover {
        border-color: rgba(139, 92, 246, 0.4);
        transform: translateY(-2px);
        box-shadow: 0 20px 40px rgba(139, 92, 246, 0.1);
    }
    
    /* Signal Cards */
    .signal-card {
        border-radius: 16px;
        padding: 1.25rem;
        margin: 0.75rem 0;
        backdrop-filter: blur(20px);
        transition: all 0.3s ease;
        border-left: 4px solid;
    }
    
    .signal-card:hover {
        transform: translateX(8px);
    }
    
    .signal-buy {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15) 0%, rgba(34, 197, 94, 0.05) 100%);
        border-color: #22c55e;
        border: 1px solid rgba(34, 197, 94, 0.3);
        border-left: 4px solid #22c55e;
    }
    
    .signal-sell {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(239, 68, 68, 0.05) 100%);
        border-color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-left: 4px solid #ef4444;
    }
    
    .signal-hold {
        background: linear-gradient(135deg, rgba(250, 204, 21, 0.15) 0%, rgba(250, 204, 21, 0.05) 100%);
        border-color: #facc15;
        border: 1px solid rgba(250, 204, 21, 0.3);
        border-left: 4px solid #facc15;
    }
    
    .signal-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    
    .signal-symbol {
        font-size: 1.25rem;
        font-weight: 700;
        color: #fff;
        font-family: 'JetBrains Mono', monospace;
    }
    
    .signal-type {
        padding: 4px 12px;
        border-radius: 50px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .signal-type-buy {
        background: rgba(34, 197, 94, 0.3);
        color: #4ade80;
    }
    
    .signal-type-sell {
        background: rgba(239, 68, 68, 0.3);
        color: #f87171;
    }
    
    .signal-type-hold {
        background: rgba(250, 204, 21, 0.3);
        color: #fde047;
    }
    
    .signal-headline {
        color: rgba(255, 255, 255, 0.8);
        font-size: 0.9rem;
        line-height: 1.4;
        margin: 0.5rem 0;
    }
    
    .signal-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 0.75rem;
        padding-top: 0.75rem;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .signal-confidence {
        font-size: 0.85rem;
        color: rgba(255, 255, 255, 0.6);
    }
    
    .signal-time {
        font-size: 0.8rem;
        color: rgba(255, 255, 255, 0.4);
        font-family: 'JetBrains Mono', monospace;
    }
    
    /* Stats Cards */
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin: 1.5rem 0;
    }
    
    .stat-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        backdrop-filter: blur(20px);
        transition: all 0.3s ease;
    }
    
    .stat-card:hover {
        border-color: rgba(139, 92, 246, 0.4);
        transform: translateY(-4px);
    }
    
    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .stat-value.positive { background: linear-gradient(135deg, #22c55e 0%, #4ade80 100%); -webkit-background-clip: text; background-clip: text; }
    .stat-value.negative { background: linear-gradient(135deg, #ef4444 0%, #f87171 100%); -webkit-background-clip: text; background-clip: text; }
    .stat-value.neutral { background: linear-gradient(135deg, #facc15 0%, #fde047 100%); -webkit-background-clip: text; background-clip: text; }
    
    .stat-label {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.9rem;
        margin-top: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Section Headers */
    .section-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .section-header h2 {
        font-size: 1.5rem;
        font-weight: 700;
        color: #fff;
        margin: 0;
    }
    
    .section-header .badge {
        background: rgba(139, 92, 246, 0.3);
        color: #a78bfa;
        padding: 4px 12px;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    /* Trading Signal Display */
    .mega-signal {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.08) 0%, rgba(255, 255, 255, 0.02) 100%);
        border: 2px solid;
        border-radius: 24px;
        padding: 3rem;
        text-align: center;
        backdrop-filter: blur(30px);
        position: relative;
        overflow: hidden;
    }
    
    .mega-signal::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        border-radius: 24px 24px 0 0;
    }
    
    .mega-signal.buy { border-color: rgba(34, 197, 94, 0.5); }
    .mega-signal.buy::before { background: linear-gradient(90deg, #22c55e, #4ade80); }
    
    .mega-signal.sell { border-color: rgba(239, 68, 68, 0.5); }
    .mega-signal.sell::before { background: linear-gradient(90deg, #ef4444, #f87171); }
    
    .mega-signal.hold { border-color: rgba(250, 204, 21, 0.5); }
    .mega-signal.hold::before { background: linear-gradient(90deg, #facc15, #fde047); }
    
    .mega-signal-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
    }
    
    .mega-signal-text {
        font-size: 3rem;
        font-weight: 800;
        letter-spacing: 4px;
    }
    
    .mega-signal.buy .mega-signal-text { color: #4ade80; }
    .mega-signal.sell .mega-signal-text { color: #f87171; }
    .mega-signal.hold .mega-signal-text { color: #fde047; }
    
    .mega-signal-reason {
        color: rgba(255, 255, 255, 0.6);
        font-size: 1.1rem;
        margin-top: 1rem;
    }
    
    /* Refresh Button */
    .refresh-btn {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        border: none;
        border-radius: 12px;
        padding: 12px 24px;
        color: white;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }
    
    .refresh-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.4);
    }
    
    /* Telegram Status */
    .telegram-status {
        background: linear-gradient(135deg, rgba(0, 136, 204, 0.15) 0%, rgba(0, 136, 204, 0.05) 100%);
        border: 1px solid rgba(0, 136, 204, 0.3);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .telegram-status .icon {
        font-size: 1.5rem;
    }
    
    .telegram-status .text {
        color: #38bdf8;
        font-weight: 500;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f1a 0%, #1a1a2e 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: #fff !important;
    }
    
    /* Plotly Chart Container */
    .chart-container {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1rem;
        backdrop-filter: blur(20px);
    }
    
    /* Data Table Styling */
    .dataframe {
        background: transparent !important;
        color: #fff !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(139, 92, 246, 0.5);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(139, 92, 246, 0.7);
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_model():
    """Load and cache the FinBERT model."""
    try:
        tokenizer, model = load_finbert_model()
        return tokenizer, model
    except Exception as e:
        st.error(f"Error loading model: {str(e)}")
        return None, None


def fetch_and_analyze_live_signals(symbols: list, api_key: str, tokenizer, model, send_to_telegram: bool = True, limit_per_symbol: int = 5):
    """
    Fetch news from Finnhub API, analyze sentiment across multiple articles,
    and generate ONE aggregated signal per stock symbol.
    
    Args:
        symbols: List of stock symbols to analyze
        api_key: Finnhub API key
        tokenizer: FinBERT tokenizer
        model: FinBERT model
        send_to_telegram: Whether to send actionable signals to Telegram
        limit_per_symbol: Number of articles to analyze per symbol
        
    Returns:
        List of aggregated signals (one per symbol)
    """
    all_signals = []
    telegram_notifier = TelegramNotifier() if send_to_telegram else None
    
    try:
        client = FinnhubClient(api_key=api_key)
        
        for symbol in symbols:
            try:
                # Fetch news from Finnhub
                articles = client.fetch_company_news(
                    symbol=symbol,
                    days_back=1,  # Last 24 hours
                    max_articles=limit_per_symbol
                )
                
                if not articles:
                    print(f"No articles found for {symbol}")
                    continue
                
                # Analyze sentiment for each article
                analyzed_articles = []
                for article in articles:
                    text = f"{article.get('headline', '')}. {article.get('summary', '')}"
                    
                    if not text.strip():
                        continue
                    
                    # Analyze sentiment
                    sentiment = predict_sentiment(text, tokenizer=tokenizer, model=model)
                    article['sentiment'] = sentiment
                    article['combined_text'] = text
                    analyzed_articles.append(article)
                
                if not analyzed_articles:
                    print(f"No valid articles for {symbol}")
                    continue
                
                # Get overall sentiment from all articles (aggregated)
                sentiments = [a['sentiment'] for a in analyzed_articles]
                overall_sentiment = get_overall_sentiment(sentiments, method='weighted_average')
                
                # Generate ONE signal based on aggregated sentiment
                signal_info = generate_signal_with_confidence(overall_sentiment)
                
                # Combine headlines for display
                top_headlines = [a.get('headline', '')[:80] for a in analyzed_articles[:3]]
                combined_headline = " | ".join(top_headlines)
                
                # Create aggregated signal record
                signal = {
                    'timestamp': datetime.now().isoformat(),
                    'symbol': symbol,
                    'headline': combined_headline,
                    'signal': signal_info['signal'],
                    'confidence': signal_info['confidence'],
                    'reasoning': signal_info['reasoning'],
                    'sentiment': overall_sentiment,
                    'source': 'Finnhub (Aggregated)',
                    'news_datetime': datetime.now().isoformat(),
                    'articles_analyzed': len(analyzed_articles),
                    'top_headline': analyzed_articles[0].get('headline', '') if analyzed_articles else ''
                }
                
                all_signals.append(signal)
                print(f"✅ {symbol}: {signal['signal']} signal (analyzed {len(analyzed_articles)} articles)")
                
                # Send to Telegram if actionable and enabled
                if send_to_telegram and signal['signal'] in ['BUY', 'SELL'] and telegram_notifier and telegram_notifier.is_configured():
                    # Use the first headline for Telegram (cleaner)
                    telegram_notifier.send_signal_alert(
                        symbol=symbol,
                        signal=signal['signal'],
                        confidence=signal['confidence'],
                        headline=f"{signal['top_headline']} (+{signal['articles_analyzed']-1} more articles)",
                        reasoning=signal['reasoning']
                    )
                        
            except Exception as e:
                print(f"❌ Error processing {symbol}: {e}")
                continue
        
        # Sort by signal priority (BUY/SELL first, then HOLD)
        signal_priority = {'BUY': 0, 'SELL': 1, 'HOLD': 2}
        all_signals.sort(key=lambda x: (signal_priority.get(x['signal'], 3), x['timestamp']), reverse=True)
        
        return all_signals
        
    except Exception as e:
        print(f"❌ Error fetching live signals: {e}")
        return []


def get_signal_stats(signals):
    """Calculate statistics from signals."""
    if not signals:
        return {'total': 0, 'buy': 0, 'sell': 0, 'hold': 0}
    
    stats = {'total': len(signals), 'buy': 0, 'sell': 0, 'hold': 0}
    for s in signals:
        signal_type = s.get('signal', 'HOLD').lower()
        if signal_type in stats:
            stats[signal_type] += 1
    return stats


def display_header():
    """Display the main header."""
    st.markdown("""
    <div class="main-header">
        <h1>🚀 FinSentiment AI</h1>
        <p>Real-Time Financial Sentiment Analysis & Trading Signals</p>
        <div style="margin-top: 1rem;">
            <span class="live-indicator">
                <span class="live-dot"></span>
                LIVE
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_stats(signals):
    """Display statistics cards."""
    stats = get_signal_stats(signals)
    
    st.markdown(f"""
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-value">{stats['total']}</div>
            <div class="stat-label">Total Signals</div>
        </div>
        <div class="stat-card">
            <div class="stat-value positive">{stats['buy']}</div>
            <div class="stat-label">Buy Signals</div>
        </div>
        <div class="stat-card">
            <div class="stat-value negative">{stats['sell']}</div>
            <div class="stat-label">Sell Signals</div>
        </div>
        <div class="stat-card">
            <div class="stat-value neutral">{stats['hold']}</div>
            <div class="stat-label">Hold Signals</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def display_live_signals():
    """Display the live trading signals section using Finnhub API."""
    
    # Get API key and symbols from session state or sidebar
    api_key = st.session_state.get('api_key') or os.getenv('FINNHUB_API_KEY', '')
    
    # Section Header
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        st.markdown("""
        <div class="section-header">
            <h2>📡 Live Trading Signals</h2>
            <span class="badge">Real-Time from Finnhub</span>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        auto_send_telegram = st.checkbox("📱 Auto-Send", value=True, key="auto_telegram", help="Automatically send BUY/SELL signals to Telegram")
    
    with col3:
        if st.button("🔄 Refresh", key="refresh_live_signals"):
            st.cache_data.clear()
            st.rerun()
    
    # Check if API key is configured
    if not api_key:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🔑</div>
            <div style="color: #fff; font-size: 1.2rem; font-weight: 600; margin-bottom: 0.5rem;">API Key Required</div>
            <div style="color: rgba(255,255,255,0.6);">Set FINNHUB_API_KEY in your .env file or enter it in the sidebar</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Configure symbols to monitor
    with st.expander("⚙️ Configure Monitored Symbols", expanded=False):
        default_symbols = st.text_input(
            "Stock Symbols (comma-separated)",
            value="AAPL,TSLA,GOOGL,MSFT,AMZN",
            help="Enter symbols separated by commas"
        )
        symbols = [s.strip().upper() for s in default_symbols.split(',') if s.strip()]
        
        articles_per_symbol = st.slider("Articles per symbol", 1, 10, 3)
    
    # Load model
    tokenizer, model = load_model()
    if tokenizer is None or model is None:
        st.error("Failed to load FinBERT model")
        return
    
    # Fetch and analyze signals
    with st.spinner(f"🔄 Fetching and analyzing news for {', '.join(symbols)}..."):
        signals = fetch_and_analyze_live_signals(
            symbols=symbols,
            api_key=api_key,
            tokenizer=tokenizer,
            model=model,
            send_to_telegram=auto_send_telegram,
            limit_per_symbol=articles_per_symbol
        )
    
    # Display Stats
    display_stats(signals)
    
    # Info caption
    if auto_send_telegram:
        st.caption("🔄 BUY/SELL signals are automatically sent to Telegram • 📊 Powered by Finnhub API + FinBERT")
    else:
        st.caption("📊 Powered by Finnhub API + FinBERT")
    
    if not signals:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📭</div>
            <div style="color: #fff; font-size: 1.2rem; font-weight: 600; margin-bottom: 0.5rem;">No Signals Found</div>
            <div style="color: rgba(255,255,255,0.6);">No news articles found for the configured symbols in the last 24 hours</div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Display Signal Cards
    for signal in signals[:20]:  # Show top 20
        signal_type = signal.get('signal', 'HOLD').upper()
        symbol = signal.get('symbol', 'N/A')
        confidence = signal.get('confidence', 0)
        headline = signal.get('headline', 'No headline')[:150]
        timestamp = signal.get('timestamp', '')[:19]
        articles_count = signal.get('articles_analyzed', 1)
        
        signal_class = f"signal-{signal_type.lower()}"
        type_class = f"signal-type-{signal_type.lower()}"
        
        if signal_type == 'BUY':
            emoji = '📈'
        elif signal_type == 'SELL':
            emoji = '📉'
        else:
            emoji = '⏸️'
        
        st.markdown(f"""
        <div class="signal-card {signal_class}">
            <div class="signal-header">
                <span class="signal-symbol">{emoji} {symbol}</span>
                <span class="signal-type {type_class}">{signal_type}</span>
            </div>
            <div class="signal-headline">{headline}...</div>
            <div class="signal-meta">
                <span class="signal-confidence">Confidence: {confidence:.1%} · {articles_count} articles analyzed</span>
                <span class="signal-time">{timestamp}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def display_telegram_status():
    """Display Telegram connection status."""
    notifier = TelegramNotifier()
    
    if notifier.is_configured():
        st.markdown("""
        <div class="telegram-status">
            <span class="icon">📱</span>
            <span class="text">Telegram Notifications Active - Signals sent to your Telegram</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="glass-card" style="border-color: rgba(250, 204, 21, 0.3);">
            <div style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">⚠️</span>
                <span style="color: #fde047;">Telegram not configured - Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


def create_sentiment_gauge(overall_sentiment):
    """Create a modern sentiment gauge chart."""
    positive = overall_sentiment.get('positive_score', 0)
    negative = overall_sentiment.get('negative_score', 0)
    neutral = overall_sentiment.get('neutral_score', 0)
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=positive * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Bullish Score", 'font': {'size': 20, 'color': 'white'}},
        delta={'reference': 50, 'increasing': {'color': "#22c55e"}, 'decreasing': {'color': "#ef4444"}},
        number={'font': {'size': 40, 'color': 'white'}, 'suffix': '%'},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "rgba(255,255,255,0.3)"},
            'bar': {'color': "#8b5cf6"},
            'bgcolor': "rgba(255,255,255,0.05)",
            'borderwidth': 2,
            'bordercolor': "rgba(255,255,255,0.1)",
            'steps': [
                {'range': [0, 40], 'color': 'rgba(239, 68, 68, 0.3)'},
                {'range': [40, 60], 'color': 'rgba(250, 204, 21, 0.3)'},
                {'range': [60, 100], 'color': 'rgba(34, 197, 94, 0.3)'}
            ],
            'threshold': {
                'line': {'color': "#22c55e", 'width': 4},
                'thickness': 0.75,
                'value': 60
            }
        }
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'},
        height=300,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    
    return fig


def create_sentiment_donut(overall_sentiment):
    """Create a modern donut chart for sentiment breakdown."""
    labels = ['Positive', 'Negative', 'Neutral']
    values = [
        overall_sentiment.get('positive_score', 0),
        overall_sentiment.get('negative_score', 0),
        overall_sentiment.get('neutral_score', 0)
    ]
    colors = ['#22c55e', '#ef4444', '#facc15']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=.65,
        marker=dict(colors=colors, line=dict(color='rgba(0,0,0,0.3)', width=2)),
        textinfo='percent',
        textfont=dict(size=14, color='white'),
        hoverinfo='label+percent'
    )])
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'},
        height=300,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5,
            font=dict(color='white')
        ),
        margin=dict(l=20, r=20, t=20, b=60),
        annotations=[dict(
            text='Sentiment<br>Breakdown',
            x=0.5, y=0.5,
            font_size=14,
            font_color='rgba(255,255,255,0.7)',
            showarrow=False
        )]
    )
    
    return fig


def create_timeline_chart(articles):
    """Create a modern timeline chart."""
    if not articles:
        return None
    
    df = pd.DataFrame([{
        'datetime': article.get('datetime', datetime.now()),
        'positive': article.get('sentiment', {}).get('positive_score', 0),
        'negative': article.get('sentiment', {}).get('negative_score', 0),
        'headline': article.get('headline', '')[:40]
    } for article in articles if article.get('sentiment')])
    
    if df.empty:
        return None
    
    df = df.sort_values('datetime')
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df['datetime'],
        y=df['positive'],
        name='Bullish',
        mode='lines+markers',
        line=dict(color='#22c55e', width=3),
        marker=dict(size=8, color='#22c55e'),
        fill='tozeroy',
        fillcolor='rgba(34, 197, 94, 0.1)'
    ))
    
    fig.add_trace(go.Scatter(
        x=df['datetime'],
        y=df['negative'],
        name='Bearish',
        mode='lines+markers',
        line=dict(color='#ef4444', width=3),
        marker=dict(size=8, color='#ef4444'),
        fill='tozeroy',
        fillcolor='rgba(239, 68, 68, 0.1)'
    ))
    
    fig.update_layout(
        title=dict(text='Sentiment Timeline', font=dict(color='white', size=16)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': 'white'},
        height=350,
        hovermode='x unified',
        xaxis=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.1)',
            tickfont=dict(color='rgba(255,255,255,0.7)')
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(255,255,255,0.1)',
            tickfont=dict(color='rgba(255,255,255,0.7)'),
            range=[0, 1]
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color='white')
        ),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig


def display_mega_signal(signal_info, symbol):
    """Display the main trading signal in mega format."""
    signal = signal_info['signal']
    signal_class = signal.lower()
    
    if signal == 'BUY':
        icon = '📈'
    elif signal == 'SELL':
        icon = '📉'
    else:
        icon = '⏸️'
    
    st.markdown(f"""
    <div class="mega-signal {signal_class}">
        <div class="mega-signal-icon">{icon}</div>
        <div class="mega-signal-text">{signal}</div>
        <div style="color: rgba(255,255,255,0.5); font-size: 1.5rem; margin-top: 0.5rem;">{symbol}</div>
        <div class="mega-signal-reason">{signal_info['reasoning']}</div>
        <div style="margin-top: 1.5rem;">
            <span style="background: rgba(255,255,255,0.1); padding: 8px 20px; border-radius: 50px; color: rgba(255,255,255,0.8);">
                Confidence: {signal_info['confidence']:.1%}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def main():
    # Header
    display_header()
    
    # Telegram Status
    display_telegram_status()
    
    # Live Signals Section
    display_live_signals()
    
    # Divider
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <div style="font-size: 2rem;">🧠</div>
            <div style="font-size: 1.2rem; font-weight: 700; color: #fff; margin-top: 0.5rem;">FinBERT AI</div>
            <div style="color: rgba(255,255,255,0.5); font-size: 0.85rem;">Sentiment Analysis Engine</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # API Key
        default_api_key = os.environ.get("FINNHUB_API_KEY", "")
        api_key = st.text_input(
            "🔑 Finnhub API Key",
            value=default_api_key,
            type="password",
            help="Get free API key at finnhub.io"
        )
        
        # Store in session state for access across the app
        st.session_state['api_key'] = api_key
        
        # Stock Symbol
        symbol = st.text_input(
            "📊 Stock Symbol",
            value="AAPL",
            help="e.g., AAPL, TSLA, GOOGL, MSFT"
        ).upper()
        
        # Quick symbols
        st.markdown("**Quick Select:**")
        quick_cols = st.columns(4)
        quick_symbols = ['AAPL', 'TSLA', 'GOOGL', 'MSFT']
        for i, sym in enumerate(quick_symbols):
            if quick_cols[i].button(sym, key=f"quick_{sym}"):
                symbol = sym
        
        st.markdown("---")
        
        # Settings
        days_back = st.slider("📅 Days of News", 1, 30, 7)
        max_articles = st.slider("📰 Max Articles", 5, 100, 20, step=5)
        
        st.markdown("---")
        
        # Analyze Button
        analyze_button = st.button("🚀 Analyze Now", type="primary", use_container_width=True)
        
        # Send to Telegram option
        send_telegram = st.checkbox("📱 Send to Telegram", value=True)
        
        st.markdown("---")
        
        # About
        st.markdown("""
        <div style="color: rgba(255,255,255,0.6); font-size: 0.85rem;">
            <strong style="color: #fff;">Signal Logic:</strong><br>
            🟢 BUY: Positive > 60%<br>
            🔴 SELL: Negative > 60%<br>
            🟡 HOLD: Otherwise
        </div>
        """, unsafe_allow_html=True)
    
    # Main Analysis Section
    if not api_key:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 3rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🔑</div>
            <div style="color: #fff; font-size: 1.3rem; font-weight: 600; margin-bottom: 1rem;">API Key Required</div>
            <div style="color: rgba(255,255,255,0.6); max-width: 400px; margin: 0 auto;">
                Enter your Finnhub API key in the sidebar to start analyzing financial sentiment.
                <br><br>
                Get a free key at <a href="https://finnhub.io" target="_blank" style="color: #8b5cf6;">finnhub.io</a>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return
    
    if analyze_button:
        # Section Header
        st.markdown(f"""
        <div class="section-header">
            <h2>📊 Analysis Results</h2>
            <span class="badge">{symbol}</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Load Model
        with st.spinner("🧠 Loading FinBERT Model..."):
            tokenizer, model = load_model()
        
        if tokenizer is None:
            st.error("Failed to load model")
            return
        
        # Fetch News
        with st.spinner(f"📰 Fetching news for {symbol}..."):
            try:
                client = FinnhubClient(api_key=api_key)
                articles = client.fetch_company_news(
                    symbol=symbol,
                    days_back=days_back,
                    max_articles=max_articles
                )
                
                if not articles:
                    st.warning(f"No news found for {symbol}")
                    return
                    
            except Exception as e:
                st.error(f"Error fetching news: {str(e)}")
                return
        
        # Analyze Sentiment
        with st.spinner("🤖 Analyzing sentiment..."):
            try:
                for article in articles:
                    article['combined_text'] = combine_headline_summary(
                        article['headline'],
                        article['summary']
                    )
                
                analyzed_articles = analyze_news_articles(
                    articles,
                    tokenizer=tokenizer,
                    model=model,
                    text_field='combined_text'
                )
                
                sentiments = [a['sentiment'] for a in analyzed_articles if a.get('sentiment')]
                overall_sentiment = get_overall_sentiment(sentiments, method='weighted_average')
                signal_info = generate_signal_with_confidence(overall_sentiment)
                
            except Exception as e:
                st.error(f"Error analyzing: {str(e)}")
                return
        
        # Display Mega Signal
        display_mega_signal(signal_info, symbol)
        
        # Send to Telegram if enabled
        if send_telegram and signal_info['signal'] in ['BUY', 'SELL']:
            notifier = TelegramNotifier()
            if notifier.is_configured():
                headline = articles[0]['headline'] if articles else "Manual Analysis"
                success = notifier.send_signal_alert(
                    symbol=symbol,
                    signal=signal_info['signal'],
                    confidence=signal_info['confidence'],
                    headline=headline,
                    reasoning=signal_info['reasoning']
                )
                if success:
                    st.success("📱 Signal sent to Telegram!")
        
        # Charts Row
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            gauge_chart = create_sentiment_gauge(overall_sentiment)
            st.plotly_chart(gauge_chart, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            donut_chart = create_sentiment_donut(overall_sentiment)
            st.plotly_chart(donut_chart, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Timeline Chart
        timeline_chart = create_timeline_chart(analyzed_articles)
        if timeline_chart:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.plotly_chart(timeline_chart, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # News Table
        st.markdown("""
        <div class="section-header">
            <h2>📰 Analyzed Articles</h2>
            <span class="badge">{} articles</span>
        </div>
        """.format(len(analyzed_articles)), unsafe_allow_html=True)
        
        # Create DataFrame
        news_df = pd.DataFrame([{
            'Time': article['datetime'].strftime('%Y-%m-%d %H:%M'),
            'Headline': article['headline'][:80] + '...' if len(article['headline']) > 80 else article['headline'],
            'Source': article['source'],
            'Sentiment': article.get('sentiment', {}).get('label', 'unknown').upper(),
            'Confidence': f"{article.get('sentiment', {}).get('score', 0):.1%}"
        } for article in analyzed_articles])
        
        st.dataframe(
            news_df,
            use_container_width=True,
            hide_index=True
        )
        
        # Download Button
        csv = news_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Analysis",
            data=csv,
            file_name=f"{symbol}_sentiment_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )


if __name__ == "__main__":
    main()
