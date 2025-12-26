"""
Kafka Producer for Financial News
Continuously fetches news from Finnhub and publishes to Kafka topic.
"""

import json
import time
import signal
import sys
import os
from datetime import datetime
from typing import List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from confluent_kafka import Producer
    from confluent_kafka.admin import AdminClient, NewTopic
except ImportError:
    print("Error: confluent-kafka not installed. Run: pip install confluent-kafka")
    sys.exit(1)

from src.data_stream.finnhub_api import FinnhubClient


class FinancialNewsProducer:
    """
    Kafka producer that continuously fetches financial news from Finnhub
    and publishes to the 'financial_news' topic.
    """
    
    TOPIC_NAME = "financial_news"
    
    def __init__(
        self,
        symbols: Optional[List[str]] = None,
        poll_interval: int = 60,
        bootstrap_servers: Optional[str] = None
    ):
        """
        Initialize the Kafka producer.
        
        Args:
            symbols: List of stock symbols to monitor. Defaults to env variable.
            poll_interval: Seconds between news fetches. Defaults to env variable.
            bootstrap_servers: Kafka broker address. Defaults to env variable.
        """
        # Load configuration from environment
        self.bootstrap_servers = bootstrap_servers or os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"
        )
        
        symbols_env = os.getenv("KAFKA_SYMBOLS", "AAPL,TSLA,GOOGL")
        self.symbols = symbols or symbols_env.split(",")
        
        self.poll_interval = poll_interval or int(os.getenv("KAFKA_POLL_INTERVAL", "60"))
        
        # Initialize Kafka producer
        self.producer_config = {
            'bootstrap.servers': self.bootstrap_servers,
            'client.id': 'financial-news-producer',
            'acks': 'all',
            'retries': 3,
            'retry.backoff.ms': 1000,
        }
        
        self.producer: Optional[Producer] = None
        self.finnhub_client: Optional[FinnhubClient] = None
        self._running = False
        self._processed_ids = set()  # Track processed article IDs to avoid duplicates
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print("\n📛 Shutdown signal received. Stopping producer...")
        self.stop()
    
    def _delivery_callback(self, err, msg):
        """Callback for message delivery confirmation."""
        if err:
            print(f"❌ Message delivery failed: {err}")
        else:
            print(f"✅ Message delivered to {msg.topic()} [{msg.partition()}]")
    
    def _ensure_topic_exists(self):
        """Create the Kafka topic if it doesn't exist."""
        try:
            admin_client = AdminClient({'bootstrap.servers': self.bootstrap_servers})
            
            # Check existing topics
            metadata = admin_client.list_topics(timeout=10)
            if self.TOPIC_NAME in metadata.topics:
                print(f"📌 Topic '{self.TOPIC_NAME}' already exists")
                return
            
            # Create topic
            new_topic = NewTopic(
                topic=self.TOPIC_NAME,
                num_partitions=3,
                replication_factor=1
            )
            
            futures = admin_client.create_topics([new_topic])
            for topic, future in futures.items():
                try:
                    future.result()
                    print(f"✅ Created topic: {topic}")
                except Exception as e:
                    print(f"⚠️ Topic creation warning: {e}")
                    
        except Exception as e:
            print(f"⚠️ Could not verify/create topic (may already exist): {e}")
    
    def connect(self) -> bool:
        """
        Establish connection to Kafka broker and Finnhub.
        
        Returns:
            True if connection successful, False otherwise.
        """
        try:
            # Initialize Kafka producer
            print(f"🔌 Connecting to Kafka at {self.bootstrap_servers}...")
            self.producer = Producer(self.producer_config)
            
            # Ensure topic exists
            self._ensure_topic_exists()
            
            # Initialize Finnhub client
            print("🔌 Initializing Finnhub client...")
            self.finnhub_client = FinnhubClient()
            
            print("✅ All connections established successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def _serialize_article(self, article: dict, symbol: str) -> str:
        """Serialize article to JSON string for Kafka."""
        # Convert datetime to ISO format string
        article_copy = article.copy()
        if 'datetime' in article_copy and hasattr(article_copy['datetime'], 'isoformat'):
            article_copy['datetime'] = article_copy['datetime'].isoformat()
        
        article_copy['symbol'] = symbol
        article_copy['published_at'] = datetime.now().isoformat()
        
        return json.dumps(article_copy)
    
    def publish_news(self, symbol: str) -> int:
        """
        Fetch and publish news for a single symbol.
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Number of articles published
        """
        if not self.finnhub_client or not self.producer:
            print("❌ Not connected. Call connect() first.")
            return 0
        
        try:
            # Fetch recent news (last 1 day to get fresh news)
            articles = self.finnhub_client.fetch_company_news(
                symbol=symbol,
                days_back=1,
                max_articles=10
            )
            
            if not articles:
                print(f"📭 No news found for {symbol}")
                return 0
            
            published_count = 0
            for article in articles:
                # Create unique ID for deduplication
                article_id = f"{symbol}_{article.get('headline', '')[:50]}_{article.get('datetime', '')}"
                
                if article_id in self._processed_ids:
                    continue
                
                # Serialize and publish
                message = self._serialize_article(article, symbol)
                
                self.producer.produce(
                    topic=self.TOPIC_NAME,
                    key=symbol.encode('utf-8'),
                    value=message.encode('utf-8'),
                    callback=self._delivery_callback
                )
                
                self._processed_ids.add(article_id)
                published_count += 1
            
            # Flush to ensure delivery
            self.producer.flush(timeout=5)
            
            if published_count > 0:
                print(f"📤 Published {published_count} articles for {symbol}")
            
            return published_count
            
        except Exception as e:
            print(f"❌ Error publishing news for {symbol}: {e}")
            return 0
    
    def start(self):
        """
        Start the continuous news fetching and publishing loop.
        This is the main entry point for the producer.
        """
        if not self.connect():
            print("❌ Failed to connect. Exiting.")
            return
        
        self._running = True
        print(f"\n🚀 Starting Financial News Producer")
        print(f"📊 Monitoring symbols: {', '.join(self.symbols)}")
        print(f"⏱️ Poll interval: {self.poll_interval} seconds")
        print(f"🎯 Publishing to topic: {self.TOPIC_NAME}")
        print("-" * 50)
        
        while self._running:
            try:
                total_published = 0
                
                for symbol in self.symbols:
                    if not self._running:
                        break
                    count = self.publish_news(symbol)
                    total_published += count
                
                if total_published > 0:
                    print(f"📊 Cycle complete: {total_published} total articles published")
                else:
                    print(f"💤 No new articles found this cycle")
                
                # Wait for next poll interval
                if self._running:
                    print(f"⏳ Waiting {self.poll_interval} seconds until next fetch...")
                    time.sleep(self.poll_interval)
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error in main loop: {e}")
                time.sleep(5)  # Brief pause before retry
        
        self.stop()
    
    def stop(self):
        """Stop the producer and clean up resources."""
        self._running = False
        
        if self.producer:
            print("🔄 Flushing remaining messages...")
            self.producer.flush(timeout=10)
            print("✅ Producer stopped gracefully")


def main():
    """Entry point for running the producer."""
    print("=" * 60)
    print("   Financial News Kafka Producer")
    print("=" * 60)
    
    producer = FinancialNewsProducer()
    producer.start()


if __name__ == "__main__":
    main()
