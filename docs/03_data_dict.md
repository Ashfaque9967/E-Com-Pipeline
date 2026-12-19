# Data Dictionary — Bronze Layer

| Table | Primary / Business Key | Key Columns | Known Raw Anomalies |
| :--- | :--- | :--- | :--- |
| `customers` | `customer_id` | `full_name`, `email`, `city`, `signup_date` | Null emails, lowercase city casing |
| `products` | `product_id` | `product_name`, `category`, `unit_price_inr` | Synthetic baseline (clean reference) |
| `orders` | `order_id` | `customer_id`, `product_id`, `quantity`, `order_timestamp`, `order_status` | Duplicate rows, mixed/null status, orphan `customer_id` |
| `payments` | `payment_id` | `order_id`, `payment_method`, `amount_inr`, `payment_status` | Duplicate rows, mixed-case status/method |

## Silver Layer — Cleaned Parquet (`data/silver/*.parquet`)

| Table / File | Primary / Business Key | Key Columns & Transformations | Notes / Controls |
| :--- | :--- | :--- | :--- |
| `customers.parquet` | `customer_id` | `full_name` (trimmed), `email` (lowercased, `unknown@missing.local` fill), `city` (title-cased), `signup_date` (date) | Deduplicated on `customer_id`; 0 nulls left |
| `products.parquet` | `product_id` | `product_name`, `category` (title-cased), `unit_price_inr` (`Int64`) | Deduplicated on `product_id`; 0 nulls left |
| `orders.parquet` | `order_id` | `customer_id`, `product_id`, `quantity` (`Int64`), `order_timestamp` (datetime), `order_status` (raw, kept), `order_status_clean` (uppercase/trimmed/`UNKNOWN`) | Deduplicated (`keep="last"` by `order_timestamp` in incremental); orphan `customer_id` rows excluded (post-Day 1: `2,990` rows; `3,137` after Day 2 incremental). Raw `order_status` nulls explain remaining null count |
| `payments.parquet` | `payment_id` | `order_id`, `payment_method` (uppercase), `amount_inr` (`Int64`), `payment_status` (uppercase) | Deduplicated on `payment_id`; `3,000` rows on Day 1 (updated after Day 2 incremental), 0 nulls |
| `quarantine/orders_orphan_customers.parquet` | `order_id` | Same schema as deduplicated `orders` | Dead-letter table for referential integrity failures (Day 1: `10` rows with `CUST-99999`; refreshed cumulatively in Day 2) |

## Gold Layer — Star Schema (`data/gold/ecommerce.duckdb`)

| Table | Type | Grain / Primary Key | Foreign Keys | Key Columns |
| :--- | :--- | :--- | :--- | :--- |
| `dim_customers` | Dimension | 1 row per customer (`customer_id`) | — | `full_name`, `email`, `city`, `signup_date` |
| `dim_products` | Dimension | 1 row per product (`product_id`) | — | `product_name`, `category`, `unit_price_inr` |
| `dim_date` | Dimension | 1 row per calendar day (`date_key`, `YYYYMMDD`) | — | `date_day`, `year`, `month`, `month_name`, `day`, `day_of_week`, `is_weekend` |
| `fact_orders` | Fact | 1 row per order (`order_id`) | `customer_id`, `product_id`, `order_date_key` | `order_timestamp`, `order_status`, `quantity`, `unit_price_inr`, `gross_amount_inr`, `total_paid_inr`, `payment_attempts`, `is_paid_success`, `payment_methods` |

## Latest Pipeline Run Snapshot (DQ & KPIs)
- **DQ Gates:** `fact_orders_not_empty`, `fact_orders_unique_pk`, `non_negative_gross_amount`, `no_orphan_customers` — all **PASSED**.
- **Total Orders (Gold):** `2,990` (10 orphan `CUST-99999` rows quarantined in Silver).
- **Paid Gross Revenue:** `₹41,015,211` | **Avg Paid Order:** `₹15,878.90` | **Payment Success Rate:** `86.39%`.
- **Top Cities by Paid Revenue:** Mumbai (`₹9,466,333`), Bengaluru (`₹6,835,973`), Delhi (`₹6,545,978`).

## Latest Pipeline Run Snapshot (Post-Incremental / Module 4)
- **Idempotency Gate:** **PASSED** — `(3137, 42622058) == (3137, 42622058)` across double run.
- **Gold `fact_orders` Rows:** `3,137` (up from `2,990` after Day 2 delta batch, updates, retries, and orphan quarantine).
- **Paid Gross Revenue:** `₹42,622,058`.