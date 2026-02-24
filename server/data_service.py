"""
Data Generation Service.
Generates realistic mock financial data for the thesis demo.
This avoids dependency on external APIs and ensures consistent demo data.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional


def generate_stock_data(
    symbol: str,
    start_date: str = "2024-01-01",
    end_date: str = "2026-02-23",
    rows: Optional[int] = None
) -> pd.DataFrame:
    """
    Generate realistic mock OHLCV stock data using geometric Brownian motion.
    """
    # Base prices for different symbols
    base_prices = {
        "AAPL": 180.0, "GOOGL": 140.0, "MSFT": 370.0,
        "TSLA": 240.0, "VN30": 1200.0,
        "BTC": 42000.0, "ETH": 2200.0, "SOL": 95.0,
    }

    base_price = base_prices.get(symbol, 100.0)
    np.random.seed(hash(symbol) % (2**31))

    dates = pd.bdate_range(start=start_date, end=end_date)
    if rows:
        dates = dates[-rows:]

    n = len(dates)
    # Geometric Brownian Motion parameters
    mu = 0.0005  # daily drift
    sigma = 0.02  # daily volatility

    returns = np.random.normal(mu, sigma, n)
    price_series = base_price * np.cumprod(1 + returns)

    # Generate OHLCV
    data = {
        "Date": dates,
        "Open": price_series * (1 + np.random.uniform(-0.005, 0.005, n)),
        "High": price_series * (1 + np.abs(np.random.normal(0, 0.01, n))),
        "Low": price_series * (1 - np.abs(np.random.normal(0, 0.01, n))),
        "Close": price_series,
        "Volume": np.random.randint(1_000_000, 50_000_000, n),
        "Adj_Close": price_series * 0.998,
    }

    df = pd.DataFrame(data)
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    return df


def generate_sentiment_data(
    symbol: str,
    start_date: str = "2024-01-01",
    end_date: str = "2026-02-23",
    rows: Optional[int] = None
) -> pd.DataFrame:
    """Generate mock sentiment analysis data."""
    np.random.seed(hash(f"sent_{symbol}") % (2**31))

    dates = pd.bdate_range(start=start_date, end=end_date)
    if rows:
        dates = dates[-rows:]
    n = len(dates)

    # Sentiment scores with some autocorrelation
    base_sentiment = np.random.normal(0.1, 0.3, n)
    sentiment = pd.Series(base_sentiment).ewm(span=5).mean().values
    sentiment = np.clip(sentiment, -1, 1)

    positive = np.clip(0.5 + sentiment * 0.3 + np.random.normal(0, 0.05, n), 0, 1)
    negative = np.clip(0.3 - sentiment * 0.2 + np.random.normal(0, 0.05, n), 0, 1)
    neutral = 1 - positive - negative
    neutral = np.clip(neutral, 0, 1)

    # Normalize
    total = positive + negative + neutral
    positive /= total
    negative /= total
    neutral /= total

    data = {
        "Date": dates.strftime("%Y-%m-%d"),
        "Sentiment_Score": np.round(sentiment, 4),
        "Positive": np.round(positive, 4),
        "Negative": np.round(negative, 4),
        "Neutral": np.round(neutral, 4),
        "News_Volume": np.random.randint(5, 200, n),
    }
    return pd.DataFrame(data)


def generate_macro_data(
    indicator: str,
    start_date: str = "2020-01-01",
    end_date: str = "2026-02-23"
) -> pd.DataFrame:
    """Generate mock macroeconomic indicator data."""
    np.random.seed(hash(f"macro_{indicator}") % (2**31))

    if "GDP" in indicator:
        dates = pd.date_range(start=start_date, end=end_date, freq="QS")
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "GDP_Growth": np.round(np.random.normal(2.5, 1.0, len(dates)), 2),
            "GDP_Nominal": np.round(np.cumsum(np.random.normal(500, 50, len(dates))) + 20000, 1),
            "GDP_Real": np.round(np.cumsum(np.random.normal(400, 40, len(dates))) + 18000, 1),
        }
    elif "CPI" in indicator:
        dates = pd.date_range(start=start_date, end=end_date, freq="MS")
        base_cpi = 100
        cpi_values = base_cpi + np.cumsum(np.random.normal(0.3, 0.15, len(dates)))
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "CPI": np.round(cpi_values, 2),
            "CPI_Change": np.round(np.random.normal(0.3, 0.15, len(dates)), 2),
            "Food": np.round(cpi_values * (1 + np.random.normal(0.02, 0.01, len(dates))), 2),
            "Housing": np.round(cpi_values * (1 + np.random.normal(0.01, 0.005, len(dates))), 2),
            "Transport": np.round(cpi_values * (1 + np.random.normal(-0.01, 0.02, len(dates))), 2),
        }
    elif "INTEREST" in indicator:
        dates = pd.date_range(start=start_date, end=end_date, freq="MS")
        n = len(dates)
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "FED": np.round(np.clip(np.cumsum(np.random.choice([-0.25, 0, 0.25], n, p=[0.2, 0.6, 0.2])) + 2.0, 0, 8), 2),
            "ECB": np.round(np.clip(np.cumsum(np.random.choice([-0.25, 0, 0.25], n, p=[0.2, 0.6, 0.2])) + 1.0, 0, 6), 2),
            "BOJ": np.round(np.clip(np.random.normal(-0.1, 0.05, n), -0.5, 0.5), 2),
            "SBV": np.round(np.clip(np.cumsum(np.random.choice([-0.25, 0, 0.25], n, p=[0.3, 0.5, 0.2])) + 4.5, 2, 8), 2),
        }
    else:
        dates = pd.date_range(start=start_date, end=end_date, freq="MS")
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "Value": np.round(np.random.normal(100, 10, len(dates)), 2),
        }

    return pd.DataFrame(data)


def generate_alt_data(
    dataset: str,
    start_date: str = "2023-01-01",
    end_date: str = "2026-02-23"
) -> pd.DataFrame:
    """Generate mock alternative data."""
    np.random.seed(hash(f"alt_{dataset}") % (2**31))

    if "TRAFFIC" in dataset:
        dates = pd.date_range(start=start_date, end=end_date, freq="W-MON")
        n = len(dates)
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "Amazon": np.random.randint(80, 120, n),
            "Shopee": np.random.randint(60, 110, n),
            "Lazada": np.random.randint(40, 90, n),
            "Tiki": np.random.randint(30, 80, n),
            "Traffic_Index": np.round(np.random.normal(100, 15, n), 1),
        }
    elif "SATELLITE" in dataset:
        dates = pd.date_range(start=start_date, end=end_date, freq="MS")
        n = len(dates)
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "Activity_Index": np.round(np.random.normal(100, 10, n), 1),
            "Industrial": np.round(np.random.normal(105, 12, n), 1),
            "Retail": np.round(np.random.normal(98, 8, n), 1),
            "Agriculture": np.round(np.random.normal(95, 15, n), 1),
        }
    else:
        dates = pd.date_range(start=start_date, end=end_date, freq="MS")
        data = {
            "Date": dates.strftime("%Y-%m-%d"),
            "Value": np.round(np.random.normal(100, 10, len(dates)), 2),
        }

    return pd.DataFrame(data)


def get_data_for_dataset(
    database_code: str,
    dataset_code: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    rows: Optional[int] = None
) -> pd.DataFrame:
    """
    Main dispatcher: returns data for any database/dataset combination.
    This is the core function that the API endpoints call.
    """
    start = start_date or "2024-01-01"
    end = end_date or "2026-02-23"

    if database_code == "MARKET":
        return generate_stock_data(dataset_code, start, end, rows)
    elif database_code == "SENTIMENT":
        return generate_sentiment_data(dataset_code, start, end, rows)
    elif database_code == "MACRO":
        return generate_macro_data(dataset_code, start, end)
    elif database_code == "CRYPTO":
        return generate_stock_data(dataset_code, start, end, rows)
    elif database_code == "ALT":
        return generate_alt_data(dataset_code, start, end)
    else:
        raise ValueError(f"Unknown database: {database_code}")
