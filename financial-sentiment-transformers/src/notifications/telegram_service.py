"""
Telegram Notification Service
Sends trading signal alerts via Telegram Bot API.
"""

import os
import requests
from typing import Optional
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from project root
# Find the .env file by going up from this file's location
current_file = Path(__file__).resolve()
project_root = current_file.parent.parent.parent  # src/notifications -> src -> project_root
env_path = project_root / ".env"

# Load with override to ensure fresh values
load_dotenv(dotenv_path=env_path, override=True)


class TelegramNotifier:
    """
    Telegram notification service for trading signal alerts.
    Uses the Telegram Bot API to send formatted messages.
    """
    
    TELEGRAM_API_URL = "https://api.telegram.org/bot{token}/sendMessage"
    
    def __init__(
        self,
        bot_token: Optional[str] = None,
        chat_id: Optional[str] = None
    ):
        """
        Initialize the Telegram notifier.
        
        Args:
            bot_token: Telegram Bot API token. Defaults to env variable.
            chat_id: Target chat/channel ID. Defaults to env variable.
        """
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID")
        
        self._validate_config()
    
    def _validate_config(self):
        """Validate that all required configuration is present."""
        missing = []
        if not self.bot_token:
            missing.append("TELEGRAM_BOT_TOKEN")
        if not self.chat_id:
            missing.append("TELEGRAM_CHAT_ID")
        
        if missing:
            print(f"⚠️ Telegram notifier missing config: {', '.join(missing)}")
            print("   Telegram notifications will be disabled.")
    
    def is_configured(self) -> bool:
        """Check if Telegram notifier is properly configured."""
        return bool(self.bot_token and self.chat_id)
    
    def _format_signal_message(
        self,
        symbol: str,
        signal: str,
        confidence: float,
        headline: str,
        reasoning: Optional[str] = None
    ) -> str:
        """
        Format a trading signal message for Telegram.
        
        Args:
            symbol: Stock ticker symbol
            signal: Signal type (BUY/SELL)
            confidence: Confidence score
            headline: News headline that triggered the signal
            reasoning: Optional reasoning for the signal
            
        Returns:
            Formatted message string
        """
        # Signal emoji
        if signal == "BUY":
            signal_emoji = "🟢"
            signal_text = "BUY"
        else:
            signal_emoji = "🔴"
            signal_text = "SELL"
        
        # Build message
        message = f"""
{signal_emoji} *{signal_text} SIGNAL ALERT* {signal_emoji}

📊 *Symbol:* `{symbol}`
🎯 *Confidence:* {confidence:.1%}
⏰ *Time:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📰 *Headline:*
_{headline}_

{f"💡 *Analysis:* {reasoning}" if reasoning else ""}

━━━━━━━━━━━━━━━━━━━━
_Financial Sentiment Analysis Bot_
        """.strip()
        
        return message
    
    def send_telegram_alert(self, message: str) -> bool:
        """
        Send a message via Telegram Bot API.
        
        Args:
            message: The message to send (supports Markdown)
            
        Returns:
            True if message sent successfully, False otherwise
        """
        if not self.is_configured():
            print("⚠️ Telegram notifier not configured. Skipping alert.")
            return False
        
        try:
            url = self.TELEGRAM_API_URL.format(token=self.bot_token)
            
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("ok"):
                    print(f"✅ Telegram alert sent successfully!")
                    return True
                else:
                    print(f"❌ Telegram API error: {result.get('description', 'Unknown error')}")
                    return False
            else:
                print(f"❌ Telegram HTTP error: {response.status_code}")
                return False
                
        except requests.exceptions.Timeout:
            print("❌ Telegram request timed out")
            return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Telegram request failed: {e}")
            return False
        except Exception as e:
            print(f"❌ Failed to send Telegram alert: {e}")
            return False
    
    def send_signal_alert(
        self,
        symbol: str,
        signal: str,
        confidence: float,
        headline: str,
        reasoning: Optional[str] = None
    ) -> bool:
        """
        Send a trading signal alert via Telegram.
        Only sends for BUY or SELL signals (not HOLD).
        
        Args:
            symbol: Stock ticker symbol
            signal: Signal type (BUY/SELL/HOLD)
            confidence: Confidence score
            headline: News headline that triggered the signal
            reasoning: Optional reasoning for the signal
            
        Returns:
            True if alert sent successfully, False otherwise
        """
        # Only send for actionable signals
        if signal not in ["BUY", "SELL"]:
            print(f"ℹ️ Skipping Telegram for {signal} signal (only BUY/SELL trigger alerts)")
            return False
        
        # Format and send message
        message = self._format_signal_message(
            symbol=symbol,
            signal=signal,
            confidence=confidence,
            headline=headline,
            reasoning=reasoning
        )
        
        print(f"📱 Sending {signal} alert for {symbol} via Telegram...")
        return self.send_telegram_alert(message)
    
    def send_test_message(self) -> bool:
        """
        Send a test message to verify configuration.
        
        Returns:
            True if test message sent successfully
        """
        test_message = """
🧪 *Test Alert*

This is a test message from the Financial Sentiment Analysis Bot.

✅ Your Telegram integration is working correctly!

━━━━━━━━━━━━━━━━━━━━
_Sent at: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "_"
        
        return self.send_telegram_alert(test_message)


def send_telegram_alert(message: str) -> bool:
    """
    Convenience function to send a Telegram alert.
    Creates a TelegramNotifier instance and sends the message.
    
    Args:
        message: The message to send
        
    Returns:
        True if sent successfully
    """
    notifier = TelegramNotifier()
    return notifier.send_telegram_alert(message)


def main():
    """Test the Telegram notifier."""
    print("=" * 60)
    print("   Telegram Notifier Test")
    print("=" * 60)
    
    notifier = TelegramNotifier()
    
    if notifier.is_configured():
        print("\n📱 Sending test message...")
        success = notifier.send_test_message()
        if success:
            print("\n✅ Test message sent! Check your Telegram.")
        else:
            print("\n❌ Failed to send test message. Check your configuration.")
    else:
        print("\n⚠️ Telegram notifier is not configured.")
        print("   Please set the following environment variables:")
        print("   - TELEGRAM_BOT_TOKEN")
        print("   - TELEGRAM_CHAT_ID")
        print("\n   To get these:")
        print("   1. Create a bot via @BotFather on Telegram")
        print("   2. Get your chat ID from @userinfobot")


if __name__ == "__main__":
    main()
