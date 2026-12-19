# E-commerce Data Engineering Pipeline — Architecture Document

## 1. Objective
Build an end-to-end, reproducible local data pipeline following the **Medallion Architecture** to transform raw Indian e-commerce transactional data into analytics-ready insights.

## 2. Tech Stack
- **Language:** Python 3.x
- **Storage Formats:** CSV/JSON (Bronze), Apache Parquet (Silver/Gold)
- **Analytical Engine:** DuckDB (OLAP embedded database)
- **Transformation:** Python + SQL
- **Version Control:** Git / GitHub

## 3. Data Flow (Medallion Architecture)
1. **Source / Ingestion:** Simulated Indian e-commerce data (`customers`, `products`, `orders`, `payments`) generated with realistic anomalies (duplicates, nulls, inconsistent casing).
2. **Bronze Layer (`data/bronze/`):** Immutable raw files stored as-is for auditability and reprocessing.
3. **Silver Layer (`data/silver/`):** Deduplicated, type-cast, validated data saved in columnar Parquet format.
4. **Gold Layer (`data/gold/`):** Star Schema modeled in DuckDB (`fact_orders`, `dim_customers`, `dim_products`, `dim_date`) optimized for BI dashboards.

## 4. Incremental Processing & Idempotency (Module 4)
- **Multi-Partition Ingestion:** Reads all `data/bronze/ingestion_date=*` partitions (`orders.csv`, `payments.csv`).
- **Upsert / Latest-State Deduplication:** Sorts `orders` by `order_timestamp` and deduplicates on `order_id` (`keep="last"`) so status updates overwrite older states cleanly.
- **Cumulative Quarantine:** Re-evaluates referential integrity against `customers.parquet` and writes orphan records to `data/silver/quarantine/orders_orphan_customers.parquet`.
- **Idempotency Verification:** Re-running Silver merge + Gold `fact_orders` refresh twice with the same inputs produces identical row count and paid gross revenue (`3137`, `₹42,622,058`).

## 5. Automated Testing & Batch Execution (Module 5)
- **Contract & DQ Suite (`notebooks/05_pipeline_tests.ipynb`):** Validates Bronze partition count, Silver PK uniqueness, quarantine integrity, and Gold FK/non-null/metric constraints.
- **Batch Runner & Audit Manifest (`notebooks/05_run_pipeline.ipynb`):** Executes `03_silver_to_gold.ipynb`, `04_incremental_simulation.ipynb`, and `05_pipeline_tests.ipynb` via `nbconvert --execute --inplace` and writes `data/gold/pipeline_run_log.json`.