"""
Database module for the Financial Data Exchange.
Uses SQLite for simplicity (thesis/demo project).
"""
import sqlite3
import os
import uuid
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "data_exchange.db")


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with tables and seed data."""
    conn = get_connection()
    cursor = conn.cursor()

    # --- Users table ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            api_key TEXT UNIQUE NOT NULL,
            tier TEXT DEFAULT 'free',
            daily_quota INTEGER DEFAULT 50,
            calls_today INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Databases (like Nasdaq's "databases") ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS databases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            datasets_count INTEGER DEFAULT 0,
            premium BOOLEAN DEFAULT 0
        )
    """)

    # --- Datasets ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS datasets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            database_code TEXT NOT NULL,
            dataset_code TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            frequency TEXT DEFAULT 'daily',
            column_names TEXT,
            data_type TEXT DEFAULT 'time_series',
            premium BOOLEAN DEFAULT 0,
            newest_available_date TEXT,
            oldest_available_date TEXT,
            UNIQUE(database_code, dataset_code),
            FOREIGN KEY (database_code) REFERENCES databases(code)
        )
    """)

    # --- Usage logs ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usage_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            api_key TEXT NOT NULL,
            endpoint TEXT NOT NULL,
            dataset_code TEXT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            response_status INTEGER
        )
    """)

    # --- Seed data ---
    _seed_data(cursor)

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


def _seed_data(cursor):
    """Insert demo data if tables are empty."""

    # Check if data already exists
    cursor.execute("SELECT COUNT(*) FROM databases")
    if cursor.fetchone()[0] > 0:
        return

    # --- Seed Databases ---
    databases = [
        ("MARKET", "Market Data", "Real-time and historical stock market data from major exchanges", 5, False),
        ("SENTIMENT", "Sentiment Analysis", "NLP-based sentiment scores derived from financial news and social media", 4, True),
        ("MACRO", "Macroeconomic Indicators", "Key macroeconomic indicators including GDP, CPI, unemployment rates", 3, False),
        ("CRYPTO", "Cryptocurrency Data", "Price and volume data for major cryptocurrencies", 3, False),
        ("ALT", "Alternative Data", "Non-traditional data sources including satellite imagery and web traffic", 2, True),
    ]
    cursor.executemany(
        "INSERT INTO databases (code, name, description, datasets_count, premium) VALUES (?, ?, ?, ?, ?)",
        databases
    )

    # --- Seed Datasets ---
    datasets = [
        # MARKET database
        ("MARKET", "AAPL", "Apple Inc. Stock Data", "Daily OHLCV data for Apple Inc.", "daily",
         "Date,Open,High,Low,Close,Volume,Adj_Close", "time_series", False, "2026-02-23", "2020-01-01"),
        ("MARKET", "GOOGL", "Alphabet Inc. Stock Data", "Daily OHLCV data for Alphabet", "daily",
         "Date,Open,High,Low,Close,Volume,Adj_Close", "time_series", False, "2026-02-23", "2020-01-01"),
        ("MARKET", "MSFT", "Microsoft Corp. Stock Data", "Daily OHLCV data for Microsoft", "daily",
         "Date,Open,High,Low,Close,Volume,Adj_Close", "time_series", False, "2026-02-23", "2020-01-01"),
        ("MARKET", "TSLA", "Tesla Inc. Stock Data", "Daily OHLCV data for Tesla", "daily",
         "Date,Open,High,Low,Close,Volume,Adj_Close", "time_series", False, "2026-02-23", "2020-01-01"),
        ("MARKET", "VN30", "VN30 Index Data", "Daily data for Vietnam VN30 Index", "daily",
         "Date,Open,High,Low,Close,Volume", "time_series", False, "2026-02-23", "2020-01-01"),

        # SENTIMENT database
        ("SENTIMENT", "AAPL", "Apple Sentiment Scores", "Daily sentiment scores from news analysis", "daily",
         "Date,Sentiment_Score,Positive,Negative,Neutral,News_Volume", "time_series", True, "2026-02-23", "2023-01-01"),
        ("SENTIMENT", "GOOGL", "Alphabet Sentiment Scores", "Daily sentiment scores", "daily",
         "Date,Sentiment_Score,Positive,Negative,Neutral,News_Volume", "time_series", True, "2026-02-23", "2023-01-01"),
        ("SENTIMENT", "MSFT", "Microsoft Sentiment Scores", "Daily sentiment scores", "daily",
         "Date,Sentiment_Score,Positive,Negative,Neutral,News_Volume", "time_series", True, "2026-02-23", "2023-01-01"),
        ("SENTIMENT", "CRYPTO_MOOD", "Crypto Market Sentiment", "Aggregated crypto market sentiment", "daily",
         "Date,Overall_Score,Bitcoin_Score,Ethereum_Score,Fear_Greed_Index", "time_series", True, "2026-02-23", "2023-01-01"),

        # MACRO database
        ("MACRO", "GDP_US", "US GDP Growth Rate", "Quarterly US GDP growth rate", "quarterly",
         "Date,GDP_Growth,GDP_Nominal,GDP_Real", "time_series", False, "2025-12-31", "2000-01-01"),
        ("MACRO", "CPI_VN", "Vietnam CPI Index", "Monthly Consumer Price Index for Vietnam", "monthly",
         "Date,CPI,CPI_Change,Food,Housing,Transport", "time_series", False, "2026-01-31", "2010-01-01"),
        ("MACRO", "INTEREST_RATE", "Central Bank Interest Rates", "Interest rates from major central banks", "monthly",
         "Date,FED,ECB,BOJ,SBV", "time_series", False, "2026-01-31", "2000-01-01"),

        # CRYPTO database
        ("CRYPTO", "BTC", "Bitcoin Price Data", "Daily Bitcoin OHLCV data", "daily",
         "Date,Open,High,Low,Close,Volume,Market_Cap", "time_series", False, "2026-02-23", "2015-01-01"),
        ("CRYPTO", "ETH", "Ethereum Price Data", "Daily Ethereum OHLCV data", "daily",
         "Date,Open,High,Low,Close,Volume,Market_Cap", "time_series", False, "2026-02-23", "2017-01-01"),
        ("CRYPTO", "SOL", "Solana Price Data", "Daily Solana OHLCV data", "daily",
         "Date,Open,High,Low,Close,Volume,Market_Cap", "time_series", False, "2026-02-23", "2020-01-01"),

        # ALT database
        ("ALT", "WEB_TRAFFIC", "Website Traffic Index", "Estimated web traffic for major e-commerce sites", "weekly",
         "Date,Amazon,Shopee,Lazada,Tiki,Traffic_Index", "time_series", True, "2026-02-23", "2022-01-01"),
        ("ALT", "SATELLITE", "Satellite Activity Index", "Economic activity index derived from satellite data", "monthly",
         "Date,Activity_Index,Industrial,Retail,Agriculture", "time_series", True, "2026-01-31", "2022-01-01"),
    ]
    cursor.executemany(
        """INSERT INTO datasets
           (database_code, dataset_code, name, description, frequency,
            column_names, data_type, premium, newest_available_date, oldest_available_date)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        datasets
    )

    # --- Seed a demo user ---
    demo_key = "demo_" + uuid.uuid4().hex[:16]
    cursor.execute(
        "INSERT INTO users (email, api_key, tier, daily_quota) VALUES (?, ?, ?, ?)",
        ("demo@exchange.vn", demo_key, "premium", 1000)
    )
    print(f"[DB] Demo API key: {demo_key}")
