# Crypto Exchange API Testing Lab

Automated QA testing framework for cryptocurrency exchange REST APIs, built with Python and pytest.

This project demonstrates how QA engineers validate API reliability, data integrity, and performance for fintech platforms — using the [Binance US public API](https://docs.binance.us/) as a live test target.

---

## Project Structure

```
crypto-exchange-testing-lab/
├── api/
│   └── exchange_client.py      # Reusable API client
├── tests/
│   ├── conftest.py             # Shared fixtures & test data loader
│   ├── test_market_data.py     # Ticker price endpoint tests
│   ├── test_order_book.py      # Order book endpoint tests
│   └── test_trade_history.py   # Recent trades endpoint tests
├── data/
│   └── test_data.json          # Parameterised test data & schemas
├── reports/                    # Generated HTML test reports
├── .github/workflows/ci.yml   # GitHub Actions CI pipeline
├── requirements.txt
├── pytest.ini
└── README.md
```

## API Testing Strategy

### Endpoints Under Test

| Endpoint              | Method | Description              |
|-----------------------|--------|--------------------------|
| `/api/v3/ticker/price`| GET    | Current ticker price     |
| `/api/v3/depth`       | GET    | Order book (bids & asks) |
| `/api/v3/trades`      | GET    | Recent trade history     |

### Test Types

| Category              | Purpose                                              |
|-----------------------|------------------------------------------------------|
| **Functional**        | Verify correct responses for valid requests          |
| **Regression**        | Confirm major trading pairs remain stable            |
| **Schema Validation** | Assert response fields and data types match contract |
| **Negative**          | Validate error handling for invalid symbols/inputs   |
| **Edge Case**         | Test boundary conditions (limits, timestamps)        |
| **Performance**       | Ensure response times stay below threshold           |

## Test Coverage

| Test File                  | Test Cases | Covers                                          |
|----------------------------|------------|--------------------------------------------------|
| `test_market_data.py`      | 12         | Ticker price — functional, regression, schema, negative, performance |
| `test_order_book.py`       | 13         | Order book — functional, regression, schema, negative, edge, performance |
| `test_trade_history.py`    | 14         | Recent trades — functional, regression, schema, negative, edge, performance |

**Total: ~39 automated test cases**

## Getting Started

### Prerequisites

- Python 3.10+
- pip

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest
```

Tests execute with verbose output and generate an HTML report at `reports/test_report.html`.

### Run a Specific Test File

```bash
pytest tests/test_market_data.py
```

### Run by Test Category (marker)

```bash
pytest -m regression
```

## Test Reporting

The project uses [pytest-html](https://github.com/pytest-dev/pytest-html) to produce self-contained HTML reports after each run.

Reports are saved to the `reports/` directory and include:

- Pass/fail status for every test
- Assertion details on failures
- Execution time per test

## CI/CD Pipeline

A GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and pull request to `main`:

1. **Checkout** — clones the repository
2. **Setup Python 3.12** — configures the runtime
3. **Install dependencies** — installs packages from `requirements.txt`
4. **Run pytest** — executes the full test suite
5. **Upload report** — archives the HTML report as a build artifact (retained 14 days)

The pipeline runs automatically and the test report can be downloaded from the workflow's **Artifacts** section.

## API Client

`api/exchange_client.py` provides a reusable `ExchangeAPIClient` class with:

- **Configurable base URL** — defaults to Binance, swappable for any compatible API
- **Structured response envelope** — every call returns `status_code`, `response_time_ms`, `data`, and `error`
- **Graceful error handling** — timeouts, connection errors, and HTTP errors are caught and surfaced cleanly
- **Session reuse** — a persistent `requests.Session` for connection pooling

## Technologies

- **Python 3.12**
- **pytest** — test framework
- **requests** — HTTP client
- **pytest-html** — HTML report generation
- **GitHub Actions** — CI/CD automation
