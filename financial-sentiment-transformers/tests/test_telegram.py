"""Quick Telegram Bot Test Script"""
import requests
from dotenv import dotenv_values

# Read directly from .env file (not cached)
config = dotenv_values('.env')
token = config.get('TELEGRAM_BOT_TOKEN', '')
chat_id = config.get('TELEGRAM_CHAT_ID', '')

print("=" * 50)
print("Telegram Bot Configuration Check")
print("=" * 50)
print(f"Token length: {len(token)}")
print(f"Token starts with digit: {token[0].isdigit() if token else 'N/A'}")
print(f"Token has colon: {':' in token}")
print(f"Chat ID: {chat_id}")
print("=" * 50)

if not token or not chat_id:
    print("❌ Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env file")
    exit(1)

if ':' not in token:
    print("❌ Token appears invalid - missing colon (:)")
    print("   Token should be like: 1234567890:AAHxxx...")
    exit(1)

# Test API call
url = f"https://api.telegram.org/bot{token}/getMe"
print(f"\nTesting bot at: {url[:50]}...")

try:
    response = requests.get(url, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        if data.get('ok'):
            bot_info = data.get('result', {})
            print(f"\n✅ Bot is VALID!")
            print(f"   Bot Name: {bot_info.get('first_name')}")
            print(f"   Bot Username: @{bot_info.get('username')}")
            
            # Now send a test message
            print("\n📱 Sending test message...")
            send_url = f"https://api.telegram.org/bot{token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": "🧪 *Test Alert*\n\nTelegram integration is working!\n\n_Financial Sentiment Analysis Bot_",
                "parse_mode": "Markdown"
            }
            send_response = requests.post(send_url, json=payload, timeout=10)
            send_data = send_response.json()
            
            if send_data.get('ok'):
                print("✅ Message sent successfully! Check your Telegram.")
            else:
                print(f"❌ Failed to send: {send_data.get('description')}")
        else:
            print(f"❌ API Error: {data.get('description')}")
    else:
        print(f"❌ HTTP Error: {response.status_code}")
        print(f"   Response: {response.text[:200]}")
except Exception as e:
    print(f"❌ Error: {e}")
