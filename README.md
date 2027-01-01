# Databricks Data Analyst Practice

## About This Project

This repository documents my personal learning journey in Databricks and data analytics.

## Objectives

- Practice SQL queries in Databricks
- Explore and validate datasets
- Perform data analysis using joins and aggregations
- Calculate business KPIs and sales metrics
- Prepare queries for analytics dashboards

## Dataset

The practice project uses customer, order, product, and store datasets.

## Skills Practiced

- SQL
- Databricks
- Data exploration and validation
- Data aggregation and joins
- Business reporting and KPI analysis

## Project Structure

The current repository is intentionally flat:

- `customers.csv`, `orders.csv`, `products.csv`, `stores.csv` — practice datasets
- `chapter2_sql_query.sql` — customer segmentation view (VIP / Regular)
- `chapter3_dashboard_sql_query.sql` — dashboard join query
- `tests/test_sql_duckdb.py` — executes both SQL files against the CSVs with DuckDB
- `.github/workflows/` — `security-checks.yml` (gitleaks + SQLFluff) and `sql-tests.yml` (DuckDB)
- `PROJECT_WORKFLOW.md` — dev → stage → prod → master branch workflow

## Testing the SQL locally

No Databricks workspace needed — DuckDB emulates the
`workspace.sales_data` namespace:

```powershell
pip install -r requirements-dev.txt
pytest tests -q
```

## Status

In progress — queries are validated locally with DuckDB and linted with SQLFluff;
Databricks execution and dashboard exercises continue on the `dev` branch.

*This repository is for personal learning and portfolio development.*
