"""
Database model for VDataLink.
Represents a database (collection of datasets) on the exchange.

Usage:
    import vdatalink

    # List all databases
    dbs = vdatalink.Database.list()
    for db in dbs:
        print(f"{db.code}: {db.name}")

    # Get a specific database
    market = vdatalink.Database("MARKET")
    print(market.name)
    print(market.datasets)
"""
from typing import List, Optional
from .connection import request


class Database:
    """
    Represents a database on the Data Exchange.
    A database is a collection of related datasets.

    Mirrors: nasdaqdatalink.Database
    """

    def __init__(self, code: str):
        """
        Initialize a Database object.

        Args:
            code: Database code (e.g., "MARKET", "SENTIMENT")
        """
        self.code = code.upper()
        self._metadata = None
        self._datasets = None

    def _fetch_metadata(self):
        """Fetch metadata from the API."""
        if self._metadata is None:
            response = request("GET", f"/databases/{self.code}")
            self._metadata = response["database"]
            self._datasets = response.get("datasets", [])

    @property
    def name(self) -> str:
        """Database name."""
        self._fetch_metadata()
        return self._metadata["name"]

    @property
    def description(self) -> str:
        """Database description."""
        self._fetch_metadata()
        return self._metadata["description"]

    @property
    def premium(self) -> bool:
        """Whether this is a premium database."""
        self._fetch_metadata()
        return bool(self._metadata["premium"])

    @property
    def datasets_count(self) -> int:
        """Number of datasets in this database."""
        self._fetch_metadata()
        return self._metadata["datasets_count"]

    @property
    def datasets(self) -> list:
        """List of datasets in this database."""
        self._fetch_metadata()
        return self._datasets

    @classmethod
    def list(cls) -> List["Database"]:
        """
        List all available databases.

        Returns:
            List of Database objects

        Example:
            >>> dbs = vdatalink.Database.list()
            >>> for db in dbs:
            ...     print(f"{db.code}: {db.name} ({'premium' if db.premium else 'free'})")
        """
        response = request("GET", "/databases")
        databases = []
        for db_data in response["databases"]:
            db = cls(db_data["code"])
            db._metadata = db_data
            databases.append(db)
        return databases

    def __repr__(self):
        return f"Database(code='{self.code}')"

    def __str__(self):
        self._fetch_metadata()
        return f"{self.code}: {self.name} ({self.datasets_count} datasets)"
