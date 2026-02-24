"""
Configuration module for VDataLink.
Mirrors nasdaqdatalink.ApiConfig.
"""
import os


class ApiConfig:
    """
    Global configuration for the VDataLink client.

    Usage:
        vdatalink.ApiConfig.api_key = "your_api_key"
        vdatalink.ApiConfig.api_base = "http://localhost:8000"
    """

    # API key - can also be set via VDATALINK_API_KEY env variable
    api_key: str = os.environ.get("VDATALINK_API_KEY", "")

    # Base URL of the Data Exchange server
    api_base: str = os.environ.get("VDATALINK_API_BASE", "http://localhost:8000")

    # API version prefix
    api_version: str = "v3"

    # Default return format
    default_format: str = "json"

    # Request timeout in seconds
    timeout: int = 30

    # Whether to verify SSL certificates
    verify_ssl: bool = True

    @classmethod
    def base_url(cls) -> str:
        """Get the full API base URL including version."""
        return f"{cls.api_base}/api/{cls.api_version}"

    @classmethod
    def read_key(cls, filepath: str = None):
        """
        Read API key from a file (like ~/.vdatalink/apikey).

        Args:
            filepath: Path to file containing the API key.
                      Defaults to ~/.vdatalink/apikey
        """
        if filepath is None:
            filepath = os.path.join(os.path.expanduser("~"), ".vdatalink", "apikey")

        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                cls.api_key = f.read().strip()
            return True
        return False

    @classmethod
    def save_key(cls, filepath: str = None):
        """Save current API key to file for future use."""
        if filepath is None:
            folder = os.path.join(os.path.expanduser("~"), ".vdatalink")
            os.makedirs(folder, exist_ok=True)
            filepath = os.path.join(folder, "apikey")

        with open(filepath, "w") as f:
            f.write(cls.api_key)
