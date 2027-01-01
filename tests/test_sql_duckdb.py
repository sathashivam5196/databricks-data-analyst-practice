"""Execute the Databricks SQL exercises locally with DuckDB.

The scripts use Databricks three-part names
(``workspace.sales_data.<table>``) and backtick quoting. We recreate that
namespace in an attached in-memory DuckDB database and load the four CSVs, so
the exact SQL files from the repo root are executed (not rewritten).
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = "workspace.sales_data"
TABLES = ("customers", "orders", "products", "stores")


@pytest.fixture()
def con():
    connection = duckdb.connect()
    # A separately-attached in-memory database gives us the `workspace` catalog.
    connection.execute("ATTACH ':memory:' AS workspace")
    connection.execute(f"CREATE SCHEMA {SCHEMA}")
    for table in TABLES:
        csv_path = (ROOT / f"{table}.csv").as_posix()
        connection.execute(
            f"CREATE TABLE {SCHEMA}.{table} AS "
            f"SELECT * FROM read_csv_auto('{csv_path}')"
        )
    yield connection
    connection.close()


def test_all_csv_tables_loaded(con):
    names = {
        row[0]
        for row in con.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'sales_data'"
        ).fetchall()
    }
    assert set(TABLES).issubset(names)
    assert con.execute(f"SELECT count(*) FROM {SCHEMA}.customers").fetchone()[0] > 0
    assert con.execute(f"SELECT count(*) FROM {SCHEMA}.orders").fetchone()[0] > 0


def test_chapter2_customer_segmentation_view(con):
    sql = (ROOT / "chapter2_sql_query.sql").read_text(encoding="utf-8")
    con.execute(sql)  # CREATE OR REPLACE VIEW ...
    count, segments = con.execute(
        f"SELECT count(*), count(DISTINCT customer_segment) "
        f"FROM {SCHEMA}.customers_analysis_mview"
    ).fetchone()
    assert count > 0
    assert segments >= 1
    # Every customer is classified into one of the two documented segments.
    bad = con.execute(
        f"SELECT count(*) FROM {SCHEMA}.customers_analysis_mview "
        "WHERE customer_segment NOT IN ('VIP', 'Regular')"
    ).fetchone()[0]
    assert bad == 0


def test_chapter3_dashboard_join_runs_and_has_columns(con):
    sql = (ROOT / "chapter3_dashboard_sql_query.sql").read_text(encoding="utf-8")
    query = sql.strip().rstrip(";")
    rows = con.execute(f"SELECT * FROM ({query}) LIMIT 5").fetchall()
    assert len(rows) == 5
    columns = [desc[0] for desc in con.description]
    for expected in ("order_id", "total_amount", "category", "country_code"):
        assert expected in columns


def test_chapter3_join_does_not_lose_all_orders(con):
    sql = (ROOT / "chapter3_dashboard_sql_query.sql").read_text(encoding="utf-8")
    query = sql.strip().rstrip(";")
    total = con.execute(f"SELECT count(*) FROM ({query})").fetchone()[0]
    orders = con.execute(f"SELECT count(*) FROM {SCHEMA}.orders").fetchone()[0]
    # LEFT JOINs must preserve every order row.
    assert total == orders
