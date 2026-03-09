"""
Test suite for the /api/v3/ticker/price endpoint.

Covers functional, regression, negative, schema-validation,
and performance test cases for market ticker data.
"""

import pytest


# ── Functional Tests ─────────────────────────────────────────────────


class TestTickerPriceFunctional:
    """Verify core ticker-price functionality."""

    def test_single_symbol_returns_200(self, api_client):
        result = api_client.get_ticker_price("BTCUSDT")
        assert result["status_code"] == 200, f"Unexpected status: {result}"

    def test_single_symbol_response_contains_price(self, api_client):
        result = api_client.get_ticker_price("BTCUSDT")
        data = result["data"]
        assert "price" in data
        assert float(data["price"]) > 0

    def test_single_symbol_response_contains_symbol(self, api_client):
        result = api_client.get_ticker_price("BTCUSDT")
        assert result["data"]["symbol"] == "BTCUSDT"

    def test_all_symbols_returns_list(self, api_client):
        result = api_client.get_ticker_price()
        assert result["status_code"] == 200
        assert isinstance(result["data"], list)
        assert len(result["data"]) > 0


# ── Regression Tests ─────────────────────────────────────────────────


class TestTickerPriceRegression:
    """Ensure previously stable behaviour has not regressed."""

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT", "BNBUSDT"])
    def test_major_pairs_return_200(self, api_client, symbol):
        result = api_client.get_ticker_price(symbol)
        assert result["status_code"] == 200

    @pytest.mark.parametrize("symbol", ["BTCUSDT", "ETHUSDT", "BNBUSDT"])
    def test_price_is_numeric_string(self, api_client, symbol):
        result = api_client.get_ticker_price(symbol)
        price = result["data"]["price"]
        assert isinstance(price, str)
        float(price)  # raises ValueError if not numeric


# ── Schema Validation ────────────────────────────────────────────────


class TestTickerPriceSchema:
    """Validate the response payload against the expected schema."""

    def test_required_fields_present(self, api_client, test_data):
        result = api_client.get_ticker_price("BTCUSDT")
        schema = test_data["ticker_price_schema"]
        for field in schema["required_fields"]:
            assert field in result["data"], f"Missing field: {field}"

    def test_field_types(self, api_client, test_data):
        result = api_client.get_ticker_price("BTCUSDT")
        data = result["data"]
        expected_types = test_data["ticker_price_schema"]["field_types"]
        for field, type_name in expected_types.items():
            assert type(data[field]).__name__ == type_name, (
                f"{field}: expected {type_name}, got {type(data[field]).__name__}"
            )


# ── Negative Tests ───────────────────────────────────────────────────


class TestTickerPriceNegative:
    """Validate error handling for bad inputs."""

    @pytest.mark.parametrize("bad_symbol", ["INVALIDCOIN", "ZZZZZZZ", "123456"])
    def test_invalid_symbol_returns_400(self, api_client, bad_symbol):
        result = api_client.get_ticker_price(bad_symbol)
        assert result["status_code"] == 400

    def test_invalid_symbol_contains_error_message(self, api_client):
        result = api_client.get_ticker_price("INVALIDCOIN")
        assert result["data"].get("msg"), "Expected an error message in response"


# ── Performance Tests ────────────────────────────────────────────────


class TestTickerPricePerformance:
    """Ensure response times stay within acceptable bounds."""

    def test_response_time_under_threshold(
        self, api_client, performance_threshold_ms
    ):
        result = api_client.get_ticker_price("BTCUSDT")
        assert result["response_time_ms"] is not None
        assert result["response_time_ms"] < performance_threshold_ms, (
            f"Response took {result['response_time_ms']}ms "
            f"(threshold: {performance_threshold_ms}ms)"
        )
