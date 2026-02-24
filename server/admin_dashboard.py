"""
Admin Dashboard - San Giao Dich Du Lieu Tai Chinh
=================================================
Giao dien quan tri cho Admin quan ly toan bo he thong.

Chay:  streamlit run admin_dashboard.py
"""

import streamlit as st
import pandas as pd
import sqlite3
import os
import uuid
from datetime import datetime

# ── Database Connection ─────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "data_exchange.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_df(sql, params=None):
    """Run a SQL query and return a pandas DataFrame."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


def execute_sql(sql, params=None):
    """Execute a write SQL statement."""
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(sql, params or ())
    conn.commit()
    conn.close()


# ── Page Config ─────────────────────────────────────────────
st.set_page_config(
    page_title="VN Data Exchange - Admin",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #e0e0e0;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 16px;
        backdrop-filter: blur(10px);
    }
    div[data-testid="stMetric"] label {
        color: #a0aec0 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #63b3ed !important;
        font-weight: 700;
    }

    /* Headers */
    h1, h2, h3 {
        color: #e2e8f0 !important;
    }

    /* DataFrames */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255,255,255,0.05);
        border-radius: 8px 8px 0 0;
        color: #a0aec0;
        padding: 8px 20px;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(99, 179, 237, 0.2) !important;
        color: #63b3ed !important;
        border-bottom: 2px solid #63b3ed;
    }

    /* Success/Info boxes */
    .stSuccess, .stInfo {
        border-radius: 8px;
    }

    /* Section divider styling */
    .section-header {
        background: linear-gradient(90deg, rgba(99,179,237,0.2), transparent);
        padding: 8px 16px;
        border-left: 3px solid #63b3ed;
        border-radius: 0 8px 8px 0;
        margin: 16px 0;
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar Navigation ─────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 VN Data Exchange")
    st.markdown("**Admin Dashboard**")
    st.markdown("---")

    page = st.radio(
        "Menu",
        [
            "🏠 Tong Quan",
            "👥 Quan Ly Nguoi Dung",
            "📦 Quan Ly Du Lieu",
            "📈 Thong Ke Truy Cap",
            "🔑 Cap API Key",
        ],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown(
        "<small style='color:#718096'>VN Financial Data Exchange v1.0<br>"
        f"Admin Panel - {datetime.now().strftime('%d/%m/%Y')}</small>",
        unsafe_allow_html=True,
    )


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE: TONG QUAN (Overview)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if page == "🏠 Tong Quan":
    st.title("🏠 Tong Quan He Thong")
    st.markdown("Trang tong hop cac chi so hoat dong cua San Giao Dich Du Lieu.")

    # ── KPI Metrics ─────────────────────────────────────────
    users_df = query_df("SELECT * FROM users")
    datasets_df = query_df("SELECT * FROM datasets")
    databases_df = query_df("SELECT * FROM databases")
    logs_df = query_df("SELECT * FROM usage_logs")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Tong Nguoi Dung", len(users_df))
    with col2:
        st.metric("Tong Datasets", len(datasets_df))
    with col3:
        st.metric("Tong Databases", len(databases_df))
    with col4:
        st.metric("Tong API Calls", len(logs_df))

    st.markdown("---")

    # ── Row 2: User tier breakdown + Dataset breakdown ──────
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="section-header"><b>Phan Bo Nguoi Dung Theo Cap Do (Tier)</b></div>', unsafe_allow_html=True)
        if not users_df.empty:
            tier_counts = users_df["tier"].value_counts().reset_index()
            tier_counts.columns = ["Tier", "So Luong"]
            st.bar_chart(tier_counts.set_index("Tier"))
        else:
            st.info("Chua co nguoi dung nao.")

    with col_right:
        st.markdown('<div class="section-header"><b>So Luong Dataset Theo Database</b></div>', unsafe_allow_html=True)
        if not datasets_df.empty:
            ds_counts = datasets_df["database_code"].value_counts().reset_index()
            ds_counts.columns = ["Database", "So Dataset"]
            st.bar_chart(ds_counts.set_index("Database"))
        else:
            st.info("Chua co dataset nao.")

    st.markdown("---")

    # ── Row 3: Recent logs ──────────────────────────────────
    st.markdown('<div class="section-header"><b>Lich Su Truy Cap Gan Day</b></div>', unsafe_allow_html=True)
    if not logs_df.empty:
        recent = logs_df.sort_values("id", ascending=False).head(15)
        # Merge with user email
        display_cols = ["id", "api_key", "endpoint", "dataset_code", "timestamp", "response_status"]
        available = [c for c in display_cols if c in recent.columns]
        st.dataframe(recent[available], use_container_width=True, hide_index=True)
    else:
        st.info("Chua co log truy cap nao. Hay chay demo.py de tao du lieu mau.")

    # ── Row 4: Quota usage ──────────────────────────────────
    st.markdown('<div class="section-header"><b>Trang Thai Quota Nguoi Dung</b></div>', unsafe_allow_html=True)
    if not users_df.empty:
        quota_df = users_df[["email", "tier", "daily_quota", "calls_today"]].copy()
        quota_df["con_lai"] = quota_df["daily_quota"] - quota_df["calls_today"]
        quota_df["% Su Dung"] = (quota_df["calls_today"] / quota_df["daily_quota"] * 100).round(1)
        quota_df.columns = ["Email", "Tier", "Quota/Ngay", "Da Dung", "Con Lai", "% Su Dung"]
        st.dataframe(quota_df, use_container_width=True, hide_index=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE: QUAN LY NGUOI DUNG (User Management)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "👥 Quan Ly Nguoi Dung":
    st.title("👥 Quan Ly Nguoi Dung")

    tab1, tab2, tab3 = st.tabs(["📋 Danh Sach", "➕ Them Moi", "⚙️ Chinh Sua"])

    with tab1:
        st.markdown('<div class="section-header"><b>Tat Ca Nguoi Dung</b></div>', unsafe_allow_html=True)
        users_df = query_df("SELECT id, email, api_key, tier, daily_quota, calls_today, created_at FROM users")
        if not users_df.empty:
            users_df.columns = ["ID", "Email", "API Key", "Tier", "Quota/Ngay", "Da Dung Hom Nay", "Ngay Tao"]
            st.dataframe(users_df, use_container_width=True, hide_index=True)

            # Summary
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Free Users", len(users_df[users_df["Tier"] == "free"]))
            with col2:
                st.metric("Premium Users", len(users_df[users_df["Tier"] == "premium"]))
            with col3:
                total_calls = users_df["Da Dung Hom Nay"].sum()
                st.metric("Tong Calls Hom Nay", int(total_calls))
        else:
            st.info("Chua co nguoi dung nao.")

    with tab2:
        st.markdown('<div class="section-header"><b>Dang Ky Nguoi Dung Moi</b></div>', unsafe_allow_html=True)
        with st.form("add_user_form"):
            email = st.text_input("Email", placeholder="user@example.com")
            tier = st.selectbox("Cap Do", ["free", "premium"])
            quota = st.number_input("Quota/Ngay", min_value=10, max_value=10000, value=50 if tier == "free" else 1000)

            submitted = st.form_submit_button("Tao Nguoi Dung", type="primary")
            if submitted and email:
                api_key = "vdl_" + uuid.uuid4().hex[:24]
                try:
                    execute_sql(
                        "INSERT INTO users (email, api_key, tier, daily_quota) VALUES (?, ?, ?, ?)",
                        (email, api_key, tier, quota)
                    )
                    st.success(f"Da tao thanh cong! API Key: `{api_key}`")
                except sqlite3.IntegrityError:
                    st.error("Email nay da ton tai trong he thong.")

    with tab3:
        st.markdown('<div class="section-header"><b>Nang Cap / Ha Cap Nguoi Dung</b></div>', unsafe_allow_html=True)
        users_df = query_df("SELECT id, email, tier, daily_quota FROM users")
        if not users_df.empty:
            selected_email = st.selectbox("Chon Nguoi Dung", users_df["email"].tolist())
            current = users_df[users_df["email"] == selected_email].iloc[0]

            col1, col2 = st.columns(2)
            with col1:
                new_tier = st.selectbox("Tier Moi", ["free", "premium"], index=0 if current["tier"] == "free" else 1)
            with col2:
                new_quota = st.number_input("Quota Moi", min_value=10, max_value=10000, value=int(current["daily_quota"]))

            if st.button("Cap Nhat", type="primary"):
                execute_sql(
                    "UPDATE users SET tier = ?, daily_quota = ? WHERE email = ?",
                    (new_tier, new_quota, selected_email)
                )
                st.success(f"Da cap nhat `{selected_email}`: Tier={new_tier}, Quota={new_quota}")
                st.rerun()

        # Reset quota button
        st.markdown("---")
        st.markdown('<div class="section-header"><b>Reset Quota</b></div>', unsafe_allow_html=True)
        if st.button("Reset Tat Ca Quota Ve 0 (Mo Phong Ngay Moi)", type="secondary"):
            execute_sql("UPDATE users SET calls_today = 0")
            st.success("Da reset tat ca quota thanh cong!")
            st.rerun()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE: QUAN LY DU LIEU (Data Catalog Management)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "📦 Quan Ly Du Lieu":
    st.title("📦 Quan Ly Kho Du Lieu (Data Catalog)")

    tab1, tab2, tab3 = st.tabs(["📂 Databases", "📊 Datasets", "➕ Them Dataset Moi"])

    with tab1:
        st.markdown('<div class="section-header"><b>Danh Sach Databases</b></div>', unsafe_allow_html=True)
        dbs = query_df("SELECT * FROM databases")
        if not dbs.empty:
            dbs_display = dbs.copy()
            dbs_display["premium"] = dbs_display["premium"].apply(lambda x: "PREMIUM" if x else "FREE")
            dbs_display.columns = ["ID", "Code", "Ten", "Mo Ta", "So Dataset", "Loai"]
            st.dataframe(dbs_display, use_container_width=True, hide_index=True)
        else:
            st.info("Chua co database nao.")

    with tab2:
        st.markdown('<div class="section-header"><b>Danh Sach Datasets</b></div>', unsafe_allow_html=True)
        # Filter by database
        dbs = query_df("SELECT code FROM databases")
        db_filter = st.selectbox("Loc theo Database", ["Tat Ca"] + dbs["code"].tolist())

        if db_filter == "Tat Ca":
            ds = query_df("SELECT * FROM datasets")
        else:
            ds = query_df("SELECT * FROM datasets WHERE database_code = ?", (db_filter,))

        if not ds.empty:
            ds_display = ds[["database_code", "dataset_code", "name", "frequency", "premium",
                            "newest_available_date", "oldest_available_date"]].copy()
            ds_display["premium"] = ds_display["premium"].apply(lambda x: "PREMIUM" if x else "FREE")
            ds_display["full_code"] = ds_display["database_code"] + "/" + ds_display["dataset_code"]
            ds_display = ds_display[["full_code", "name", "frequency", "premium",
                                     "newest_available_date", "oldest_available_date"]]
            ds_display.columns = ["Ma Dataset", "Ten", "Tan Suat", "Loai", "Du Lieu Moi Nhat", "Du Lieu Cu Nhat"]
            st.dataframe(ds_display, use_container_width=True, hide_index=True)

            st.info(f"Tong cong: {len(ds_display)} datasets")
        else:
            st.info("Khong co dataset nao.")

    with tab3:
        st.markdown('<div class="section-header"><b>Them Dataset Moi Vao Kho</b></div>', unsafe_allow_html=True)
        with st.form("add_dataset_form"):
            dbs = query_df("SELECT code, name FROM databases")
            db_code = st.selectbox("Chon Database", dbs["code"].tolist())

            col1, col2 = st.columns(2)
            with col1:
                ds_code = st.text_input("Ma Dataset", placeholder="VD: VNINDEX")
                ds_name = st.text_input("Ten Dataset", placeholder="VD: VN-Index Daily Data")
            with col2:
                ds_freq = st.selectbox("Tan Suat", ["daily", "weekly", "monthly", "quarterly"])
                ds_premium = st.checkbox("Premium Dataset")

            ds_desc = st.text_area("Mo Ta", placeholder="Mo ta ngan gon ve bo du lieu nay...")
            ds_cols = st.text_input("Cac Cot Du Lieu", placeholder="Date,Open,High,Low,Close,Volume")

            submitted = st.form_submit_button("Them Dataset", type="primary")
            if submitted and ds_code and ds_name:
                try:
                    execute_sql(
                        """INSERT INTO datasets
                           (database_code, dataset_code, name, description, frequency,
                            column_names, data_type, premium)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (db_code, ds_code.upper(), ds_name, ds_desc, ds_freq,
                         ds_cols, "time_series", ds_premium)
                    )
                    # Update dataset count
                    execute_sql(
                        "UPDATE databases SET datasets_count = datasets_count + 1 WHERE code = ?",
                        (db_code,)
                    )
                    st.success(f"Da them dataset `{db_code}/{ds_code.upper()}` thanh cong!")
                except sqlite3.IntegrityError:
                    st.error(f"Dataset `{db_code}/{ds_code.upper()}` da ton tai!")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE: THONG KE TRUY CAP (Usage Analytics)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "📈 Thong Ke Truy Cap":
    st.title("📈 Thong Ke Truy Cap API")

    logs_df = query_df("""
        SELECT ul.*, u.email
        FROM usage_logs ul
        LEFT JOIN users u ON ul.api_key = u.api_key
        ORDER BY ul.id DESC
    """)

    if logs_df.empty:
        st.info("Chua co log nao. Hay chay `demo.py` hoac goi API de tao logs.")
    else:
        # ── KPI Row ─────────────────────────────────────────
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Tong So Luot Goi", len(logs_df))
        with col2:
            unique_users = logs_df["api_key"].nunique()
            st.metric("So Nguoi Dung Truy Cap", unique_users)
        with col3:
            unique_datasets = logs_df["dataset_code"].dropna().nunique()
            st.metric("So Dataset Duoc Truy Cap", unique_datasets)
        with col4:
            success_rate = (logs_df["response_status"] == 200).mean() * 100
            st.metric("Ti Le Thanh Cong", f"{success_rate:.0f}%")

        st.markdown("---")

        # ── Charts ──────────────────────────────────────────
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown('<div class="section-header"><b>Top Nguoi Dung (Nhieu Request Nhat)</b></div>', unsafe_allow_html=True)
            top_users = logs_df.groupby("email").size().reset_index(name="So Luot Goi")
            top_users = top_users.sort_values("So Luot Goi", ascending=False).head(10)
            st.bar_chart(top_users.set_index("email"))

        with col_right:
            st.markdown('<div class="section-header"><b>Top Datasets (Duoc Yeu Cau Nhieu Nhat)</b></div>', unsafe_allow_html=True)
            ds_logs = logs_df[logs_df["dataset_code"].notna()]
            if not ds_logs.empty:
                top_ds = ds_logs.groupby("dataset_code").size().reset_index(name="So Luot")
                top_ds = top_ds.sort_values("So Luot", ascending=False).head(10)
                st.bar_chart(top_ds.set_index("dataset_code"))
            else:
                st.info("Chua co du lieu.")

        st.markdown("---")

        # ── Top Endpoints ───────────────────────────────────
        st.markdown('<div class="section-header"><b>Top Endpoints</b></div>', unsafe_allow_html=True)
        top_endpoints = logs_df.groupby("endpoint").size().reset_index(name="So Luot")
        top_endpoints = top_endpoints.sort_values("So Luot", ascending=False)
        st.bar_chart(top_endpoints.set_index("endpoint"))

        st.markdown("---")

        # ── Full Logs Table ─────────────────────────────────
        st.markdown('<div class="section-header"><b>Chi Tiet Log Truy Cap</b></div>', unsafe_allow_html=True)

        # Filters
        col1, col2 = st.columns(2)
        with col1:
            email_filter = st.selectbox(
                "Loc theo Nguoi Dung",
                ["Tat Ca"] + logs_df["email"].dropna().unique().tolist()
            )
        with col2:
            status_filter = st.selectbox(
                "Loc theo Status",
                ["Tat Ca", "200 (OK)", "401 (Unauthorized)", "403 (Forbidden)", "429 (Quota)"]
            )

        filtered = logs_df.copy()
        if email_filter != "Tat Ca":
            filtered = filtered[filtered["email"] == email_filter]
        if status_filter != "Tat Ca":
            status_code = int(status_filter.split(" ")[0])
            filtered = filtered[filtered["response_status"] == status_code]

        display_logs = filtered[["id", "email", "endpoint", "dataset_code", "timestamp", "response_status"]].copy()
        display_logs.columns = ["ID", "Email", "Endpoint", "Dataset", "Thoi Gian", "Status"]
        st.dataframe(display_logs.head(100), use_container_width=True, hide_index=True)
        st.caption(f"Hien thi {min(100, len(display_logs))}/{len(display_logs)} ban ghi")


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  PAGE: CAP API KEY (Quick Key Generator)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
elif page == "🔑 Cap API Key":
    st.title("🔑 Cong Cu Cap API Key Nhanh")
    st.markdown("Noi admin tao API key cho khach hang su dung thu vien `vdatalink`.")

    st.markdown("---")

    # ── Quick Generate ──────────────────────────────────────
    st.markdown('<div class="section-header"><b>Tao API Key Nhanh</b></div>', unsafe_allow_html=True)

    with st.form("quick_key"):
        col1, col2 = st.columns(2)
        with col1:
            email = st.text_input("Email Khach Hang", placeholder="customer@company.com")
        with col2:
            tier = st.selectbox("Cap Do Truy Cap", ["free", "premium"])

        submitted = st.form_submit_button("Tao API Key", type="primary", use_container_width=True)

    if submitted and email:
        api_key = "vdl_" + uuid.uuid4().hex[:24]
        quota = 50 if tier == "free" else 1000
        try:
            execute_sql(
                "INSERT INTO users (email, api_key, tier, daily_quota) VALUES (?, ?, ?, ?)",
                (email, api_key, tier, quota)
            )
            st.success("Tao API Key thanh cong!")

            # Show the generated key prominently
            st.markdown("---")
            st.markdown(f"""
            **Thong tin API Key da tao:**

            | Thong Tin | Gia Tri |
            |-----------|---------|
            | Email | `{email}` |
            | API Key | `{api_key}` |
            | Tier | {tier.upper()} |
            | Quota/Ngay | {quota} calls |
            """)

            st.markdown("---")
            st.markdown("**Huong dan gui cho khach hang:**")
            st.code(f"""
# Cai dat thu vien
pip install git+https://github.com/YOUR_GITHUB/vdatalink.git#subdirectory=client

# Su dung trong Python
import vdatalink

vdatalink.ApiConfig.api_key = "{api_key}"
vdatalink.ApiConfig.api_base = "http://SERVER_IP:8000"

# Lay du lieu
df = vdatalink.get("MARKET/AAPL")
print(df.head())
            """, language="python")

        except sqlite3.IntegrityError:
            # Email exists, show existing key
            existing = query_df("SELECT api_key, tier FROM users WHERE email = ?", (email,))
            if not existing.empty:
                st.warning(f"Email da ton tai! API Key hien tai: `{existing.iloc[0]['api_key']}`")

    # ── Existing keys ───────────────────────────────────────
    st.markdown("---")
    st.markdown('<div class="section-header"><b>Tat Ca API Keys Da Cap</b></div>', unsafe_allow_html=True)
    keys_df = query_df("SELECT email, api_key, tier, daily_quota, calls_today, created_at FROM users ORDER BY id DESC")
    if not keys_df.empty:
        keys_df.columns = ["Email", "API Key", "Tier", "Quota/Ngay", "Da Dung", "Ngay Tao"]
        st.dataframe(keys_df, use_container_width=True, hide_index=True)
