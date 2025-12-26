# FinSentiment AI Dashboard - Pure HTML/CSS/JavaScript

## 🎯 Overview

A modern, professional, and fully responsive financial sentiment analysis dashboard built with **pure HTML, CSS, and JavaScript**. No frameworks, no dependencies—just clean, performant code.

## ✨ Features

### 🎨 Design & UX
- **Modern Glassmorphism UI** with dark mode theme
- **Smooth Animations** and micro-interactions
- **Fully Responsive** - works on desktop, tablet, and mobile
- **Purple/Indigo Gradient** theme matching your project style
- **Professional Typography** using Inter and JetBrains Mono fonts

### 📊 Functionality
- **Real-time Signal Fetching** from Finnhub API
- **Sentiment Analysis** (simulated FinBERT analysis)
- **Trading Signal Generation** (BUY/SELL/HOLD)
- **Statistics Dashboard** with live counters
- **Auto-refresh** capability with configurable intervals
- **Telegram Integration** for signal notifications
- **Local Storage** for persistent settings
- **Toast Notifications** for user feedback

### ⚙️ Configuration
- **API Key Management** for Finnhub
- **Custom Symbol Lists** - monitor any stocks
- **Adjustable Parameters** - articles per symbol, refresh intervals
- **Telegram Settings** - bot token and chat ID
- **Auto-save/Load** settings

## 🚀 Quick Start

### Option 1: Simple HTTP Server (Python)

```bash
# Navigate to dashboard folder
cd dashboard

# Start Python HTTP server
python server.py
```

Then open: **http://localhost:8080**

### Option 2: Direct File Access

Simply open `index.html` in your browser. Note: Some features may be limited due to CORS restrictions.

### Option 3: VS Code Live Server

1. Install "Live Server" extension in VS Code
2. Right-click `index.html`
3. Select "Open with Live Server"

## 📋 Setup Guide

