# E-commerce Data Engineering Pipeline (Local, 100% Free)

End-to-end **Medallion Architecture** (**Bronze -> Silver -> Gold**) built in Jupyter Notebooks (`.ipynb`) using **Python**, **Pandas/PyArrow**, and **DuckDB**, with automated contract tests, multi-day incremental simulation, audit logging, and a **Streamlit** dashboard.

## Architecture Overview

- **Bronze (`data/bronze/ingestion_date=YYYY-MM-DD/`):** Immutable raw CSVs (`customers`, `products`, `orders`, `payments`) with injected anomalies (duplicates, nulls, casing drift, orphan customer IDs).
- **Silver (`data/silver/*.parquet`):** Deduplicated, standardized Parquet tables plus a dead-letter quarantine table (`data/silver/quarantine/orders_orphan_customers.parquet`).
- **Gold (`data/gold/ecommerce.duckdb`):** Star Schema (`dim_customers`, `dim_products`, `dim_date`, `fact_orders`) with fan-out-safe payment rollups, SQL DQ gates, and run audit log (`data/gold/pipeline_run_log.json`).
- **Dashboard (`dashboard/app.py`):** Read-only Streamlit app for KPIs, city/category revenue breakdowns, and quarantined orders preview.

## Quickstart

1. Create and activate `venv`, then install dependencies: `pip install -r requirements.txt`
2. Run notebooks in order: `01_generate_data.ipynb` -> `02_bronze_to_silver.ipynb` -> `03_silver_to_gold.ipynb` -> `04_incremental_simulation.ipynb` -> `05_pipeline_tests.ipynb`
3. Optional batch runner: `notebooks/05_run_pipeline.ipynb` (executes `03` -> `04` -> `05` with timeout and writes `data/gold/pipeline_run_log.json`)
4. Launch dashboard: `streamlit run dashboard/app.py`

## Key Engineering Highlights

- **Referential Quarantine:** Invalid `customer_id` rows (`CUST-99999`, `CUST-88888`) are isolated in `quarantine/` instead of silently dropped.
- **Fan-Out Prevention:** Payments are aggregated per `order_id` before joining into `fact_orders`.
- **Incremental & Idempotent:** Multi-partition merge (`keep="last"` by `order_timestamp`) verified via double-run check (`(3137, 42622058) == (3137, 42622058)`).
- **Operational Guardrails:** Separated test and runner notebooks, timeout handling on `nbconvert`, and run manifest logging (`data/gold/pipeline_run_log.json`).

## Documentation

- [Architecture](docs/architecture.md)
- [Environment & Kernel Setup](docs/setup_and_env.md)
- [Data Dictionary & Run Snapshots](docs/data_dict.md)
