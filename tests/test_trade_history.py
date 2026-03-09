"""
Test suite for the /api/v3/trades (recent trades) endpoint.

Covers functional, regression, negative, schema-validation,
edge-case, and performance test cases.
"""

import pytest


# ── Functional Tests ─────────────────────────────────────────────────


class TestRecentTradesFunctional:
    """Core functionality of the recent-trades endpoint."""

    def test_recent_trades_returns_200(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT")
        assert result["status_code"] == 200

    def test_returns_list_of_trades(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT")
        assert isinstance(result["data"], list)
        assert len(result["data"]) > 0

    def test_limit_parameter_respected(self, api_client):
        limit = 5
        result = api_client.get_recent_trades("BTCUSDT", limit=limit)
        assert len(result["data"]) == limit

    def test_trade_price_is_positive(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT", limit=3)
        for trade in result["data"]:
            assert float(trade["price"]) > 0


# ── Regression Tests ─────────────────────────────────────────────────


class TestRecentTradesRegression:
    """Confirm stability across multiple trading pairs."""

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT", "XRPUSDT"])
    def test_major_pairs_return_200(self, api_client, symbol):
        result = api_client.get_recent_trades(symbol)
        assert result["status_code"] == 200

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT"])
    def test_trade_ids_are_unique(self, api_client, symbol):
        result = api_client.get_recent_trades(symbol, limit=10)
        ids = [t["id"] for t in result["data"]]
        assert len(ids) == len(set(ids)), "Duplicate trade IDs detected"


# ── Schema Validation ────────────────────────────────────────────────


class TestRecentTradesSchema:
    """Validate individual trade objects against the expected schema."""

    def test_required_fields_present(self, api_client, test_data):
        result = api_client.get_recent_trades("BTCUSDT", limit=1)
        trade = result["data"][0]
        schema = test_data["trade_schema"]
        for field in schema["required_fields"]:
            assert field in trade, f"Missing field: {field}"

    def test_field_types(self, api_client, test_data):
        result = api_client.get_recent_trades("BTCUSDT", limit=1)
        trade = result["data"][0]
        expected = test_data["trade_schema"]["field_types"]
        for field, type_name in expected.items():
            assert type(trade[field]).__name__ == type_name, (
                f"{field}: expected {type_name}, got {type(trade[field]).__name__}"
            )


# ── Negative Tests ───────────────────────────────────────────────────


class TestRecentTradesNegative:
    """Validate error handling for invalid inputs."""

    @pytest.mark.parametrize("bad_symbol", ["INVALIDCOIN", "ZZZZZZZ"])
    def test_invalid_symbol_returns_400(self, api_client, bad_symbol):
        result = api_client.get_recent_trades(bad_symbol)
        assert result["status_code"] == 400

    def test_invalid_symbol_error_message(self, api_client):
        result = api_client.get_recent_trades("INVALIDCOIN")
        assert "msg" in result["data"]

    def test_negative_limit_handled(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT", limit=-1)
        assert result["status_code"] in (200, 400)


# ── Edge Case Tests ──────────────────────────────────────────────────


class TestRecentTradesEdgeCases:
    """Boundary conditions and unusual inputs."""

    def test_single_trade_limit(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT", limit=1)
        assert result["status_code"] == 200
        assert len(result["data"]) == 1

    def test_large_limit(self, api_client):
        result = api_client.get_recent_trades("BTCUSDT", limit=1000)
        assert result["status_code"] == 200
        assert len(result["data"]) == 1000

    def test_trade_timestamps_are_recent(self, api_client):
        """Sanity-check that returned timestamps are in the last 24 h."""
        import time

        result = api_client.get_recent_trades("BTCUSDT", limit=1)
        trade_time = result["data"][0]["time"] / 1000  # ms → s
        assert time.time() - trade_time < 86400, "Trade is older than 24 hours"


# ── Performance Tests ────────────────────────────────────────────────


class TestRecentTradesPerformance:
    """Response time validation."""

    def test_response_time_under_threshold(
        self, api_client, performance_threshold_ms
    ):
        result = api_client.get_recent_trades("BTCUSDT")
        assert result["response_time_ms"] < performance_threshold_ms, (
            f"Response took {result['response_time_ms']}ms "
            f"(threshold: {performance_threshold_ms}ms)"
        )