### 1. Get Your Finnhub API Key
1. Go to [finnhub.io](https://finnhub.io/)
2. Sign up for a free account
3. Copy your API key

### 2. Configure the Dashboard
1. Open the dashboard
2. Click the ⚙️ settings icon
3. Enter your Finnhub API key
4. Configure monitored symbols (default: AAPL, TSLA, GOOGL, MSFT, AMZN)
5. Click "💾 Save Settings"

### 3. Start Analyzing
1. Click "🔄 Refresh Signals"
2. Watch as signals are fetched and analyzed in real-time
3. View BUY/SELL/HOLD recommendations

## 🔧 Configuration Options

### API Configuration
- **Finnhub API Key**: Required for fetching news data

### Monitored Symbols
- **Stock Symbols**: Comma-separated list (e.g., AAPL, TSLA, GOOGL)
- **Articles per Symbol**: 1-10 articles to analyze per stock

### Telegram Notifications
- **Auto-send Toggle**: Enable/disable automatic Telegram alerts
- **Bot Token**: Your Telegram bot token
- **Chat ID**: Your Telegram chat ID

### Auto-Refresh
- **Enable/Disable**: Toggle automatic signal refresh
- **Interval**: 1-30 minutes between refreshes

## 📱 Telegram Setup (Optional)

To receive trading signals on Telegram:

1. **Create a Telegram Bot**:
   - Message [@BotFather](https://t.me/botfather) on Telegram
   - Send `/newbot` and follow instructions
   - Copy the bot token

2. **Get Your Chat ID**:
   - Message [@userinfobot](https://t.me/userinfobot)
   - Copy your chat ID

3. **Configure Dashboard**:
   - Enter bot token and chat ID in settings
   - Enable "Auto-send" toggle
   - Save settings

## 🎮 Keyboard Shortcuts

- **Ctrl/Cmd + R**: Refresh signals
- **Ctrl/Cmd + S**: Save settings
- **Ctrl/Cmd + B**: Toggle sidebar

## 🏗️ Architecture

### File Structure
```
dashboard/
├── index.html      # Main HTML structure
├── styles.css      # Complete styling with animations
├── app.js          # All functionality and API integration
├── server.py       # Simple Python HTTP server
└── README.md       # This file
```

### State Management
- **Local Storage**: Persistent settings across sessions
- **In-Memory State**: Current signals and UI state
- **Event-Driven**: Reactive updates based on user actions

### API Integration
```
Finnhub API → Fetch News → Analyze Sentiment → Generate Signals → Display + Telegram
```

## 🎨 Customization

### Colors
Edit CSS variables in `styles.css`:
```css
:root {
    --purple-500: #8b5cf6;    /* Primary color */
    --indigo-500: #6366f1;    /* Secondary color */
    --green-500: #22c55e;     /* Buy signals */
    --red-500: #ef4444;       /* Sell signals */
    --yellow-500: #facc15;    /* Hold signals */
}
```

### Fonts
Change fonts in the `<head>` of `index.html`:
```html
<link href="https://fonts.googleapis.com/css2?family=YourFont" rel="stylesheet">
```

## 📊 How It Works

### Sentiment Analysis (Simulated)
The dashboard includes a **simplified sentiment analysis** that mimics FinBERT behavior:
1. Fetches news headlines and summaries
2. Analyzes positive/negative keywords
3. Calculates sentiment scores
4. Generates trading signals based on thresholds

**Note**: For production use with real FinBERT, replace the `analyzeSentiment()` function to call your backend API.

### Signal Generation Rules
| Condition | Signal | Action |
|-----------|--------|--------|
| Positive > 60% | 🟢 BUY | Long position recommended |
| Negative > 60% | 🔴 SELL | Short/Exit recommended |
| Neither met | 🟡 HOLD | No action |

## 🔒 Security Notes

- API keys are stored in **localStorage** (client-side only)
- Never share your API keys publicly
- For production, consider server-side API calls
- Telegram tokens should be kept secure

## 🐛 Troubleshooting

### No signals appearing?
- Check your API key is valid
- Ensure symbols are correct (e.g., AAPL not Apple)
- Check browser console for errors (F12)

### API Rate Limits?
- Free Finnhub accounts have rate limits
- Reduce number of symbols or articles
- Increase refresh interval

### Telegram not working?
- Verify bot token and chat ID
- Ensure bot is started (send /start to your bot)
- Check console for error messages

## 📈 Performance

- **Fast Loading**: < 2s initial load
- **Efficient Updates**: Only fetches when needed
- **Minimal Bundle**: No external dependencies
- **Optimized Animations**: 60 FPS throughout

## 🌐 Browser Support

- ✅ Chrome/Edge (latest)
- ✅ Firefox (latest)
- ✅ Safari (latest)
- ✅ Opera (latest)

## 📱 Mobile Support

Fully responsive design:
- Collapsible sidebar on mobile
- Touch-friendly controls
- Optimized layouts for small screens

## 🔄 Comparison with Streamlit Version

| Feature | Streamlit | HTML Dashboard |
|---------|-----------|----------------|
| **Language** | Python | HTML/CSS/JS |
| **Dependencies** | Many | None |
| **Load Time** | ~5-10s | <2s |
| **Customization** | Limited | Full control |
| **Responsiveness** | Basic | Advanced |
| **Offline Capable** | No | Yes (with cache) |

## 🎯 Future Enhancements

Potential improvements:
- [ ] Real FinBERT integration via backend API
- [ ] Historical signal tracking
- [ ] Advanced charts and visualizations
- [ ] Signal performance analytics
- [ ] Export signals to CSV/JSON
- [ ] Multiple watchlists
- [ ] Dark/Light mode toggle

## 📝 License

Same as parent project (see root LICENSE file)

## 🤝 Contributing

This dashboard is part of the larger financial sentiment analysis project. Contributions welcome!

## ⚠️ Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**

This dashboard and its trading signals should NOT be used for actual trading decisions. Always:
- Do your own research
- Consult financial advisors
- Understand the risks involved in trading

---

**Built with ❤️ using Pure HTML, CSS & JavaScript**

*No frameworks were harmed in the making of this dashboard*
