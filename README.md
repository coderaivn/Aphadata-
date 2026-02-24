# VDataLink - VN Financial Data Exchange

## Thư viện Python Client cho Sàn Giao Dịch Dữ Liệu Tài Chính

Thư viện này được thiết kế giống với **Nasdaq Data Link** (trước đây là Quandl), cho phép truy cập dữ liệu tài chính thông qua Python API đơn giản.

---

## 🏗️ Kiến trúc

```
Data_API_2/
├── server/                     # FastAPI Backend Server
│   ├── main.py                 # API endpoints (REST API)
│   ├── database.py             # SQLite database (users, datasets, logs)
│   ├── data_service.py         # Mock data generation engine
│   └── auth.py                 # API key authentication & quotas
│
├── client/                     # Python Client Library
│   ├── vdatalink/
│   │   ├── __init__.py         # Package init (vdatalink.get, etc.)
│   │   ├── config.py           # ApiConfig (API key, server URL)
│   │   ├── connection.py       # HTTP layer + error handling
│   │   ├── api.py              # Core functions: get(), get_table()
│   │   ├── database.py         # Database model class
│   │   └── dataset.py          # Dataset model class
│   └── setup.py                # pip install configuration
│
└── demo.py                     # Full demo script
```

---

## 🚀 Quick Start

### 1. Start the Server

```bash
cd server
pip install -r requirements.txt
python main.py
```

Server runs at `http://localhost:8000`. API docs at `http://localhost:8000/docs`.

### Máy của người khác (Colab/Jupyter/Laptop khác)
Người dùng **không cần tải code Server** về. Chỉ cần chạy 1 lệnh để truy cập vào hệ thống (giống `nasdaqdatalink`):

```bash
# Cài đặt nguyên thư mục 'client' từ Github của bạn
pip install git+https://github.com/TÊN_GITHUB_CỦA_BẠN/TÊN_REPO.git#subdirectory=client
```

### 3. Sử dụng Thư viện bên Phía Client
```python
import vdatalink

# Cấu hình IP máy chủ của bạn (VD: dùng ngrok.io hoặc IP LAN)
vdatalink.ApiConfig.api_base = "http://địa-chỉ-máy-chủ-của-bạn:8000"
vdatalink.ApiConfig.api_key = "api_key_bạn_cấp_cho_khách"

# Lấy dữ liệu...
df = vdatalink.get("MARKET/AAPL")
print(df.head())
#              Open    High     Low   Close    Volume  Adj_Close
# Date
# 2024-01-02  185.2  186.1  184.5  185.8  25000000     185.4
# ...

# Get sentiment data
sentiment = vdatalink.get("SENTIMENT/AAPL", rows=30)

# Get macro data
gdp = vdatalink.get("MACRO/GDP_US")

# Get crypto data
btc = vdatalink.get("CRYPTO/BTC", start_date="2025-01-01")
```

---

## 📖 So sánh với Nasdaq Data Link

| Nasdaq Data Link                                    | VDataLink (Thư viện của chúng ta)                  |
| --------------------------------------------------- | -------------------------------------------------- |
| `import nasdaqdatalink`                              | `import vdatalink`                                  |
| `nasdaqdatalink.ApiConfig.api_key = "KEY"`           | `vdatalink.ApiConfig.api_key = "KEY"`               |
| `nasdaqdatalink.get("WIKI/AAPL")`                    | `vdatalink.get("MARKET/AAPL")`                      |
| `nasdaqdatalink.get("WIKI/AAPL", rows=5)`            | `vdatalink.get("MARKET/AAPL", rows=5)`              |
| `nasdaqdatalink.get("WIKI/AAPL", start_date="...")`  | `vdatalink.get("MARKET/AAPL", start_date="...")`    |
| `nasdaqdatalink.Database.list()`                      | `vdatalink.Database.list()`                          |
| `nasdaqdatalink.Dataset("WIKI/AAPL")`                | `vdatalink.Dataset("MARKET/AAPL")`                  |

---

## 📊 Available Databases

| Code       | Name                      | Type    | Datasets |
| ---------- | ------------------------- | ------- | -------- |
| MARKET     | Market Data               | Free    | 5        |
| SENTIMENT  | Sentiment Analysis        | Premium | 4        |
| MACRO      | Macroeconomic Indicators  | Free    | 3        |
| CRYPTO     | Cryptocurrency Data       | Free    | 3        |
| ALT        | Alternative Data          | Premium | 2        |

---

## 🔑 API Endpoints

| Method | Endpoint                                    | Description            |
| ------ | ------------------------------------------- | ---------------------- |
| POST   | `/api/v3/auth/register?email=...`           | Register & get API key |
| GET    | `/api/v3/databases`                         | List all databases     |
| GET    | `/api/v3/databases/{code}`                  | Database details       |
| GET    | `/api/v3/datasets/{db}/{ds}`                | **Get dataset data**   |
| GET    | `/api/v3/datasets/{db}/{ds}/metadata`       | Dataset metadata       |
| GET    | `/api/v3/datasets?query=...`                | Search datasets        |
| GET    | `/api/v3/account`                           | Account info / quota   |

---

## 📝 Note

Đây là **đề án nghiên cứu** (thesis project), không phải sản phẩm thương mại:
- Dữ liệu được tạo bằng **mock data** (Geometric Brownian Motion cho giá cổ phiếu)
- Database sử dụng **SQLite** (không cần cài đặt phức tạp)
- Auth sử dụng **API Key đơn giản** (không OAuth2)
- Server chạy **localhost** (không deploy cloud)

Mục tiêu: minh họa kiến trúc và luồng hoạt động của một sàn giao dịch dữ liệu tài chính.
