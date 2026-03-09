"""
Reusable API client for interacting with cryptocurrency exchange endpoints.

Supports configurable base URLs and provides structured JSON responses
with built-in error handling and response time tracking.
"""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

import requests


class ExchangeAPIClient:
    """HTTP client for cryptocurrency exchange REST APIs."""

    DEFAULT_BASE_URL = "https://api.binance.us"
    DEFAULT_TIMEOUT = 10

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
    ):
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
            "User-Agent": "CryptoExchangeTestLab/1.0",
        })

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[dict] = None,
    ) -> dict[str, Any]:
        """
        Send an HTTP request and return a standardised response envelope.

        Returns:
            {
                "status_code": int,
                "response_time_ms": float,
                "data": <parsed JSON or None>,
                "error": <error message string or None>,
            }
        """
        url = f"{self.base_url}{endpoint}"
        result: dict[str, Any] = {
            "status_code": None,
            "response_time_ms": None,
            "data": None,
            "error": None,
        }

        try:
            start = time.perf_counter()
            response = self.session.request(
                method,
                url,
                params=params,
                timeout=self.timeout,
            )
            elapsed_ms = (time.perf_counter() - start) * 1000

            result["status_code"] = response.status_code
            result["response_time_ms"] = round(elapsed_ms, 2)

            try:
                result["data"] = response.json()
            except ValueError:
                result["data"] = response.text

            if not response.ok:
                result["error"] = f"HTTP {response.status_code}"

        except requests.exceptions.Timeout:
            result["error"] = "Request timed out"
        except requests.exceptions.ConnectionError:
            result["error"] = "Connection failed"
        except requests.exceptions.RequestException as exc:
            result["error"] = str(exc)

        return result

    # ── Public API Methods ───────────────────────────────────────────

    def get_ticker_price(self, symbol: Optional[str] = None) -> dict[str, Any]:
        """Fetch the latest ticker price for a symbol (or all symbols)."""
        params = {"symbol": symbol} if symbol else None
        return self._request("GET", "/api/v3/ticker/price", params=params)

    def get_order_book(
        self,
        symbol: str,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Fetch the order book depth for a given symbol."""
        params = {"symbol": symbol, "limit": limit}
        return self._request("GET", "/api/v3/depth", params=params)

    def get_recent_trades(
        self,
        symbol: str,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Fetch recent trades for a given symbol."""
        params = {"symbol": symbol, "limit": limit}
        return self._request("GET", "/api/v3/trades", params=params)
