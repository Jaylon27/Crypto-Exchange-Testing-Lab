"""
Test suite for the /api/v3/depth (order book) endpoint.

Covers functional, regression, negative, schema-validation,
edge-case, and performance test cases.
"""

import pytest


# ── Functional Tests ─────────────────────────────────────────────────


class TestOrderBookFunctional:
    """Core functionality of the order book endpoint."""

    def test_order_book_returns_200(self, api_client):
        result = api_client.get_order_book("BTCUSDT")
        assert result["status_code"] == 200

    def test_order_book_has_bids_and_asks(self, api_client):
        result = api_client.get_order_book("BTCUSDT")
        data = result["data"]
        assert "bids" in data and len(data["bids"]) > 0
        assert "asks" in data and len(data["asks"]) > 0

    def test_bid_ask_entries_are_price_qty_pairs(self, api_client):
        result = api_client.get_order_book("BTCUSDT", limit=5)
        for entry in result["data"]["bids"]:
            assert len(entry) == 2, "Each bid should be [price, qty]"
            float(entry[0])  # price is numeric string
            float(entry[1])  # quantity is numeric string

    def test_limit_parameter_respected(self, api_client):
        for limit in [5, 10, 20]:
            result = api_client.get_order_book("BTCUSDT", limit=limit)
            assert len(result["data"]["bids"]) <= limit
            assert len(result["data"]["asks"]) <= limit


# ── Regression Tests ─────────────────────────────────────────────────


class TestOrderBookRegression:
    """Confirm stable behaviour across major pairs."""

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT", "SOLUSDT"])
    def test_major_pairs_return_200(self, api_client, symbol):
        result = api_client.get_order_book(symbol)
        assert result["status_code"] == 200

    def test_last_update_id_is_positive(self, api_client):
        result = api_client.get_order_book("BTCUSDT")
        assert result["data"]["lastUpdateId"] > 0


# ── Schema Validation ────────────────────────────────────────────────


class TestOrderBookSchema:
    """Validate response structure against the expected schema."""

    def test_required_fields_present(self, api_client, test_data):
        result = api_client.get_order_book("BTCUSDT")
        schema = test_data["order_book_schema"]
        for field in schema["required_fields"]:
            assert field in result["data"], f"Missing field: {field}"

    def test_field_types(self, api_client, test_data):
        result = api_client.get_order_book("BTCUSDT")
        data = result["data"]
        expected = test_data["order_book_schema"]["field_types"]
        for field, type_name in expected.items():
            assert type(data[field]).__name__ == type_name, (
                f"{field}: expected {type_name}, got {type(data[field]).__name__}"
            )


# ── Negative Tests ───────────────────────────────────────────────────


class TestOrderBookNegative:
    """Validate error handling for invalid inputs."""

    @pytest.mark.parametrize("bad_symbol", ["INVALIDCOIN", "ZZZZZZZ"])
    def test_invalid_symbol_returns_400(self, api_client, bad_symbol):
        result = api_client.get_order_book(bad_symbol)
        assert result["status_code"] == 400

    def test_invalid_symbol_error_message(self, api_client):
        result = api_client.get_order_book("INVALIDCOIN")
        assert "msg" in result["data"]


# ── Edge Case Tests ──────────────────────────────────────────────────


class TestOrderBookEdgeCases:
    """Boundary and edge-case scenarios."""

    def test_minimum_limit(self, api_client):
        result = api_client.get_order_book("BTCUSDT", limit=1)
        assert result["status_code"] == 200
        assert len(result["data"]["bids"]) >= 1

    def test_maximum_limit(self, api_client):
        result = api_client.get_order_book("BTCUSDT", limit=5000)
        assert result["status_code"] == 200

    def test_zero_limit_handled(self, api_client):
        """The API may reject or default — we just ensure no crash."""
        result = api_client.get_order_book("BTCUSDT", limit=0)
        assert result["status_code"] is not None


# ── Performance Tests ────────────────────────────────────────────────


class TestOrderBookPerformance:
    """Response time validation."""

    def test_response_time_under_threshold(
        self, api_client, performance_threshold_ms
    ):
        result = api_client.get_order_book("BTCUSDT")
        assert result["response_time_ms"] < performance_threshold_ms, (
            f"Response took {result['response_time_ms']}ms "
            f"(threshold: {performance_threshold_ms}ms)"
        )
