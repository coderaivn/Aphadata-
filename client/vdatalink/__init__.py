"""
VDataLink - Python Client Library for VN Financial Data Exchange.

Inspired by nasdaqdatalink (formerly quandl) Python library.

Usage:
    import vdatalink

    # Configure
    vdatalink.ApiConfig.api_key = "your_api_key"

    # Get data (returns pandas DataFrame)
    df = vdatalink.get("MARKET/AAPL")
    df = vdatalink.get("SENTIMENT/AAPL", start_date="2024-01-01", rows=100)

    # List databases
    dbs = vdatalink.Database.list()

    # Search datasets
    results = vdatalink.Dataset.search("apple")
"""

from .config import ApiConfig
from .api import get, get_table, export_table
from .database import Database
from .dataset import Dataset

__version__ = "1.0.0"
__all__ = ["ApiConfig", "get", "get_table", "export_table", "Database", "Dataset"]
