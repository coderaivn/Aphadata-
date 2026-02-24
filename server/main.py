"""
Financial Data Exchange API Server.
Provides endpoints modeled after the Nasdaq Data Link API.

Key endpoints:
  GET /api/v3/databases                    - List all databases
  GET /api/v3/databases/{code}             - Get database metadata
  GET /api/v3/datasets/{db_code}/{ds_code} - Get dataset data (THE MAIN ENDPOINT)
  GET /api/v3/datasets/{db_code}/{ds_code}/metadata - Get dataset metadata only
  POST /api/v3/auth/register               - Register and get API key
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uuid

from database import init_db, get_connection
from data_service import get_data_for_dataset
from auth import verify_api_key, log_usage


# ── Lifespan ────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app):
    # Startup
    init_db()
    yield
    # Shutdown (nothing needed)


# ── Initialize ──────────────────────────────────────────────
app = FastAPI(
    title="VN Financial Data Exchange",
    description="A Nasdaq Data Link-style API for financial data (Thesis Demo)",
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  AUTH ENDPOINTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.post("/api/v3/auth/register")
async def register(email: str):
    """Register a new user and receive an API key."""
    conn = get_connection()
    cursor = conn.cursor()

    # Check if email already exists
    cursor.execute("SELECT api_key FROM users WHERE email = ?", (email,))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return {"message": "Email already registered", "api_key": existing["api_key"]}

    api_key = "vdl_" + uuid.uuid4().hex[:24]
    cursor.execute(
        "INSERT INTO users (email, api_key, tier, daily_quota) VALUES (?, ?, ?, ?)",
        (email, api_key, "free", 50)
    )
    conn.commit()
    conn.close()

    return {
        "message": "Registration successful",
        "api_key": api_key,
        "tier": "free",
        "daily_quota": 50
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DATABASE ENDPOINTS (like Nasdaq's /databases)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.get("/api/v3/databases")
async def list_databases(user=Depends(verify_api_key)):
    """List all available databases."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM databases")
    databases = [dict(row) for row in cursor.fetchall()]
    conn.close()

    log_usage(user["api_key"], "/api/v3/databases")

    return {
        "databases": databases,
        "meta": {"total_count": len(databases)}
    }


