"""
Main API functions for VDataLink.
These are the top-level functions that users interact with.

Usage:
    import vdatalink

    # Simple get - returns pandas DataFrame
    df = vdatalink.get("MARKET/AAPL")

    # With parameters
    df = vdatalink.get("MARKET/AAPL", start_date="2024-01-01", rows=100)

    # As a table (alias)
    df = vdatalink.get_table("MARKET/AAPL")
"""
import pandas as pd
from typing import Optional, Union, List
from .connection import request


def get(
    dataset_code: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    rows: Optional[int] = None,
    order: str = "asc",
    column_index: Optional[Union[List[int], str]] = None,
    returns: str = "pandas",
) -> Union[pd.DataFrame, dict]:
    """
    Get data from a dataset. This is the MAIN function.

    Mirrors: nasdaqdatalink.get("DATABASE/DATASET")

    Args:
        dataset_code: Dataset identifier in format "DATABASE_CODE/DATASET_CODE"
                     Example: "MARKET/AAPL", "SENTIMENT/GOOGL", "MACRO/GDP_US"
        start_date: Start date filter (YYYY-MM-DD)
        end_date: End date filter (YYYY-MM-DD)
        rows: Number of most recent rows to return
        order: Sort order - "asc" (oldest first) or "desc" (newest first)
        column_index: Columns to return (list of indices or comma-separated string)
        returns: Return type - "pandas" (default) or "dict"

    Returns:
        pd.DataFrame or dict depending on 'returns' parameter

    Example:
        >>> import vdatalink
        >>> vdatalink.ApiConfig.api_key = "your_key"
        >>> df = vdatalink.get("MARKET/AAPL", rows=5)
        >>> print(df)
                      Open     High      Low    Close    Volume  Adj_Close
        Date
        2026-02-17  185.23  186.10   184.50   185.80  25000000    185.43
        ...
    """
    # Parse dataset code
    parts = dataset_code.strip().split("/")
    if len(parts) != 2:
        raise ValueError(
            f"Invalid dataset code: '{dataset_code}'. "
            "Use format 'DATABASE_CODE/DATASET_CODE', e.g., 'MARKET/AAPL'"
        )

    database_code, ds_code = parts

    # Build query parameters
    params = {}
    if start_date:
        params["start_date"] = start_date
    if end_date:
        params["end_date"] = end_date
    if rows:
        params["rows"] = rows
    if order:
        params["order"] = order
    if column_index:
        if isinstance(column_index, list):
            params["column_index"] = ",".join(str(i) for i in column_index)
        else:
            params["column_index"] = str(column_index)

    # Make API request
    response = request("GET", f"/datasets/{database_code}/{ds_code}", params=params)

    # Return raw dict if requested
    if returns == "dict":
        return response

    # Convert to pandas DataFrame
    dataset = response["dataset"]
    columns = dataset["column_names"]
    data = dataset["data"]

    df = pd.DataFrame(data, columns=columns)

    # Set Date as index (like yfinance/nasdaqdatalink)
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"])
        df.set_index("Date", inplace=True)

    return df


def get_table(
    datatable_code: str,
    **kwargs
) -> pd.DataFrame:
    """
    Alias for get(). Mirrors nasdaqdatalink.get_table().

    Args:
        datatable_code: Dataset identifier in format "DATABASE_CODE/DATASET_CODE"
        **kwargs: Same parameters as get()

    Returns:
        pd.DataFrame
    """
    return get(datatable_code, **kwargs)


def export_table(
    dataset_code: str,
    filename: str,
    file_format: str = "csv",
    **kwargs
):
    """
    Download dataset data and save to file.

    Args:
        dataset_code: Dataset identifier
        filename: Output file path
        file_format: 'csv' or 'json'
        **kwargs: Same parameters as get()
    """
    df = get(dataset_code, **kwargs)

    if file_format == "csv":
        df.to_csv(filename)
        print(f"Data saved to {filename} ({len(df)} rows)")
    elif file_format == "json":
        df.to_json(filename, orient="records", date_format="iso", indent=2)
        print(f"Data saved to {filename} ({len(df)} rows)")
    else:
        raise ValueError(f"Unsupported format: {file_format}. Use 'csv' or 'json'.")
