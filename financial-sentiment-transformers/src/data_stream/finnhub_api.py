"""
Finnhub API Client for Financial News and Market Data
Handles real-time news fetching with error handling and caching.
"""

import finnhub
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time


class FinnhubClient:
    """Enhanced Finnhub API client with caching and rate limiting."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Finnhub client.
        
        Args:
            api_key: Finnhub API key. If None, uses FINNHUB_API_KEY env variable.
        """
        self.api_key = api_key or os.getenv('FINNHUB_API_KEY')
        if not self.api_key:
            raise ValueError("FINNHUB_API_KEY not provided or set in environment")
        
        self.client = finnhub.Client(api_key=self.api_key)
        self._cache = {}
        self._last_request_time = 0
        self._rate_limit_delay = 1.0  # seconds between requests
    
    def _rate_limit(self):
        """Simple rate limiting to avoid API throttling."""
        elapsed = time.time() - self._last_request_time
        if elapsed < self._rate_limit_delay:
            time.sleep(self._rate_limit_delay - elapsed)
        self._last_request_time = time.time()
    
    def fetch_company_news(
        self, 
        symbol: str, 
        days_back: int = 7,
        max_articles: int = 50
    ) -> List[Dict]:
        """
        Fetch recent company news for a given stock symbol.
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
            days_back: Number of days to look back for news
            max_articles: Maximum number of articles to return
            
        Returns:
            List of news articles with headline, summary, source, and datetime
        """
        try:
            # Calculate date range
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days_back)
            
            # Format dates for API
            from_date = start_date.strftime('%Y-%m-%d')
            to_date = end_date.strftime('%Y-%m-%d')
            
            # Apply rate limiting
            self._rate_limit()
            
            # Fetch news
            news = self.client.company_news(symbol, _from=from_date, to=to_date)
            
            # Process and filter
            processed_news = []
            for article in news[:max_articles]:
                if article.get('headline') and article.get('summary'):
                    processed_news.append({
                        'headline': article['headline'],
                        'summary': article['summary'],
                        'source': article.get('source', 'Unknown'),
                        'url': article.get('url', ''),
                        'datetime': datetime.fromtimestamp(article['datetime']),
                        'related': article.get('related', symbol),
                        'sentiment': None  # To be filled by model
                    })
            
            return processed_news
            
        except Exception as e:
            print(f"Error fetching news for {symbol}: {str(e)}")
            return []
    
    def fetch_market_news(
        self,
        category: str = 'general',
        max_articles: int = 50
    ) -> List[Dict]:
        """
        Fetch general market news.
        
        Args:
            category: News category ('general', 'forex', 'crypto', 'merger')
            max_articles: Maximum number of articles to return
            
        Returns:
            List of news articles
        """
        try:
            self._rate_limit()
            news = self.client.general_news(category, min_id=0)
            
            processed_news = []
            for article in news[:max_articles]:
                if article.get('headline') and article.get('summary'):
                    processed_news.append({
                        'headline': article['headline'],
                        'summary': article['summary'],
                        'source': article.get('source', 'Unknown'),
                        'url': article.get('url', ''),
                        'datetime': datetime.fromtimestamp(article['datetime']),
                        'category': category,
                        'sentiment': None
                    })
            
            return processed_news
            
        except Exception as e:
            print(f"Error fetching market news: {str(e)}")
            return []
    
    def fetch_quote(self, symbol: str) -> Optional[Dict]:
        """
        Fetch current quote for a symbol.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with current price, change, etc.
        """
        try:
            self._rate_limit()
            quote = self.client.quote(symbol)
            
            return {
                'symbol': symbol,
                'current_price': quote.get('c', 0),
                'change': quote.get('d', 0),
                'percent_change': quote.get('dp', 0),
                'high': quote.get('h', 0),
                'low': quote.get('l', 0),
                'open': quote.get('o', 0),
                'previous_close': quote.get('pc', 0),
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            print(f"Error fetching quote for {symbol}: {str(e)}")
            return None


# Convenience functions for backward compatibility
def get_finnhub_client(api_key: Optional[str] = None) -> FinnhubClient:
    """Get or create Finnhub client instance."""
    return FinnhubClient(api_key=api_key)


def fetch_news(symbol: str, days_back: int = 7) -> List[Dict]:
    """
    Simple wrapper to fetch news for a symbol.
    
    Args:
        symbol: Stock ticker symbol
        days_back: Number of days to look back
        
    Returns:
        List of news articles
    """
    client = get_finnhub_client()
    return client.fetch_company_news(symbol, days_back=days_back)
