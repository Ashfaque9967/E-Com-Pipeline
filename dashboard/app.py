from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="E-commerce Gold Analytics", layout="wide")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "gold" / "ecommerce.duckdb"
QUARANTINE_PATH = PROJECT_ROOT / "data" / "silver" / "quarantine" / "orders_orphan_customers.parquet"

st.title("E-commerce Data Engineering Pipeline — Gold Dashboard")
st.caption("Backed by DuckDB Star Schema (Bronze → Silver → Gold)")

if not DB_PATH.exists():
    st.error(f"DuckDB file not found at: {DB_PATH}")
    st.stop()

con = duckdb.connect(str(DB_PATH), read_only=True)

kpis = con.execute("""
    SELECT
        COUNT(*) AS total_orders,
        COALESCE(SUM(CASE WHEN is_paid_success = 1 THEN gross_amount_inr ELSE 0 END), 0) AS paid_revenue_inr,
        COALESCE(ROUND(AVG(CASE WHEN is_paid_success = 1 THEN gross_amount_inr END), 2), 0) AS avg_paid_order_inr,
        COALESCE(ROUND(100.0 * AVG(is_paid_success), 2), 0) AS success_rate_pct
    FROM fact_orders
""").df().iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Orders", f"{int(kpis['total_orders']):,}")
c2.metric("Paid Gross Revenue", f"₹{float(kpis['paid_revenue_inr']):,.0f}")
c3.metric("Avg Paid Order", f"₹{float(kpis['avg_paid_order_inr']):,.2f}")
c4.metric("Payment Success Rate", f"{float(kpis['success_rate_pct']):.2f}%")

city_df = con.execute("""
    SELECT
        c.city,
        COUNT(*) AS orders_cnt,
        SUM(CASE WHEN f.is_paid_success = 1 THEN f.gross_amount_inr ELSE 0 END) AS paid_revenue_inr
    FROM fact_orders f
    JOIN dim_customers c ON f.customer_id = c.customer_id
    GROUP BY c.city
    ORDER BY paid_revenue_inr DESC
""").df()

cat_df = con.execute("""
    SELECT
        p.category,
        COUNT(*) AS orders_cnt,
        SUM(CASE WHEN f.is_paid_success = 1 THEN f.gross_amount_inr ELSE 0 END) AS paid_revenue_inr
    FROM fact_orders f
    JOIN dim_products p ON f.product_id = p.product_id
    GROUP BY p.category
    ORDER BY paid_revenue_inr DESC
""").df()

col_l, col_r = st.columns(2)
with col_l:
    st.subheader("Paid Revenue by City")
    st.bar_chart(city_df.set_index("city")["paid_revenue_inr"])
    st.dataframe(city_df, use_container_width=True)

with col_r:
    st.subheader("Paid Revenue by Category")
    st.bar_chart(cat_df.set_index("category")["paid_revenue_inr"])
    st.dataframe(cat_df, use_container_width=True)

if QUARANTINE_PATH.exists():
    q_df = pd.read_parquet(QUARANTINE_PATH)
    st.subheader(f"Quarantined Orphan Orders ({len(q_df)} rows)")
    st.dataframe(q_df.head(20), use_container_width=True)

con.close()