@app.get("/api/v3/databases/{database_code}")
async def get_database(database_code: str, user=Depends(verify_api_key)):
    """Get metadata for a specific database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM databases WHERE code = ?", (database_code.upper(),))
    db = cursor.fetchone()

    if not db:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Database '{database_code}' not found")

    # Also get datasets in this database
    cursor.execute("SELECT * FROM datasets WHERE database_code = ?", (database_code.upper(),))
    datasets = [dict(row) for row in cursor.fetchall()]
    conn.close()

    log_usage(user["api_key"], f"/api/v3/databases/{database_code}")

    return {
        "database": dict(db),
        "datasets": datasets,
        "meta": {"datasets_count": len(datasets)}
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  DATASET ENDPOINTS (THE MAIN API - like Nasdaq's /datasets)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.get("/api/v3/datasets/{database_code}/{dataset_code}")
async def get_dataset_data(
    database_code: str,
    dataset_code: str,
    start_date: Optional[str] = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date (YYYY-MM-DD)"),
    rows: Optional[int] = Query(None, description="Number of most recent rows to return"),
    order: Optional[str] = Query("asc", description="Sort order: 'asc' or 'desc'"),
    column_index: Optional[str] = Query(None, description="Comma-separated column indices to return"),
    format: Optional[str] = Query("json", description="Response format: 'json' or 'csv'"),
    user=Depends(verify_api_key),
):
    """
    Get data for a specific dataset.
    This is the MAIN endpoint - equivalent to nasdaqdatalink.get("DB/DS").

    Example: GET /api/v3/datasets/MARKET/AAPL?start_date=2024-01-01&rows=10
    """
    db_code = database_code.upper()
    ds_code = dataset_code.upper()

    # Verify dataset exists
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM datasets WHERE database_code = ? AND dataset_code = ?",
        (db_code, ds_code)
    )
    dataset_meta = cursor.fetchone()
    conn.close()

    if not dataset_meta:
        raise HTTPException(
            status_code=404,
            detail=f"Dataset '{db_code}/{ds_code}' not found. Use GET /api/v3/databases to see available datasets."
        )

    # Check premium access
    if dataset_meta["premium"] and user["tier"] == "free":
        raise HTTPException(
            status_code=403,
            detail="This dataset requires a premium subscription. Upgrade your plan to access."
        )

    # Generate data
    try:
        df = get_data_for_dataset(db_code, ds_code, start_date, end_date, rows)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating data: {str(e)}")

    # Apply ordering
    if order == "desc":
        df = df.iloc[::-1].reset_index(drop=True)

    # Apply column filtering
    if column_index:
        try:
            indices = [int(i) for i in column_index.split(",")]
            cols = [df.columns[i] for i in indices if i < len(df.columns)]
            if cols:
                # Always include Date
                if "Date" not in cols:
                    cols = ["Date"] + cols
                df = df[cols]
        except (ValueError, IndexError):
            pass

    log_usage(user["api_key"], f"/api/v3/datasets/{db_code}/{ds_code}", f"{db_code}/{ds_code}")

    # Return CSV format
    if format == "csv":
        from fastapi.responses import PlainTextResponse
        return PlainTextResponse(
            content=df.to_csv(index=False),
            media_type="text/csv"
        )

    # Return JSON (default)
    dataset_info = dict(dataset_meta)
    dataset_info["column_names"] = dataset_info["column_names"].split(",")

    return {
        "dataset": {
            "database_code": db_code,
            "dataset_code": ds_code,
            "name": dataset_info["name"],
            "description": dataset_info["description"],
            "frequency": dataset_info["frequency"],
            "column_names": dataset_info["column_names"],
            "data": df.values.tolist(),
        },
        "meta": {
            "total_rows": len(df),
            "start_date": df["Date"].iloc[0] if len(df) > 0 else None,
            "end_date": df["Date"].iloc[-1] if len(df) > 0 else None,
        }
    }


@app.get("/api/v3/datasets/{database_code}/{dataset_code}/metadata")
async def get_dataset_metadata(
    database_code: str,
    dataset_code: str,
    user=Depends(verify_api_key),
):
    """Get metadata only (no data) for a dataset."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM datasets WHERE database_code = ? AND dataset_code = ?",
        (database_code.upper(), dataset_code.upper())
    )
    dataset = cursor.fetchone()
    conn.close()

    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    log_usage(user["api_key"], f"/api/v3/datasets/{database_code}/{dataset_code}/metadata")

    result = dict(dataset)
    result["column_names"] = result["column_names"].split(",")
    return {"dataset": result}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  SEARCH ENDPOINT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.get("/api/v3/datasets")
async def search_datasets(
    query: Optional[str] = Query(None, description="Search term"),
    database_code: Optional[str] = Query(None, description="Filter by database"),
    user=Depends(verify_api_key),
):
    """Search for datasets across all databases."""
    conn = get_connection()
    cursor = conn.cursor()

    if query and database_code:
        cursor.execute(
            """SELECT * FROM datasets 
               WHERE database_code = ? AND (name LIKE ? OR description LIKE ?)""",
            (database_code.upper(), f"%{query}%", f"%{query}%")
        )
    elif query:
        cursor.execute(
            "SELECT * FROM datasets WHERE name LIKE ? OR description LIKE ?",
            (f"%{query}%", f"%{query}%")
        )
    elif database_code:
        cursor.execute(
            "SELECT * FROM datasets WHERE database_code = ?",
            (database_code.upper(),)
        )
    else:
        cursor.execute("SELECT * FROM datasets")

    datasets = [dict(row) for row in cursor.fetchall()]
    conn.close()

    log_usage(user["api_key"], "/api/v3/datasets")

    return {
        "datasets": datasets,
        "meta": {"total_count": len(datasets)}
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  USAGE / ACCOUNT ENDPOINTS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.get("/api/v3/account")
async def get_account(user=Depends(verify_api_key)):
    """Get account information and remaining quota."""
    return {
        "account": {
            "email": user["email"],
            "tier": user["tier"],
            "daily_quota": user["daily_quota"],
            "calls_remaining": user["daily_quota"] - user["calls_today"],
        }
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  ROOT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.get("/")
async def root():
    return {
        "name": "VN Financial Data Exchange API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "register": "POST /api/v3/auth/register?email=you@email.com",
            "databases": "GET /api/v3/databases",
            "datasets": "GET /api/v3/datasets/{database_code}/{dataset_code}",
            "search": "GET /api/v3/datasets?query=apple",
            "account": "GET /api/v3/account",
        },
        "note": "Include X-Api-Key header for authenticated endpoints"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
