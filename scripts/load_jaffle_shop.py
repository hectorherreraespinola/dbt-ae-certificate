"""Carga los CSV públicos de jaffle_shop (dbt-tutorial-public) en DuckDB.

Uso: .venv/bin/python scripts/load_jaffle_shop.py [ruta_db]
Crea los esquemas jaffle_shop y stripe, igual que en los cursos de dbt.
"""
import shutil
import ssl
import sys
import tempfile
import urllib.request
from pathlib import Path

import certifi
import duckdb

BASE = "https://dbt-tutorial-public.s3.us-west-2.amazonaws.com"
# (esquema, tabla, archivo, columnas extra)
# _etl_loaded_at no viene en los CSV públicos, pero los cursos de dbt la usan
# para practicar source freshness. Se simula con la hora de carga.
TABLES = [
    ("jaffle_shop", "customers", "jaffle_shop_customers.csv", ""),
    ("jaffle_shop", "orders", "jaffle_shop_orders.csv", ", current_timestamp AS _etl_loaded_at"),
    ("stripe", "payment", "stripe_payments.csv", ""),
]

CTX = ssl.create_default_context(cafile=certifi.where())
db_path = sys.argv[1] if len(sys.argv) > 1 else "raw.duckdb"
con = duckdb.connect(db_path)
with tempfile.TemporaryDirectory() as tmp:
    for schema, table, fname, extra in TABLES:
        local = Path(tmp) / fname
        with urllib.request.urlopen(f"{BASE}/{fname}", context=CTX) as r, open(local, "wb") as f:
            shutil.copyfileobj(r, f)
        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        con.execute(
            f"CREATE OR REPLACE TABLE {schema}.{table} AS "
            f"SELECT *{extra} FROM read_csv_auto('{local}')"
        )
        n = con.execute(f"SELECT count(*) FROM {schema}.{table}").fetchone()[0]
        print(f"{schema}.{table}: {n} filas")
con.close()
