"""
Authentication & Authorization middleware.
Validates API keys and enforces usage quotas.
"""
from fastapi import Header, HTTPException, Depends
from database import get_connection
from datetime import datetime


async def verify_api_key(x_api_key: str = Header(..., alias="X-Api-Key")):
    """
    Dependency that validates the API key from request headers.
    Returns the user row if valid.
    """
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE api_key = ?", (x_api_key,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        raise HTTPException(status_code=401, detail="Invalid API key")

    # Check quota
    if user["calls_today"] >= user["daily_quota"]:
        conn.close()
        raise HTTPException(
            status_code=429,
            detail=f"Daily quota exceeded ({user['daily_quota']} calls/day). Upgrade to premium for higher limits."
        )

    # Increment usage counter
    cursor.execute(
        "UPDATE users SET calls_today = calls_today + 1 WHERE api_key = ?",
        (x_api_key,)
    )
    conn.commit()
    conn.close()

    return dict(user)


def log_usage(api_key: str, endpoint: str, dataset_code: str = None, status: int = 200):
    """Log an API call for analytics."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO usage_logs (api_key, endpoint, dataset_code, response_status) VALUES (?, ?, ?, ?)",
        (api_key, endpoint, dataset_code, status)
    )
    conn.commit()
    conn.close()
