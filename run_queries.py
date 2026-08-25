"""
run_queries.py
---------------
Executes every query in business_queries.sql against ecommerce.db and
prints the results. Useful for verifying the SQL file end-to-end and for
generating a quick console report.

Run:
    python run_queries.py
"""

import sqlite3
import re
import pandas as pd

DB_PATH = "data/processed/ecommerce.db"
SQL_PATH = "ecommerce-sales-analytics/sql/business_queries.sql"

pd.set_option("display.width", 140)
pd.set_option("display.max_columns", 20)


def split_queries(sql_text: str):
    """Split the .sql file into (title, query) pairs using the numbered
    section headers as delimiters."""
    # Each section starts with a line like: -- 3. TOP 10 PRODUCTS BY SALES
    pattern = r"-- (\d+)\.\s+(.+?)\n-- -+\n(.*?)(?=\n-- \d+\.|\Z)"
    matches = re.findall(pattern, sql_text, flags=re.DOTALL)

    sections = []
    for num, title, body in matches:
        # strip remaining comment lines, keep executable SQL statements
        code_lines = [ln for ln in body.splitlines() if not ln.strip().startswith("--")]
        code = "\n".join(code_lines).strip()
        # a section may contain more than one statement (e.g. section 7)
        statements = [s.strip() for s in code.split(";") if s.strip()]
        sections.append((f"{num}. {title.strip()}", statements))
    return sections


if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    with open(SQL_PATH) as f:
        sql_text = f.read()

    sections = split_queries(sql_text)

    for title, statements in sections:
        print("=" * 70)
        print(title)
        print("=" * 70)
        for stmt in statements:
            df = pd.read_sql_query(stmt, conn)
            print(df.to_string(index=False))
            print()

    conn.close()
