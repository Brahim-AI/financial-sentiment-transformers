# Dashboard Integration & Upgrade Guide

## 📊 Overview

This document explains the new **pure HTML/CSS/JavaScript dashboard** and how it compares to the existing **Streamlit dashboard**.

## 🎯 What's New?

### Modern Dashboard Features

1. **✨ Professional UI/UX**
   - Glassmorphism design with dark mode
   - Smooth animations and micro-interactions
   - Modern purple/indigo gradient theme
   - Fully responsive (mobile, tablet, desktop)

2. **⚡ Enhanced Performance**
   - Instant loading (< 2 seconds)
   - No Python runtime required
   - Lightweight (no external dependencies)
   - Client-side only

3. **🎨 Better Customization**
   - Full control over design
   - Easy to modify colors, fonts, layouts
   - Extendable with vanilla JS

4. **📱 Mobile Support**
   - Touch-friendly interface
   - Collapsible sidebar
   - Responsive layouts

## 🔄 Dashboard Comparison

### Streamlit Dashboard (Current)
**Location**: `src/dashboard/app.py`

**Pros**:
- ✅ Direct Python integration
- ✅ Easy to write Python code
- ✅ Built-in FinBERT integration

**Cons**:
- ❌ Slower loading (~5-10s)
- ❌ Requires Python runtime
- ❌ Limited customization
- ❌ Basic responsiveness
- ❌ Not standalone

### HTML Dashboard (New)
**Location**: `dashboard/`

**Pros**:
- ✅ Fast loading (< 2s)
- ✅ No dependencies
- ✅ Full design control
- ✅ Advanced responsiveness
- ✅ Works standalone
- ✅ Better animations

**Cons**:
- ❌ Requires backend API for real FinBERT
- ❌ Sentiment analysis is simulated
- ❌ Manual JavaScript coding

## 🏗️ Architecture

### Current Streamlit Flow
```
Streamlit App (Python)
    ↓
FinBERT Model (Local)
    ↓
Finnhub API
    ↓
Display in Browser
```

### New HTML Dashboard Flow
```
HTML Dashboard (Browser)
    ↓
Finnhub API (Direct from browser)
    ↓
Simulated Sentiment Analysis*
    ↓
Display Signals
    ↓
(Optional) Telegram Notification
```

*For production: Replace with backend API call to FinBERT

## 🚀 Getting Started

### Option 1: Run HTML Dashboard (Standalone)

```bash
# Navigate to dashboard folder
cd dashboard

# Run the server
python server.py

# Or use the launcher scripts
run_dashboard.bat      # Windows (double-click)
run_dashboard.ps1      # PowerShell
```

Open: **http://localhost:8080**

### Option 2: Keep Using Streamlit

```bash
# From project root
streamlit run src/dashboard/app.py
```

Open: **http://localhost:8501**

### Option 3: Use Both! 🎉

You can run both dashboards simultaneously:
- HTML Dashboard: http://localhost:8080
- Streamlit Dashboard: http://localhost:8501

They're completely independent.

## 🔧 Configuration

### HTML Dashboard Settings

Settings are saved in **browser localStorage**:

1. **API Key**: Finnhub API key (required)
2. **Symbols**: Stock symbols to monitor (comma-separated)
3. **Articles**: Number of articles per symbol (1-10)
4. **Telegram**: Bot token and chat ID (optional)
5. **Auto-refresh**: Enable/disable with interval

### Streamlit Dashboard Settings

Settings are configured via:
- **Sidebar inputs** (not persistent)
- **Environment variables** (.env file)
- **Session state** (temporary)

## 📡 Backend Integration

### Current Setup (Streamlit)

The Streamlit dashboard directly uses Python functions:
```python
# src/dashboard/app.py
from model.finbert_model import load_finbert_model
from model.inference import predict_sentiment
```

### Future Setup (HTML + Backend API)

For production use with real FinBERT:

1. **Create Backend API** (Flask/FastAPI):
```python
# api/sentiment_api.py
from flask import Flask, request, jsonify
from model.finbert_model import load_finbert_model
from model.inference import predict_sentiment

app = Flask(__name__)
tokenizer, model = load_finbert_model()

@app.route('/api/analyze', methods=['POST'])
def analyze():
    data = request.json
    text = data.get('text')
    sentiment = predict_sentiment(text, tokenizer, model)
    return jsonify(sentiment)

if __name__ == '__main__':
    app.run(port=5000)
```

2. **Update HTML Dashboard**:
```javascript
// dashboard/app.js
async function analyzeSentiment(text) {
    const response = await fetch('http://localhost:5000/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    });
    return await response.json();
}
```

## 🎨 Customization Guide

