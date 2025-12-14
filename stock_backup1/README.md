# StockInsight - One-Click Company Research App

A professional web application that generates comprehensive fundamental analysis reports for any stock ticker (Indian .NS/.BO and global stocks) with a single click, powered by AI.

## Features

- **Universal Ticker Support**: Works with Indian stocks (NSE/BSE) and global stocks
- **Pluggable LLM Providers**: Choose between OpenAI, Google Gemini, Anthropic Claude, or local Ollama
- **Comprehensive Reports**: 
  - Company Overview with business description
  - Pros & Cons analysis
  - Competitor comparison
  - Earnings analysis with guidance tracking
  - Investor presentation highlights
  - Forensics analysis with risk rating
- **Modern UI**: Beautiful dark-themed React interface with animations
- **Docker Support**: Run the entire stack with a single command

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python 3.10+ with Flask |
| Frontend | React 18 + TypeScript + Vite |
| Styling | TailwindCSS + Framer Motion |
| State | Zustand |
| Data | yfinance, BeautifulSoup4 |
| AI | OpenAI / Gemini / Claude / Ollama |

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional)

### Option 1: Docker (Recommended)

```bash
# Clone and navigate to project
cd Stock

# Copy environment file and add your API keys
cp env.example .env
# Edit .env with your preferred editor

# Build and run
docker-compose up --build

# Access the app at http://localhost:3000
```

### Option 2: Local Development

#### Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp ../env.example .env
# Edit .env with your API keys

# Run the server
flask run --debug
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Access the app at http://localhost:3000

## Environment Variables

Create a `.env` file in the project root (or backend folder for local dev):

```env
# Choose your LLM provider: openai, gemini, claude, ollama
LLM_PROVIDER=openai

# OpenAI Configuration
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4-turbo

# Google Gemini Configuration
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-1.5-pro

# Anthropic Claude Configuration
CLAUDE_API_KEY=sk-ant-your-key-here
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# Ollama Configuration (local - no key needed)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# Flask
SECRET_KEY=your-secret-key
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/report` | Generate report for ticker |
| GET | `/api/report/<ticker>` | Get cached report |
| GET | `/api/providers` | List available LLM providers |
| POST | `/api/settings` | Update LLM provider |
| GET | `/api/health` | Health check |

## Usage

1. Enter a stock ticker in the search bar (e.g., `RELIANCE.NS`, `AAPL`, `CEINSYS.NS`)
2. Click "Research" or press Enter
3. Wait for the AI to analyze and generate the report
4. View the comprehensive research report with all sections

## Project Structure

```
Stock/
├── docker-compose.yml          # Docker orchestration
├── env.example                 # Environment template
├── README.md                   # This file
│
├── backend/
│   ├── app.py                  # Flask application
│   ├── config.py               # Configuration
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Backend container
│   │
│   ├── llm/                    # LLM provider adapters
│   │   ├── base.py             # Abstract base class
│   │   ├── factory.py          # Provider factory
│   │   ├── openai_provider.py
│   │   ├── gemini_provider.py
│   │   ├── claude_provider.py
│   │   └── ollama_provider.py
│   │
│   ├── services/               # Data fetching services
│   │   ├── stock_data.py       # yfinance integration
│   │   ├── screener_scraper.py # Screener.in scraper
│   │   ├── news_fetcher.py     # News fetching
│   │   └── ai_analyzer.py      # AI analysis
│   │
│   ├── generators/             # Report generators
│   │   └── report_generator.py
│   │
│   └── utils/                  # Utilities
│
└── frontend/
    ├── src/
    │   ├── components/         # React components
    │   ├── store/              # Zustand state
    │   ├── services/           # API client
    │   └── types/              # TypeScript types
    ├── Dockerfile              # Frontend container
    └── nginx.conf              # Production server
```

## Supported Tickers

- **Indian Stocks**: Add `.NS` for NSE or `.BO` for BSE (e.g., `RELIANCE.NS`, `TCS.BO`)
- **US Stocks**: Use ticker directly (e.g., `AAPL`, `GOOGL`, `MSFT`)
- **Other Markets**: Use appropriate suffix (e.g., `.L` for London)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - feel free to use this project for personal or commercial purposes.

