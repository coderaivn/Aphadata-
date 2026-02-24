"""
╔══════════════════════════════════════════════════════════════════╗
║           VDataLink - Demo Script                                ║
║   Financial Data Exchange Client Library Demo                    ║
║   (Modeled after Nasdaq Data Link / Quandl)                     ║
╚══════════════════════════════════════════════════════════════════╝

This demo shows how to use the vdatalink library,
which works just like nasdaqdatalink (formerly quandl).

BEFORE RUNNING:
  1. Start the server:  cd server && python main.py
  2. Register to get an API key (or use the demo key from DB init)
"""

import sys
import os

# Add client folder to path (for development without pip install)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "client"))

import vdatalink


def separator(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    # ── Step 0: Configure ──────────────────────────────────────
    separator("STEP 0: Configuration")

    # Use the pre-seeded demo user (demo@exchange.vn has premium access)
    import requests
    print("Getting API key for demo user (demo@exchange.vn)...")
    resp = requests.post(
        "http://localhost:8000/api/v3/auth/register",
        params={"email": "demo@exchange.vn"}
    )
    result = resp.json()
    api_key = result["api_key"]
    print(f"  API Key: {api_key}")
    print(f"  Tier: premium (seeded demo user)")

    # Set up the client
    vdatalink.ApiConfig.api_key = api_key
    vdatalink.ApiConfig.api_base = "http://localhost:8000"

    print("\n  [OK] Configuration complete!")
    print(f"  [OK] Server: {vdatalink.ApiConfig.api_base}")

    # ── Step 1: List Databases ─────────────────────────────────
    separator("STEP 1: List Available Databases")
    print("  >>> dbs = vdatalink.Database.list()")

    dbs = vdatalink.Database.list()
    for db in dbs:
        premium = "[PREMIUM]" if db.premium else "[FREE]   "
        print(f"  {db.code:12s} | {db.name:35s} | {premium}")

    # ── Step 2: Get Data (The Main Feature!) ───────────────────
    separator("STEP 2: Get Data - vdatalink.get('MARKET/AAPL')")
    print("  >>> df = vdatalink.get('MARKET/AAPL', rows=10)")

    df = vdatalink.get("MARKET/AAPL", rows=10)
    print(f"\n  Type: {type(df)}")
    print(f"  Shape: {df.shape}")
    print(f"\n{df.to_string()}")

    # ── Step 3: Get with Date Range ────────────────────────────
    separator("STEP 3: Get Data with Date Range")
    print("  >>> df = vdatalink.get('MARKET/GOOGL', start_date='2025-01-01', end_date='2025-03-01')")

    df = vdatalink.get("MARKET/GOOGL", start_date="2025-01-01", end_date="2025-03-01")
    print(f"\n  Rows: {len(df)}")
    print(f"  Columns: {list(df.columns)}")
    print(f"\n  First 5 rows:")
    print(df.head().to_string())

    # ── Step 4: Sentiment Data ─────────────────────────────────
    separator("STEP 4: Sentiment Analysis Data")
    print("  >>> df = vdatalink.get('SENTIMENT/AAPL', rows=10)")

    df = vdatalink.get("SENTIMENT/AAPL", rows=10)
    print(f"\n{df.to_string()}")

    # ── Step 5: Search Datasets ────────────────────────────────
    separator("STEP 5: Search Datasets")
    print("  >>> results = vdatalink.Dataset.search('Bitcoin')")

    results = vdatalink.Dataset.search("Bitcoin")
    print(f"\n  Found {len(results)} datasets:")
    for ds in results:
        print(f"    - {ds}")

    # ── Step 6: Dataset Object ─────────────────────────────────
    separator("STEP 6: Dataset Object (OOP Style)")
    print("  >>> ds = vdatalink.Dataset('MACRO/GDP_US')")

    ds = vdatalink.Dataset("MACRO/GDP_US")
    print(f"  Name: {ds.name}")
    print(f"  Frequency: {ds.frequency}")
    print(f"  Columns: {ds.column_names}")
    print(f"  Premium: {ds.premium}")

    print("\n  >>> df = ds.data(rows=8)")
    df = ds.data(rows=8)
    print(f"\n{df.to_string()}")

    # ── Step 7: Crypto Data ────────────────────────────────────
    separator("STEP 7: Cryptocurrency Data")
    print("  >>> df = vdatalink.get('CRYPTO/BTC', rows=10)")

    df = vdatalink.get("CRYPTO/BTC", rows=10)
    print(f"\n{df.to_string()}")

    # ── Step 8: Export to CSV ──────────────────────────────────
    separator("STEP 8: Export Data to File")
    print("  >>> vdatalink.export_table('MARKET/AAPL', 'aapl_data.csv', rows=50)")

    from vdatalink.api import export_table
    export_table("MARKET/AAPL", "aapl_data.csv", rows=50)
    print("  [OK] Data exported successfully!")

    # ── Step 9: Account Info ───────────────────────────────────
    separator("STEP 9: Account Information")
    from vdatalink.connection import request
    account = request("GET", "/account")
    print(f"  Email: {account['account']['email']}")
    print(f"  Tier: {account['account']['tier']}")
    print(f"  Calls Remaining: {account['account']['calls_remaining']}")

    # ── Summary ────────────────────────────────────────────────
    separator("DEMO COMPLETE!")
    print("""
  +-----------------------------------------------------------+
  |  VDataLink works just like nasdaqdatalink:               |
  |                                                          |
  |  import vdatalink                                        |
  |  vdatalink.ApiConfig.api_key = "YOUR_KEY"                |
  |  df = vdatalink.get("MARKET/AAPL")     # -> DataFrame   |
  |  df = vdatalink.get("SENTIMENT/GOOGL") # -> DataFrame   |
  |  dbs = vdatalink.Database.list()       # -> [Database]  |
  |  ds = vdatalink.Dataset("CRYPTO/BTC")  # -> Dataset obj |
  |  results = vdatalink.Dataset.search("keyword")          |
  +-----------------------------------------------------------+
    """)


if __name__ == "__main__":
    main()
