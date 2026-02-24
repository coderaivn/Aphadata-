# VDataLink - Python Client Library

Thư viện Python để truy cập dữ liệu tài chính từ VN Financial Data Exchange.

Thiết kế tương tự **Nasdaq Data Link** (Quandl).

## Cài đặt

```bash
pip install git+https://github.com/YOUR_USERNAME/Data_API_2.git#subdirectory=client
```

## Sử dụng nhanh

```python
import vdatalink

# Cấu hình
vdatalink.ApiConfig.api_key = "your_api_key"
vdatalink.ApiConfig.api_base = "http://your-server:8000"

# Lấy dữ liệu giá cổ phiếu (trả về pandas DataFrame)
df = vdatalink.get("MARKET/AAPL")
print(df.head())

# Lấy dữ liệu phân tích cảm xúc
sentiment = vdatalink.get("SENTIMENT/AAPL", rows=30)

# Xem danh sách databases
dbs = vdatalink.Database.list()
for db in dbs:
    print(f"{db.code}: {db.name}")

# Tìm kiếm datasets
results = vdatalink.Dataset.search("Bitcoin")

# Xuất ra file CSV
vdatalink.export_table("MARKET/AAPL", "aapl_data.csv", rows=100)
```

## Yêu cầu

- Python >= 3.8
- requests >= 2.28.0
- pandas >= 1.5.0
