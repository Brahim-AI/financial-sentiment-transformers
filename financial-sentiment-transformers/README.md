# Financial Sentiment Analysis for Trading Signal Generation

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![FinBERT](https://img.shields.io/badge/Model-FinBERT-green.svg)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red.svg)

A **real-time financial sentiment analysis system** using FinBERT (Transformer model specialized in finance) to analyze news articles and generate simulated trading signals (BUY/SELL/HOLD).

## 🎯 Project Objective

Design a real-time financial sentiment analysis system that:
- Analyzes financial news using ProsusAI/FinBERT
- Generates trading signals based on sentiment scores
- Provides interactive dashboard for visualization
- Evaluates performance using Sharpe Ratio

## 📊 Features

- **Real-time News Fetching**: Uses Finnhub API for latest financial news
- **FinBERT Sentiment Analysis**: 3-class sentiment (Positive, Negative, Neutral)
- **Automated Trading Signals**: BUY/SELL/HOLD based on configurable thresholds
- **Interactive Dashboard**: Streamlit-based UI with charts and metrics
- **Performance Metrics**: Sharpe Ratio calculation for strategy evaluation
- **Batch Processing**: Efficient analysis of multiple articles

## 🏗️ Project Architecture

```
financial-sentiment-transformers/
├── 📁 config/                  # Configuration templates
│   └── .env.example            # Environment variables template
├── 📁 data/                    # Data storage
│   └── processed_signals.json  # Real-time signals from Kafka
├── 📁 docs/                    # Documentation
│   ├── IMPLEMENTATION_PLAN.md  # Project implementation plan
│   ├── INSTALL_GUIDE.md        # Installation instructions
│   ├── PROJECT_SUMMARY.md      # Project overview
│   └── SUCCESS.md              # Feature completion status
├── 📁 notebooks/               # Jupyter notebooks for R&D
│   ├── exploration.ipynb       # Data exploration
│   └── training.ipynb          # Model fine-tuning
├── 📁 scripts/                 # Utility scripts
│   ├── run_dashboard.bat       # Windows batch launcher
│   ├── run_dashboard.ps1       # PowerShell launcher
│   ├── verify_installation.py  # Installation verification
│   └── example_usage.py        # API usage examples
├── 📁 src/                     # Source code
│   ├── dashboard/              # Streamlit UI
│   │   └── app.py              # Main dashboard application
│   ├── data_stream/            # Data sourcing
│   │   ├── finnhub_api.py      # Finnhub API client
│   │   └── kafka_producer.py   # Kafka news producer
│   ├── model/                  # FinBERT model
│   │   ├── finbert_model.py    # Model loading and caching
│   │   └── inference.py        # Sentiment prediction logic
│   ├── notifications/          # Alert services
│   │   ├── telegram_service.py # Telegram notifications
│   │   └── email_service.py    # Email notifications
│   ├── preprocessing/          # Text cleaning
│   │   └── text_cleaning.py    # Minimal preprocessing for FinBERT
│   ├── trading/                # Trading strategy
│   │   └── signal_generation.py # Signal generation & Sharpe ratio
│   └── workers/                # Background workers
│       └── sentiment_processor.py # Kafka consumer & processor
├── 📁 tests/                   # Test files
│   └── test_telegram.py        # Telegram integration tests
├── .env                        # Environment variables (gitignored)
├── .gitignore                  # Git ignore patterns
├── docker-compose.yml          # Docker services (Kafka, Zookeeper)
├── LICENSE                     # MIT License
├── README.md                   # This file
└── requirements.txt            # Python dependencies
```


## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Finnhub API key (get free at [finnhub.io](https://finnhub.io/))

### Installation

**All packages are already installed!** ✅

The following packages have been installed in a custom location (`%USERPROFILE%\.local\python-packages`):
- ✅ streamlit (1.52.2)
- ✅ pandas (2.3.3)
- ✅ numpy (2.3.5)
- ✅ transformers (4.57.3)
- ✅ **torch (2.9.1+cpu)** - PyTorch for FinBERT
- ✅ finnhub-python (2.4.26)
- ✅ yfinance (0.2.66)
- ✅ plotly (6.5.0)
- ✅ matplotlib (3.10.8)
- ✅ seaborn (0.13.2)
- ✅ scikit-learn (1.8.0)

### Running the Dashboard

**Option 1: Using the Launcher Script (Easiest)**

Double-click on:
```
run_dashboard.bat
```

Or in PowerShell:
```powershell
.\run_dashboard.ps1
```

**Option 2: Manual Command**

```powershell
# Set Python path
$env:PYTHONPATH = "$env:USERPROFILE\.local\python-packages;$env:PYTHONPATH"

# Run dashboard
python -m streamlit run src/dashboard/app.py
```

**Option 3: Using CMD**

```cmd
set PYTHONPATH=%USERPROFILE%\.local\python-packages;%PYTHONPATH%
python -m streamlit run src\dashboard\app.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

## 💡 How to Use

1. **Enter API Key**: Paste your Finnhub API key in the sidebar
2. **Select Stock**: Enter a stock symbol (e.g., AAPL, TSLA, GOOGL)
3. **Configure Parameters**:
   - Days of news to analyze (1-30)
   - Maximum number of articles (5-100)
4. **Click Analyze**: The system will:
   - Fetch recent news articles
   - Analyze sentiment using FinBERT
   - Generate trading signal
   - Display interactive charts and metrics

## 📈 Trading Logic

The system uses the following rules to generate signals:

| Signal | Condition | Action |
|--------|-----------|--------|
| 🟢 **BUY** | Positive Sentiment > 60% | Long position recommended |
| 🔴 **SELL** | Negative Sentiment > 60% | Short position or exit |
| 🟡 **HOLD** | Neither condition met | No action |

## 🧠 Model Information

- **Model**: [ProsusAI/finbert](https://huggingface.co/ProsusAI/finbert)
- **Architecture**: BERT-based transformer fine-tuned on financial text
- **Labels**: 
  - Positive (bullish sentiment)
  - Negative (bearish sentiment)
  - Neutral (no clear sentiment)
- **Preprocessing**: Minimal cleaning to preserve financial context

## 📊 Performance Evaluation

The system calculates the **Sharpe Ratio** to evaluate signal quality:

```
Sharpe Ratio = (Mean Return - Risk-Free Rate) / Std Dev * √252
```

Where:
- Returns are calculated based on signal correctness
- 252 = Trading days per year (annualization factor)
- Higher Sharpe Ratio = Better risk-adjusted returns

## 🛠️ Technical Stack

| Component | Technology |
|-----------|-----------|
| **Deep Learning** | Transformers (Hugging Face) |
| **Model** | FinBERT (ProsusAI) |
| **Data APIs** | Finnhub, Yahoo Finance |
| **Dashboard** | Streamlit |
| **Visualization** | Plotly, Matplotlib |
| **Data Processing** | Pandas, NumPy |

## 📝 Usage Examples

### Using the API Directly

```python
from src.data_stream.finnhub_api import FinnhubClient
from src.model.finbert_model import load_finbert_model
from src.model.inference import analyze_news_articles, get_overall_sentiment
from src.trading.signal_generation import generate_signal

# Initialize
client = FinnhubClient(api_key="your_api_key")
tokenizer, model = load_finbert_model()

# Fetch news
articles = client.fetch_company_news("AAPL", days_back=7)

# Analyze sentiment
analyzed = analyze_news_articles(articles, tokenizer, model)
overall = get_overall_sentiment([a['sentiment'] for a in analyzed])

# Generate signal
signal = generate_signal(overall)
print(f"Signal: {signal}")
```

## 🎓 Research & Development

The `notebooks/` directory contains Jupyter notebooks for:
- **exploration.ipynb**: Data exploration and visualization
- **training.ipynb**: Model fine-tuning experiments

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔗 References

- [FinBERT Paper](https://arxiv.org/abs/1908.10063)
- [ProsusAI/finbert on Hugging Face](https://huggingface.co/ProsusAI/finbert)
- [Finnhub API Documentation](https://finnhub.io/docs/api)

## ⚠️ Disclaimer

This project is for **educational and research purposes only**. The trading signals generated should NOT be used for actual trading decisions. Always conduct your own research and consult with financial advisors before making investment decisions.

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ using FinBERT and Streamlit**