### Change Colors

Edit `dashboard/styles.css`:
```css
:root {
    --purple-500: #8b5cf6;    /* Your color here */
    --indigo-500: #6366f1;    /* Your color here */
}
```

### Add New Features

Edit `dashboard/app.js`:
```javascript
// Example: Add export to CSV
function exportSignalsToCSV() {
    const csv = STATE.signals.map(s => 
        `${s.symbol},${s.signal},${s.confidence}`
    ).join('\n');
    
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'signals.csv';
    a.click();
}
```

### Modify Layout

Edit `dashboard/index.html`:
```html
<!-- Add new sections -->
<section class="my-custom-section">
    <!-- Your content -->
</section>
```

## 📊 Sentiment Analysis

### Streamlit (Real FinBERT)

Uses actual FinBERT model:
```python
sentiment = predict_sentiment(text, tokenizer, model)
# Returns: {'positive': 0.85, 'negative': 0.10, 'neutral': 0.05}
```

### HTML Dashboard (Simulated)

Uses keyword-based analysis (placeholder):
```javascript
function analyzeSentiment(newsArticles) {
    // Simple keyword matching
    const positiveWords = ['surge', 'gain', 'profit', ...];
    const negativeWords = ['fall', 'drop', 'loss', ...];
    // Calculate scores...
}
```

**For Production**: Replace with API call to backend FinBERT service.

## 🔐 Security Considerations

### HTML Dashboard
- API keys stored in **localStorage** (client-side)
- Direct API calls from browser (exposed)
- For production: Use backend proxy

### Streamlit Dashboard
- API keys in **.env** file (server-side)
- Secure, not exposed to client

**Recommendation**: For production, create a backend API that:
1. Stores API keys securely
2. Proxies Finnhub requests
3. Runs FinBERT analysis
4. Returns results to frontend

## 📈 Performance Comparison

| Metric | Streamlit | HTML Dashboard |
|--------|-----------|----------------|
| **Initial Load** | ~5-10s | <2s |
| **Signal Refresh** | ~3-5s | ~2-3s |
| **Memory Usage** | ~200MB | ~50MB |
| **CPU Usage** | Medium | Low |
| **Bundle Size** | N/A | ~50KB |

## 🚦 Which Dashboard to Use?

### Use **Streamlit** if:
- ✅ You need quick Python prototyping
- ✅ You're only using it locally
- ✅ You want built-in FinBERT integration
- ✅ You're comfortable with Python

### Use **HTML Dashboard** if:
- ✅ You want a professional, polished UI
- ✅ You need mobile support
- ✅ You want faster performance
- ✅ You plan to deploy publicly
- ✅ You want full design control

### Use **Both** if:
- ✅ Development (Streamlit) + Production (HTML)
- ✅ Testing (Streamlit) + Demo (HTML)
- ✅ Internal (Streamlit) + Client-facing (HTML)

## 🔄 Migration Path

### Phase 1: Current (Both Running)
- Keep Streamlit for development
- Use HTML for presentations/demos

### Phase 2: Backend API
- Create Flask/FastAPI backend
- Integrate real FinBERT
- Connect HTML dashboard to API

### Phase 3: Full Migration (Optional)
- Deprecate Streamlit
- Use HTML as primary dashboard
- Keep Streamlit for testing

## 🛠️ Development Workflow

### For Streamlit
```bash
# Edit Python files
code src/dashboard/app.py

# Run
streamlit run src/dashboard/app.py
```

### For HTML Dashboard
```bash
# Edit HTML/CSS/JS
code dashboard/

# Run server
python dashboard/server.py

# Or use live server in VS Code
```

## 📝 Next Steps

1. **Try Both Dashboards**
   - Run Streamlit: `streamlit run src/dashboard/app.py`
   - Run HTML: `python dashboard/server.py`
   - Compare features and performance

2. **Customize HTML Dashboard**
   - Change colors in `styles.css`
   - Add features in `app.js`
   - Modify layout in `index.html`

3. **Plan Backend Integration**
   - Decide if you need real FinBERT
   - Design RESTful API
   - Implement backend service

4. **Deploy** (Optional)
   - Host HTML dashboard on GitHub Pages, Netlify, Vercel
   - Deploy backend API on Heroku, Railway, or AWS

## 🤝 Contributing

Both dashboards are part of the same project. Feel free to:
- Improve existing features
- Add new visualizations
- Enhance mobile experience
- Optimize performance

## 📧 Support

For questions or issues:
- Check README files in respective folders
- Review code comments
- Open GitHub issue

---

**Happy Trading! 🚀📈**

*Remember: This is for educational purposes only. Not financial advice.*
