"""
Dataset model for VDataLink.
Represents a specific dataset within a database.

Usage:
    import vdatalink

    # Get dataset metadata
    ds = vdatalink.Dataset("MARKET/AAPL")
    print(ds.name)
    print(ds.frequency)
    print(ds.column_names)

    # Get the data as DataFrame
    df = ds.data()
    df = ds.data(start_date="2024-06-01", rows=50)

    # Search datasets
    results = vdatalink.Dataset.search("sentiment")
"""
import pandas as pd
from typing import List, Optional
from .connection import request
from .api import get


class Dataset:
    """
    Represents a dataset on the Data Exchange.

    Mirrors: nasdaqdatalink.Dataset
    """

    def __init__(self, code: str):
        """
        Initialize a Dataset object.

        Args:
            code: Full dataset code in format "DATABASE/DATASET"
                 Example: "MARKET/AAPL", "SENTIMENT/GOOGL"
        """
        parts = code.strip().split("/")
        if len(parts) != 2:
            raise ValueError(
                f"Invalid dataset code: '{code}'. "
                "Use format 'DATABASE/DATASET', e.g., 'MARKET/AAPL'"
            )
        self.database_code = parts[0].upper()
        self.dataset_code = parts[1].upper()
        self.code = f"{self.database_code}/{self.dataset_code}"
        self._metadata = None

    def _fetch_metadata(self):
        """Fetch metadata from the API."""
        if self._metadata is None:
            response = request(
                "GET",
                f"/datasets/{self.database_code}/{self.dataset_code}/metadata"
            )
            self._metadata = response["dataset"]

    @property
    def name(self) -> str:
        """Dataset name."""
        self._fetch_metadata()
        return self._metadata["name"]

    @property
    def description(self) -> str:
        """Dataset description."""
        self._fetch_metadata()
        return self._metadata["description"]

    @property
    def frequency(self) -> str:
        """Data frequency (daily, weekly, monthly, etc.)."""
        self._fetch_metadata()
        return self._metadata["frequency"]

    @property
    def column_names(self) -> list:
        """Column names in the dataset."""
        self._fetch_metadata()
        cols = self._metadata["column_names"]
        if isinstance(cols, str):
            return cols.split(",")
        return cols

    @property
    def premium(self) -> bool:
        """Whether this is a premium dataset."""
        self._fetch_metadata()
        return bool(self._metadata["premium"])

    @property
    def newest_available_date(self) -> str:
        """Most recent date with data available."""
        self._fetch_metadata()
        return self._metadata.get("newest_available_date")

    @property
    def oldest_available_date(self) -> str:
        """Earliest date with data available."""
        self._fetch_metadata()
        return self._metadata.get("oldest_available_date")

    def data(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        rows: Optional[int] = None,
        order: str = "asc",
    ) -> pd.DataFrame:
        """
        Get the actual data as a pandas DataFrame.

        Args:
            start_date: Start date filter (YYYY-MM-DD)
            end_date: End date filter (YYYY-MM-DD)
            rows: Number of rows to return
            order: Sort order - "asc" or "desc"

        Returns:
            pd.DataFrame with Date as index
        """
        return get(
            self.code,
            start_date=start_date,
            end_date=end_date,
            rows=rows,
            order=order,
        )

    @classmethod
    def search(cls, query: str, database_code: Optional[str] = None) -> List["Dataset"]:
        """
        Search for datasets.

        Args:
            query: Search term
            database_code: Optional database filter

        Returns:
            List of Dataset objects matching the query

        Example:
            >>> results = vdatalink.Dataset.search("apple")
            >>> for ds in results:
            ...     print(f"{ds.code}: {ds.name}")
        """
        params = {"query": query}
        if database_code:
            params["database_code"] = database_code

        response = request("GET", "/datasets", params=params)

        datasets = []
        for ds_data in response["datasets"]:
            code = f"{ds_data['database_code']}/{ds_data['dataset_code']}"
            ds = cls(code)
            ds._metadata = ds_data
            datasets.append(ds)

        return datasets

    @classmethod
    def list(cls, database_code: Optional[str] = None) -> List["Dataset"]:
        """
        List all available datasets.

        Args:
            database_code: Optional filter by database

        Returns:
            List of Dataset objects
        """
        params = {}
        if database_code:
            params["database_code"] = database_code

        response = request("GET", "/datasets", params=params)

        datasets = []
        for ds_data in response["datasets"]:
            code = f"{ds_data['database_code']}/{ds_data['dataset_code']}"
            ds = cls(code)
            ds._metadata = ds_data
            datasets.append(ds)

        return datasets

    def __repr__(self):
        return f"Dataset(code='{self.code}')"

    def __str__(self):
        self._fetch_metadata()
        premium_tag = " [PREMIUM]" if self.premium else ""
        return f"{self.code}: {self.name} ({self.frequency}){premium_tag}"
