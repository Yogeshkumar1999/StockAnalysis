# StockInsight

**One-Click AI Stock Research & Analysis Platform**

StockInsight is a powerful tool that combines real-time financial data with Generative AI to produce comprehensive investment reports. It supports Indian (NSE/BSE) and Global markets.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)

## 📖 Documentation

We have detailed documentation available for all aspects of the project:

- **[Setup Guide](docs/setup_guide.md)**: Instructions for Docker and Local installation.
- **[System Architecture](docs/architecture.md)**: Diagrams and explanation of the internal components.
- **[API Reference](docs/api.md)**: Endpoints and usage for the backend API.

## 🚀 Quick Start

The fastest way to get started is using Docker.

1. **Clone the repo**.
2. **Configure Environment**:
   ```bash
   cp stock_backup1/env.example .env
   # Add your API keys to .env
   ```
3. **Run**:
   ```bash
   cd stock_backup1
   docker-compose up --build
   ```
4. **Open**: `http://localhost:3000`

## 📂 Project Structure

Please note that the core source code is currently located in the `stock_backup1/` directory.

- `stock_backup1/backend`: Flask Python API & AI Logic.
- `stock_backup1/frontend`: React TypeScript UI.
- `docs/`: Comprehensive project documentation.

## ✨ Features

- **Multi-LLM Support**: Switch between OpenAI, Gemini, Claude, or local Ollama models.
- **Deep Analysis**: Fundamentals, Technicals, News sentiment, and Competitor analysis.
- **Modern UI**: Dark-mode enabled, responsive interface.

## License

This project is licensed under the MIT License.
