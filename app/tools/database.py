"""
Database tools – MCP-style interface for schema discovery and metadata.
In demo mode we use an in-memory SQLite database with sample data.
"""

from __future__ import annotations
import sqlite3
from typing import Dict, List, Any, Optional
from pathlib import Path
import pandas as pd


class DatabaseTool:
    """MCP-style database tool for schema introspection and data access."""

    def __init__(self, demo_mode: bool = True):
        self.demo_mode = demo_mode
        self.conn: Optional[sqlite3.Connection] = None
        self._init_demo_db()

    def _init_demo_db(self) -> None:
        """Create an in-memory SQLite database with realistic sample data."""
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        cursor = self.conn.cursor()

        # Customers table
        cursor.execute("""
            CREATE TABLE customers (
                customer_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                city TEXT,
                signup_date TEXT,
                is_active INTEGER
            )
        """)

        # Orders table
        cursor.execute("""
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                order_date TEXT,
                amount REAL,
                status TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        """)

        # Products table
        cursor.execute("""
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY,
                name TEXT,
                category TEXT,
                price REAL,
                stock INTEGER
            )
        """)

        # Sample data
        customers = [
            (1, "Aisha Khan", "aisha@example.com", "Hyderabad", "2024-01-15", 1),
            (2, "Rohan Mehta", "rohan@example.com", "Bangalore", "2024-02-20", 1),
            (3, "Priya Sharma", None, "Mumbai", "2024-03-10", 1),
            (4, "Vikram Patel", "vikram@example.com", "Delhi", "2023-11-05", 0),
            (5, "Sneha Reddy", "sneha@example.com", "Hyderabad", "2024-04-01", 1),
            (6, "Arjun Nair", "arjun@example.com", None, "2024-05-12", 1),
        ]

        orders = [
            (101, 1, "2024-06-01", 2500.0, "completed"),
            (102, 2, "2024-06-03", 1800.5, "completed"),
            (103, 1, "2024-06-10", 3200.0, "completed"),
            (104, 3, "2024-06-12", 950.0, "pending"),
            (105, 5, "2024-06-15", 4100.0, "completed"),
            (106, 2, "2024-06-18", 0.0, "cancelled"),  # anomaly
            (107, 6, "2024-06-20", 2750.0, "completed"),
            (108, 1, "2024-06-22", 1500.0, "completed"),
            (109, 4, "2024-05-30", 890.0, "completed"),
            (110, 5, "2024-06-25", None, "pending"),  # missing amount
        ]

        products = [
            (1, "Wireless Mouse", "Electronics", 899.0, 150),
            (2, "Mechanical Keyboard", "Electronics", 3499.0, 80),
            (3, "USB-C Hub", "Electronics", 1499.0, 200),
            (4, "Notebook Pack", "Stationery", 299.0, 500),
            (5, "Desk Lamp", "Home", 1299.0, 60),
        ]

        cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?)", customers)
        cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)
        cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?)", products)
        self.conn.commit()

    def list_tables(self) -> List[str]:
        """Return all user tables in the database."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        return [row[0] for row in cursor.fetchall()]

    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Return detailed schema for a given table."""
        cursor = self.conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = []
        for row in cursor.fetchall():
            columns.append({
                "cid": row[0],
                "name": row[1],
                "type": row[2],
                "notnull": bool(row[3]),
                "default": row[4],
                "pk": bool(row[5]),
            })

        # Foreign keys
        cursor.execute(f"PRAGMA foreign_key_list({table_name})")
        fks = [
            {"from": r[3], "table": r[2], "to": r[4]}
            for r in cursor.fetchall()
        ]

        return {
            "table": table_name,
            "columns": columns,
            "foreign_keys": fks,
            "column_count": len(columns),
        }

    def get_full_schema(self) -> Dict[str, Any]:
        """Return schema for all tables."""
        tables = self.list_tables()
        return {table: self.get_table_schema(table) for table in tables}

    def get_sample_rows(self, table_name: str, limit: int = 5) -> List[Dict]:
        """Return sample rows from a table."""
        df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT {limit}", self.conn)
        return df.to_dict(orient="records")

    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute a read-only SQL query safely."""
        sql_clean = sql.strip().lower()
        if not sql_clean.startswith("select"):
            return {"error": "Only SELECT queries are allowed for safety."}

        try:
            df = pd.read_sql_query(sql, self.conn)
            return {
                "success": True,
                "row_count": len(df),
                "columns": list(df.columns),
                "data": df.to_dict(orient="records"),
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def close(self) -> None:
        if self.conn:
            self.conn.close()


# Singleton for demo
db_tool = DatabaseTool(demo_mode=True)
