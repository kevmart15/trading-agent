# Trading Agent

An AI-powered algorithmic trading system with real-time market analysis, automated decision-making, and integration with Alpaca broker API.

## 🤖 Overview

Trading Agent is a sophisticated automated trading system that leverages artificial intelligence to analyze market conditions, generate trading signals, and execute trades through the Alpaca brokerage platform. Built with Python and FastAPI, it provides real-time market monitoring, technical analysis, and intelligent position management.

## ✨ Features

### AI Decision Engine
- **Context-Aware Analysis**: Builds comprehensive market context from multiple data sources
- **Intelligent Decision Parsing**: Converts AI recommendations into executable trading actions
- **Prompt Engineering**: Custom prompts optimized for trading decisions
- **Multi-Source Data Integration**: Combines price data, technical indicators, and market sentiment

### Broker Integration
- **Alpaca API**: Full integration with Alpaca trading platform
- **Order Management**: Automated order placement, modification, and cancellation
- **Position Tracking**: Real-time monitoring of open positions and portfolio status
- **Risk Management**: Built-in safety checks and position sizing

### Market Data & Analysis
- **Real-Time Data**: Live market data via websockets
- **Technical Indicators**: Comprehensive TA library integration (pandas-ta)
- **Multiple Data Providers**:
  - Finnhub for market data and news
  - Yahoo Finance (yfinance) for historical data
  - Alpaca market data streams

### Web Interface & API
- **FastAPI Server**: RESTful API for system control and monitoring
- **WebSocket Support**: Real-time data streaming to dashboard
- **Dashboard**: Web-based monitoring interface
- **Async Architecture**: High-performance async/await implementation

### Safety & Testing
- **Safety Checks**: Position limits, order validation, risk controls
- **Comprehensive Testing**: pytest with async support
- **Environment Configuration**: Secure credential management with dotenv
- **Error Handling**: Robust error recovery and logging

## 🛠️ Tech Stack

### Core Technologies
- **Language**: Python 3.10+
- **Web Framework**: FastAPI 0.115.0+
- **Server**: Uvicorn with standard extras
- **Async**: Native Python asyncio + websockets

### Trading & Data
- **Broker SDK**: alpaca-py 0.35.0+
- **Data Analysis**: pandas 2.2.0+
- **Technical Analysis**: ta 0.11.0+
- **Market Data**:
  - finnhub-python 2.4.0+
  - yfinance 0.2.40+

### Development & Testing
- **Testing**: pytest 8.0.0+ with pytest-asyncio 0.24.0+
- **HTTP Client**: httpx 0.27.0+
- **Configuration**: python-dotenv 1.0.0+

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or later
- Alpaca brokerage account (paper or live trading)
- API keys for:
  - Alpaca API
  - Finnhub (optional but recommended)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/kevmart15/trading-agent.git
cd trading-agent
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

### Configuration

Create a `.env` file with the following variables:

```env
# Alpaca API Credentials
ALPACA_API_KEY=your_api_key
ALPACA_SECRET_KEY=your_secret_key
ALPACA_BASE_URL=https://paper-api.alpaca.markets  # Use paper trading for testing

# Optional: Finnhub API
FINNHUB_API_KEY=your_finnhub_key

# Trading Configuration
MAX_POSITION_SIZE=10000
RISK_PER_TRADE=0.02
```

### Running the System

1. Start the trading server:
```bash
python -m uvicorn server.main:app --reload
```

2. Access the dashboard:
```
http://localhost:8000
```

3. Run tests:
```bash
pytest tests/
```

## 📁 Project Structure

```
trading-agent/
├── ai/                      # AI decision-making system
│   ├── caller.py           # AI model API calls
│   ├── context_builder.py  # Market context aggregation
│   ├── decision_parser.py  # Parse AI decisions into actions
│   └── prompts.py          # Trading prompt templates
├── broker/                  # Broker integration
│   ├── alpaca_client.py    # Alpaca API wrapper
│   ├── order_manager.py    # Order execution logic
│   └── position_tracker.py # Position monitoring
├── config/                  # Configuration files
├── dashboard/               # Web dashboard
├── data/                    # Market data handlers
├── db/                      # Database/persistence
├── safety/                  # Safety checks and limits
├── scripts/                 # Utility scripts
├── server/                  # FastAPI server
├── signals/                 # Trading signal generation
├── tests/                   # Test suite
└── requirements.txt         # Python dependencies
```

## 🎯 Key Components

### AI System (`ai/`)
- **Context Builder**: Aggregates market data, news, and technical indicators
- **AI Caller**: Interfaces with AI models for decision generation
- **Decision Parser**: Translates AI output into trading orders
- **Prompts**: Engineered prompts for optimal AI performance

### Broker Integration (`broker/`)
- **Alpaca Client**: Manages API connections and authentication
- **Order Manager**: Handles order lifecycle (create, modify, cancel)
- **Position Tracker**: Monitors portfolio state and PnL

### Safety Module (`safety/`)
- Position size limits
- Maximum drawdown protection
- Order validation
- Risk per trade calculations

## 🔒 Safety Features

- **Paper Trading Support**: Test strategies without real money
- **Position Limits**: Configurable maximum position sizes
- **Risk Controls**: Per-trade and portfolio-wide risk management
- **Order Validation**: Pre-execution checks on all orders
- **Error Recovery**: Automatic retry logic and graceful degradation

## 📊 Usage Example

```python
from broker.alpaca_client import AlpacaClient
from ai.context_builder import ContextBuilder
from ai.caller import AICaller

# Initialize components
client = AlpacaClient()
context = ContextBuilder()
ai = AICaller()

# Get market context
market_data = context.build_context("AAPL")

# Get AI decision
decision = ai.get_trading_decision(market_data)

# Execute trade
if decision.action == "BUY":
    client.place_order(
        symbol=decision.symbol,
        qty=decision.quantity,
        side="buy"
    )
```

## ⚠️ Disclaimer

**This software is for educational and research purposes only. Trading involves significant financial risk. Past performance does not guarantee future results. Use at your own risk. The authors are not responsible for any financial losses incurred through the use of this system.**

**Always test with paper trading before using real capital.**

## 📜 License

This project is open source and available under the MIT License.

## 👤 Author

**kevmart15**
- GitHub: [@kevmart15](https://github.com/kevmart15)

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Please ensure all tests pass and add new tests for new features.

### Development Guidelines
- Write tests for new features
- Follow PEP 8 style guidelines
- Use type hints
- Document all functions
- Test with paper trading first

---

*Automated trading powered by artificial intelligence.* 📈🤖
