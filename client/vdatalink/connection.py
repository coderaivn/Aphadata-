"""
HTTP connection layer for VDataLink.
Handles all HTTP requests to the Data Exchange server.
"""
import requests
from typing import Optional, Dict, Any
from .config import ApiConfig


class ConnectionError(Exception):
    """Raised when the server is unreachable."""
    pass


class AuthenticationError(Exception):
    """Raised when API key is invalid or missing."""
    pass


class QuotaExceededError(Exception):
    """Raised when the daily API call quota is exceeded."""
    pass


class NotFoundError(Exception):
    """Raised when a dataset or database is not found."""
    pass


class ForbiddenError(Exception):
    """Raised when trying to access premium data without subscription."""
    pass


def request(
    method: str,
    path: str,
    params: Optional[Dict[str, Any]] = None,
    data: Optional[Dict[str, Any]] = None,
) -> Dict:
    """
    Make an authenticated HTTP request to the Data Exchange API.

    Args:
        method: HTTP method (GET, POST, etc.)
        path: API path (e.g., "/databases")
        params: Query parameters
        data: Request body data

    Returns:
        dict: Parsed JSON response

    Raises:
        AuthenticationError: If API key is missing or invalid
        QuotaExceededError: If daily quota is exceeded
        NotFoundError: If resource is not found
        ConnectionError: If server is unreachable
    """
    if not ApiConfig.api_key and "/auth/" not in path:
        raise AuthenticationError(
            "API key not set. Use vdatalink.ApiConfig.api_key = 'YOUR_KEY' "
            "or set the VDATALINK_API_KEY environment variable."
        )

    url = f"{ApiConfig.base_url()}{path}"
    headers = {"X-Api-Key": ApiConfig.api_key}

    try:
        response = requests.request(
            method=method,
            url=url,
            params=params,
            json=data,
            headers=headers,
            timeout=ApiConfig.timeout,
            verify=ApiConfig.verify_ssl,
        )
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            f"Could not connect to the Data Exchange server at {ApiConfig.api_base}. "
            "Make sure the server is running: cd server && python main.py"
        )
    except requests.exceptions.Timeout:
        raise ConnectionError(f"Request timed out after {ApiConfig.timeout}s")

    # Handle error responses
    if response.status_code == 401:
        raise AuthenticationError("Invalid API key. Please check your credentials.")
    elif response.status_code == 403:
        detail = response.json().get("detail", "Access forbidden")
        raise ForbiddenError(detail)
    elif response.status_code == 404:
        detail = response.json().get("detail", "Resource not found")
        raise NotFoundError(detail)
    elif response.status_code == 429:
        detail = response.json().get("detail", "Quota exceeded")
        raise QuotaExceededError(detail)
    elif response.status_code >= 400:
        raise Exception(f"API Error ({response.status_code}): {response.text}")

    return response.json()
