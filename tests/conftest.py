"""
Shared pytest fixtures and test data loaders for the test suite.
"""

import json
import os

import pytest

from api.exchange_client import ExchangeAPIClient

DATA_DIR = os.path.join(os.path.dirname(__file__), os.pardir, "data")


@pytest.fixture(scope="session")
def api_client():
    """Session-scoped API client reused across all tests."""
    return ExchangeAPIClient()


@pytest.fixture(scope="session")
def test_data():
    """Load the shared test data file once per session."""
    path = os.path.join(DATA_DIR, "test_data.json")
    with open(path, "r") as fh:
        return json.load(fh)


@pytest.fixture(scope="session")
def valid_symbols(test_data):
    return test_data["valid_symbols"]


@pytest.fixture(scope="session")
def invalid_symbols(test_data):
    return test_data["invalid_symbols"]


@pytest.fixture(scope="session")
def performance_threshold_ms(test_data):
    return test_data["performance_threshold_ms"]
