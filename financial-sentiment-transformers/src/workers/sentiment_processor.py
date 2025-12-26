"""
Sentiment Processing Worker
Consumes news from Kafka, analyzes sentiment, generates signals, and triggers notifications.
"""

import json
import signal
import sys
import os
from datetime import datetime
from typing import Optional, Dict, List
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    from confluent_kafka import Consumer, KafkaError, KafkaException
except ImportError:
    print("Error: confluent-kafka not installed. Run: pip install confluent-kafka")
    sys.exit(1)

from src.model.finbert_model import load_finbert_model
from src.model.inference import predict_sentiment
from src.trading.signal_generation import generate_signal_with_confidence
from src.notifications.email_service import EmailNotifier
from src.notifications.telegram_service import TelegramNotifier


class SentimentProcessor:
    """
    Kafka consumer that processes financial news messages,
    performs sentiment analysis, generates trading signals,
    and triggers email notifications for actionable signals.
    """
    
    TOPIC_NAME = "financial_news"
    SIGNALS_FILE = "data/processed_signals.json"
    MAX_STORED_SIGNALS = 100  # Maximum signals to keep in storage
    
    def __init__(
        self,
        bootstrap_servers: Optional[str] = None,
        group_id: str = "sentiment-processor-group",
        email_notifier: Optional[EmailNotifier] = None,
        telegram_notifier: Optional[TelegramNotifier] = None
    ):
        """
        Initialize the sentiment processor.
        
        Args:
            bootstrap_servers: Kafka broker address. Defaults to env variable.
            group_id: Kafka consumer group ID.
            email_notifier: Optional pre-configured email notifier.
        """
        self.bootstrap_servers = bootstrap_servers or os.getenv(
            "KAFKA_BOOTSTRAP_SERVERS", "localhost:9092"
        )
        self.group_id = group_id
        
        # Consumer configuration
        self.consumer_config = {
            'bootstrap.servers': self.bootstrap_servers,
            'group.id': self.group_id,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': True,
            'auto.commit.interval.ms': 5000,
        }
        
        self.consumer: Optional[Consumer] = None
        self.tokenizer = None
        self.model = None
        self.email_notifier = email_notifier or EmailNotifier()
        self.telegram_notifier = telegram_notifier or TelegramNotifier()
        self._running = False
        
        # Ensure data directory exists
        self._ensure_data_dir()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print("\n📛 Shutdown signal received. Stopping processor...")
        self.stop()
    
    def _ensure_data_dir(self):
        """Ensure the data directory exists."""
        data_dir = Path(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) / "data"
        data_dir.mkdir(exist_ok=True)
        
        # Initialize signals file if it doesn't exist
        signals_path = data_dir / "processed_signals.json"
        if not signals_path.exists():
            with open(signals_path, 'w') as f:
                json.dump([], f)
    
    def _get_signals_path(self) -> Path:
        """Get the path to the signals JSON file."""
        return Path(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) / self.SIGNALS_FILE
    
    def connect(self) -> bool:
        """
        Establish connection to Kafka and load the ML model.
        
        Returns:
            True if connection successful, False otherwise.
        """
        try:
            # Load FinBERT model
            print("🤖 Loading FinBERT model...")
            self.tokenizer, self.model = load_finbert_model()
            print("✅ Model loaded successfully!")
            
            # Initialize Kafka consumer
            print(f"🔌 Connecting to Kafka at {self.bootstrap_servers}...")
            self.consumer = Consumer(self.consumer_config)
            self.consumer.subscribe([self.TOPIC_NAME])
            print(f"✅ Subscribed to topic: {self.TOPIC_NAME}")
            
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def process_message(self, message_data: dict) -> Optional[dict]:
        """
        Process a single news message: analyze sentiment and generate signal.
        
        Args:
            message_data: Parsed news article data
            
        Returns:
            Processed signal dictionary or None if processing fails
        """
        try:
            symbol = message_data.get('symbol', 'UNKNOWN')
            headline = message_data.get('headline', '')
            summary = message_data.get('summary', '')
            
            # Combine headline and summary for analysis
            text = f"{headline}. {summary}" if summary else headline
            
            if not text.strip():
                print(f"⚠️ Skipping empty message for {symbol}")
                return None
            
            # Analyze sentiment
            sentiment = predict_sentiment(
                text,
                tokenizer=self.tokenizer,
                model=self.model
            )
            
            # Generate trading signal
            signal_info = generate_signal_with_confidence(sentiment)
            
            # Create processed signal record
            processed_signal = {
                'timestamp': datetime.now().isoformat(),
                'symbol': symbol,
                'headline': headline,
                'signal': signal_info['signal'],
                'confidence': signal_info['confidence'],
                'reasoning': signal_info['reasoning'],
                'sentiment': {
                    'label': sentiment['label'],
                    'score': sentiment['score'],
                    'positive_score': sentiment['positive_score'],
                    'negative_score': sentiment['negative_score'],
                    'neutral_score': sentiment['neutral_score']
                },
                'source': message_data.get('source', 'Unknown'),
                'news_datetime': message_data.get('datetime', '')
            }
            
            return processed_signal
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            return None
    
    def _store_signal(self, signal_data: dict):
        """Store a processed signal to the JSON file."""
        try:
            signals_path = self._get_signals_path()
            
            # Load existing signals (handle corrupted file)
            signals = []
            if signals_path.exists():
                try:
                    with open(signals_path, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            signals = json.loads(content)
                        else:
                            signals = []
                except (json.JSONDecodeError, ValueError):
                    print("⚠️ Corrupted signals file, resetting...")
                    signals = []
            
            # Add new signal at the beginning (most recent first)
            signals.insert(0, signal_data)
            
            # Limit stored signals
            signals = signals[:self.MAX_STORED_SIGNALS]
            
            # Save back with proper encoding
            with open(signals_path, 'w', encoding='utf-8') as f:
                json.dump(signals, f, indent=2, ensure_ascii=False)
            
            print(f"   💾 Signal stored ({len(signals)} total)")
                
        except Exception as e:
            print(f"⚠️ Error storing signal: {e}")
    
    def start(self):
        """
        Start the sentiment processing loop.
        This is the main entry point for the processor.
        """
        if not self.connect():
            print("❌ Failed to connect. Exiting.")
            return
        
        self._running = True
        print("\n🚀 Starting Sentiment Processor")
        print(f"📥 Consuming from topic: {self.TOPIC_NAME}")
        print(f"📧 Email notifications: {'Enabled' if self.email_notifier.is_configured() else 'Disabled'}")
        print(f"📱 Telegram notifications: {'Enabled' if self.telegram_notifier.is_configured() else 'Disabled'}")
        print("-" * 50)
        
        messages_processed = 0
        signals_generated = {'BUY': 0, 'SELL': 0, 'HOLD': 0}
        
        try:
            while self._running:
                # Poll for messages
                msg = self.consumer.poll(timeout=1.0)
                
                if msg is None:
                    continue
                
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        # End of partition, not an error
                        continue
                    else:
                        print(f"❌ Kafka error: {msg.error()}")
                        continue
                
                try:
                    # Parse message
                    message_data = json.loads(msg.value().decode('utf-8'))
                    symbol = message_data.get('symbol', 'UNKNOWN')
                    
                    print(f"\n📨 Processing news for {symbol}...")
                    
                    # Process the message
                    processed_signal = self.process_message(message_data)
                    
                    if processed_signal:
                        signal_type = processed_signal['signal']
                        confidence = processed_signal['confidence']
                        
                        # Log the result
                        emoji = {'BUY': '🟢', 'SELL': '🔴', 'HOLD': '🟡'}.get(signal_type, '⚪')
                        print(f"   {emoji} Signal: {signal_type} (confidence: {confidence:.2%})")
                        print(f"   📰 {processed_signal['headline'][:60]}...")
                        
                        # Store the signal
                        self._store_signal(processed_signal)
                        
                        # Update counters
                        messages_processed += 1
                        signals_generated[signal_type] = signals_generated.get(signal_type, 0) + 1
                        
                        # Send notifications for actionable signals
                        if signal_type in ['BUY', 'SELL']:
                            # Send Telegram notification (primary)
                            self.telegram_notifier.send_signal_alert(
                                symbol=symbol,
                                signal=signal_type,
                                confidence=confidence,
                                headline=processed_signal['headline'],
                                reasoning=processed_signal['reasoning']
                            )
                            
                            # Send email notification (secondary)
                            self.email_notifier.send_signal_alert(
                                symbol=symbol,
                                signal=signal_type,
                                confidence=confidence,
                                headline=processed_signal['headline'],
                                reasoning=processed_signal['reasoning']
                            )
                        
                except json.JSONDecodeError as e:
                    print(f"⚠️ Failed to parse message: {e}")
                except Exception as e:
                    print(f"❌ Error processing message: {e}")
                    
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
            
            # Print summary
            print("\n" + "=" * 50)
            print("📊 Processing Summary")
            print("=" * 50)
            print(f"   Total messages processed: {messages_processed}")
            print(f"   🟢 BUY signals: {signals_generated.get('BUY', 0)}")
            print(f"   🔴 SELL signals: {signals_generated.get('SELL', 0)}")
            print(f"   🟡 HOLD signals: {signals_generated.get('HOLD', 0)}")
    
    def stop(self):
        """Stop the processor and clean up resources."""
        self._running = False
        
        if self.consumer:
            print("🔄 Closing Kafka consumer...")
            self.consumer.close()
            print("✅ Processor stopped gracefully")


def load_recent_signals(limit: int = 50) -> List[dict]:
    """
    Load recent signals from storage.
    Utility function for dashboard integration.
    
    Args:
        limit: Maximum number of signals to return
        
    Returns:
        List of recent signal dictionaries
    """
    try:
        signals_path = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) / "data" / "processed_signals.json"
        
        if not signals_path.exists():
            return []
        
        with open(signals_path, 'r') as f:
            signals = json.load(f)
        
        return signals[:limit]
        
    except Exception as e:
        print(f"Error loading signals: {e}")
        return []


def main():
    """Entry point for running the processor."""
    print("=" * 60)
    print("   Financial Sentiment Processor")
    print("=" * 60)
    
    processor = SentimentProcessor()
    processor.start()


if __name__ == "__main__":
    main()
