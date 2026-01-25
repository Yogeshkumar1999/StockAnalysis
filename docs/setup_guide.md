# Setup & Installation Guide

## Prerequisites
- **Python**: Version 3.10 or higher.
- **Node.js**: Version 18 or higher (for frontend).
- **Git**: For version control.
- **Docker** (Optional): For containerized deployment.

## Environment Configuration

You must create a `.env` file to store your API keys. Copy the template:

```bash
cp stock_backup1/env.example stock_backup1/.env
# or if running from root with docker
cp stock_backup1/env.example .env
```

**Required Variables**:
- `LLM_PROVIDER`: `openai`, `gemini`, `claude`, or `ollama`.
- `OPENAI_API_KEY`: If using OpenAI.
- `GEMINI_API_KEY`: If using Google Gemini.
- `CLAUDE_API_KEY`: If using Anthropic Claude.

---

## Installation Methods

### Option A: Quick Start with Docker (Recommended)

1. **Build and Run**:
   Navigate to the `stock_backup1` directory (where `docker-compose.yml` resides) or move the compose file to root if you prefer.
   ```bash
   cd stock_backup1
   docker-compose up --build
   ```

2. **Access Application**:
   Open browser at `http://localhost:3000`.

### Option B: Local Development (Manual)

#### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd stock_backup1/backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Flask server:
   ```bash
   flask run --debug
   ```
   Server runs on `http://localhost:5000`.

#### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd stock_backup1/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the dev server:
   ```bash
   npm run dev
   ```
   App runs on `http://localhost:5173` (or similar).

## Troubleshooting

- **Missing API Key Error**: Ensure your `.env` file is properly formatted and the variable names match what the app expects.
- **Connection Refused**: Ensure the backend is running on port 5000. If the frontend cannot talk to the backend, check the CORS settings or proxy config in `vite.config.ts`.
- **yfinance Errors**: Occasionally, yfinance calls may time out or get rate-limited. Retry after a few seconds.
