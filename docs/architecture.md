# System Architecture

## Overview
StockInsight is a modular web application designed for automated stock research and analysis. It leverages a microservices-like architecture within a monorepo structure, combining a React frontend, a Flask backend, and pluggable AI providers.

```mermaid
graph TD
    User[User] -->|Browser| Frontend[React Frontend]
    Frontend -->|HTTP API| Backend[Flask Backend]
    
    subgraph Backend Services
        Backend --> Router[API Router]
        Router --> ReportGen[Report Generator]
        
        ReportGen --> Fetcher[Data Fetcher]
        ReportGen --> AI[AI Analyzer]
        
        Fetcher --> YF[yfinance]
        Fetcher --> Scraper[Screener.in Scraper]
        Fetcher --> News[News API]
        
        AI --> LLM[LLM Provider Interface]
    end
    
    subgraph AI Providers
        LLM -->|Adapter| OpenAI[OpenAI]
        LLM -->|Adapter| Gemini[Google Gemini]
        LLM -->|Adapter| Claude[Anthropic Claude]
        LLM -->|Adapter| Ollama[Local Ollama]
    end
```

## Core Components

### 1. Frontend (`/frontend`)
- **Framework**: React 18 with TypeScript and Vite.
- **State Management**: Zustand for global store (user preferences, report data).
- **UI Library**: TailwindCSS for styling, Framer Motion for animations.
- **Key Features**:
  - Real-time report generation status.
  - Interactive report sections.
  - Provider settings management.

### 2. Backend (`/backend`)
- **Framework**: Flask (Python 3.10+).
- **Role**: orchestrates data fetching, AI processing, and report generation.
- **Key Modules**:
  - `services/`: Handles external data interactions (Stock data, News, Web scraping).
  - `generators/`: Compiles raw data into structured prompts for the AI.
  - `llm/`: Implements the Strategy pattern for different AI providers.

### 3. Data Layer
- **Stock Data**: `yfinance` library for OHLCV data and basics.
- **Financials**: Web scraping (BeautifulSoup4) from sources like Screener.in for detailed Indian market data.
- **News**: Google News via `GoogleNews` library or custom scrapers.

### 4. AI Engine (`/backend/llm`)
The AI engine is designed to be agnostic of the underlying provider. It uses a Factory pattern to instantiate the correct provider based on user configuration.
- **Supported Providers**: OpenAI (GPT-4), Google (Gemini Pro), Anthropic (Claude 3.5), and Ollama (Llama 3, Mistral).
