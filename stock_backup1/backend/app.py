"""Flask application entry point."""
import asyncio
import logging
import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_caching import Cache

from config import config_by_name
from generators.report_generator import ReportGenerator
from llm.factory import LLMFactory
from services.ticker_resolver import TickerResolver
from services.screener_service import ScreenerService
from services.portfolio_service import PortfolioService

# Configure logging for timing
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

cache = Cache()


def create_app(config_name: str = None) -> Flask:
    """Create and configure the Flask application."""
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    cache.init_app(app)

    # Initialize services
    llm_factory = LLMFactory(app.config)
    report_generator = ReportGenerator(llm_factory, cache)
    ticker_resolver = TickerResolver()
    screener_service = ScreenerService(llm_factory)
    portfolio_service = PortfolioService()

    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Health check endpoint."""
        return jsonify({
            "status": "healthy",
            "llm_provider": app.config["LLM_PROVIDER"]
        })

    @app.route("/api/providers", methods=["GET"])
    def list_providers():
        """List available LLM providers."""
        providers = llm_factory.get_available_providers()
        return jsonify({
            "providers": providers,
            "current": app.config["LLM_PROVIDER"]
        })

    @app.route("/api/search-ticker", methods=["GET"])
    def search_ticker():
        """Search for tickers matching a query."""
        query = request.args.get("q", "").strip()
        if not query:
            return jsonify({"error": "Query parameter 'q' is required"}), 400

        limit = request.args.get("limit", 10, type=int)
        results = ticker_resolver.search(query, limit=min(limit, 20))

        return jsonify({
            "query": query,
            "results": results,
            "count": len(results)
        })

    @app.route("/api/resolve-ticker", methods=["POST"])
    def resolve_ticker():
        """Resolve user input to a valid ticker symbol."""
        data = request.get_json()
        if not data or "query" not in data:
            return jsonify({"error": "Query is required"}), 400

        query = data["query"].strip()
        result = ticker_resolver.resolve(query)

        if result["success"]:
            return jsonify(result)
        return jsonify(result), 404

    @app.route("/api/report", methods=["POST"])
    def generate_report():
        """Generate a research report for a given ticker."""
        data = request.get_json()
        if not data or "ticker" not in data:
            return jsonify({"error": "Ticker is required"}), 400

        user_input = data["ticker"].strip()

        # Resolve the ticker from user input
        resolution = ticker_resolver.resolve(user_input)
        if not resolution["success"]:
            return jsonify({
                "error": f"Could not resolve '{user_input}' to a valid ticker",
                "suggestions": resolution.get("suggestions", [])
            }), 400

        ticker = resolution["ticker"]
        # Use provider from request, or fall back to config default
        provider = data.get("provider") or app.config["LLM_PROVIDER"]

        app.logger.info(
            f"Generating report for {ticker} "
            f"(from: '{user_input}') using provider: {provider}"
        )

        try:
            report = asyncio.run(report_generator.generate(ticker, provider))
            report["resolved_ticker"] = ticker
            report["original_query"] = user_input
            report["match_type"] = resolution.get("match_type", "unknown")
            return jsonify(report)
        except ValueError as e:
            return jsonify({"error": str(e)}), 400
        except Exception as e:
            app.logger.error(f"Error generating report: {e}")
            return jsonify({"error": "Failed to generate report"}), 500

    @app.route("/api/report/<ticker>", methods=["GET"])
    def get_cached_report(ticker: str):
        """Get a cached report for a ticker."""
        cache_key = f"report_{ticker.upper()}"
        cached = cache.get(cache_key)

        if cached:
            return jsonify(cached)
        return jsonify({"error": "Report not found in cache"}), 404

    @app.route("/api/settings", methods=["POST"])
    def update_settings():
        """Update LLM provider settings."""
        data = request.get_json()
        if not data:
            return jsonify({"error": "No settings provided"}), 400

        if "provider" in data:
            valid_providers = llm_factory.get_available_providers()
            if data["provider"] not in valid_providers:
                return jsonify({
                    "error": f"Invalid provider. Choose from: {valid_providers}"
                }), 400
            app.config["LLM_PROVIDER"] = data["provider"]

        return jsonify({
            "message": "Settings updated",
            "current_provider": app.config["LLM_PROVIDER"]
        })

    @app.route("/api/screener", methods=["POST"])
    def screen_stocks():
        """Screen stocks using natural language query."""
        data = request.get_json()
        if not data or "query" not in data:
            return jsonify({"error": "Query is required"}), 400

        query = data["query"].strip()
        provider = data.get("provider") or app.config["LLM_PROVIDER"]
        limit = data.get("limit", 20)

        app.logger.info(f"Screening stocks with query: {query}")

        try:
            results = screener_service.screen_stocks(query, provider, limit)
            return jsonify(results)
        except Exception as e:
            app.logger.error(f"Screener error: {e}")
            return jsonify({"error": "Failed to screen stocks"}), 500

    @app.route("/api/screener/filters", methods=["GET"])
    def get_screener_filters():
        """Get available screener filters and examples."""
        return jsonify(screener_service.get_available_filters())

    # Portfolio endpoints
    @app.route("/api/portfolio", methods=["GET"])
    def get_portfolio():
        """Get all portfolio holdings with P&L."""
        try:
            holdings = portfolio_service.get_holdings()
            return jsonify({"holdings": holdings})
        except Exception as e:
            app.logger.error(f"Portfolio error: {e}")
            return jsonify({"error": "Failed to get portfolio"}), 500

    @app.route("/api/portfolio/summary", methods=["GET"])
    def get_portfolio_summary():
        """Get portfolio summary with total values and XIRR."""
        try:
            summary = portfolio_service.get_portfolio_summary()
            return jsonify(summary)
        except Exception as e:
            app.logger.error(f"Portfolio summary error: {e}")
            return jsonify({"error": "Failed to get summary"}), 500

    @app.route("/api/portfolio/holding", methods=["POST"])
    def add_holding():
        """Add a new holding to the portfolio."""
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        required = ["ticker", "quantity", "buy_price", "buy_date"]
        for field in required:
            if field not in data:
                return jsonify({"error": f"{field} is required"}), 400

        try:
            holding = portfolio_service.add_holding(
                ticker=data["ticker"],
                quantity=float(data["quantity"]),
                buy_price=float(data["buy_price"]),
                buy_date=data["buy_date"]
            )
            return jsonify(holding), 201
        except Exception as e:
            app.logger.error(f"Add holding error: {e}")
            return jsonify({"error": "Failed to add holding"}), 500

    @app.route("/api/portfolio/holding/<holding_id>", methods=["DELETE"])
    def remove_holding(holding_id: str):
        """Remove a holding from the portfolio."""
        if portfolio_service.remove_holding(holding_id):
            return jsonify({"message": "Holding removed"})
        return jsonify({"error": "Holding not found"}), 404

    @app.route("/api/portfolio/holding/<holding_id>", methods=["PUT"])
    def update_holding(holding_id: str):
        """Update an existing holding."""
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        holding = portfolio_service.update_holding(
            holding_id=holding_id,
            quantity=data.get("quantity"),
            buy_price=data.get("buy_price"),
            buy_date=data.get("buy_date")
        )

        if holding:
            return jsonify(holding)
        return jsonify({"error": "Holding not found"}), 404

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
