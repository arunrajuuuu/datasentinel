"""
Database tools – Multi-database support via SQLAlchemy.

Supported databases:
- SQLite (demo + file)
- PostgreSQL
- MySQL / MariaDB
- Microsoft SQL Server
- Oracle
- Snowflake

In DEMO_MODE (default) an in-memory SQLite database with sample data is used.
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional
import pandas as pd
from sqlalchemy import (
    create_engine,
    text,
    inspect,
    MetaData,
    Table,
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Boolean,
)
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings


class DatabaseTool:
    """MCP-style database tool with multi-database support."""

    def __init__(self):
        self.engine: Optional[Engine] = None
        self.demo_mode = settings.demo_mode or not settings.database_url
        self._init_engine()

    def _init_engine(self) -> None:
        if self.demo_mode:
            # In-memory SQLite for demo
            self.engine = create_engine(
                "sqlite:///:memory:",
                connect_args={"check_same_thread": False},
                echo=False,
            )
            self._create_demo_data()
        else:
            if not settings.database_url:
                raise ValueError("DATABASE_URL is required when DEMO_MODE=false")
            self.engine = create_engine(
                settings.database_url,
                pool_pre_ping=True,
                echo=False,
            )

    def _create_demo_data(self) -> None:
        """Create sample tables and data for demo mode."""
        metadata = MetaData()

        customers = Table(
            "customers",
            metadata,
            Column("customer_id", Integer, primary_key=True),
            Column("name", String(100), nullable=False),
            Column("email", String(150)),
            Column("city", String(80)),
            Column("signup_date", String(20)),
            Column("is_active", Integer),
        )

        orders = Table(
            "orders",
            metadata,
            Column("order_id", Integer, primary_key=True),
            Column("customer_id", Integer, ForeignKey("customers.customer_id")),
            Column("order_date", String(20)),
            Column("amount", Float),
            Column("status", String(30)),
        )

        products = Table(
            "products",
            metadata,
            Column("product_id", Integer, primary_key=True),
            Column("name", String(100)),
            Column("category", String(50)),
            Column("price", Float),
            Column("stock", Integer),
        )

        metadata.create_all(self.engine)

        with self.engine.begin() as conn:
            conn.execute(
                customers.insert(),
                [
                    {"customer_id": 1, "name": "Aisha Khan", "email": "aisha@example.com", "city": "Hyderabad", "signup_date": "2024-01-15", "is_active": 1},
                    {"customer_id": 2, "name": "Rohan Mehta", "email": "rohan@example.com", "city": "Bangalore", "signup_date": "2024-02-20", "is_active": 1},
                    {"customer_id": 3, "name": "Priya Sharma", "email": None, "city": "Mumbai", "signup_date": "2024-03-10", "is_active": 1},
                    {"customer_id": 4, "name": "Vikram Patel", "email": "vikram@example.com", "city": "Delhi", "signup_date": "2023-11-05", "is_active": 0},
                    {"customer_id": 5, "name": "Sneha Reddy", "email": "sneha@example.com", "city": "Hyderabad", "signup_date": "2024-04-01", "is_active": 1},
                    {"customer_id": 6, "name": "Arjun Nair", "email": "arjun@example.com", "city": None, "signup_date": "2024-05-12", "is_active": 1},
                ],
            )
            conn.execute(
                orders.insert(),
                [
                    {"order_id": 101, "customer_id": 1, "order_date": "2024-06-01", "amount": 2500.0, "status": "completed"},
                    {"order_id": 102, "customer_id": 2, "order_date": "2024-06-03", "amount": 1800.5, "status": "completed"},
                    {"order_id": 103, "customer_id": 1, "order_date": "2024-06-10", "amount": 3200.0, "status": "completed"},
                    {"order_id": 104, "customer_id": 3, "order_date": "2024-06-12", "amount": 950.0, "status": "pending"},
                    {"order_id": 105, "customer_id": 5, "order_date": "2024-06-15", "amount": 4100.0, "status": "completed"},
                    {"order_id": 106, "customer_id": 2, "order_date": "2024-06-18", "amount": 0.0, "status": "cancelled"},
                    {"order_id": 107, "customer_id": 6, "order_date": "2024-06-20", "amount": 2750.0, "status": "completed"},
                    {"order_id": 108, "customer_id": 1, "order_date": "2024-06-22", "amount": 1500.0, "status": "completed"},
                    {"order_id": 109, "customer_id": 4, "order_date": "2024-05-30", "amount": 890.0, "status": "completed"},
                    {"order_id": 110, "customer_id": 5, "order_date": "2024-06-25", "amount": None, "status": "pending"},
                ],
            )
            conn.execute(
                products.insert(),
                [
                    {"product_id": 1, "name": "Wireless Mouse", "category": "Electronics", "price": 899.0, "stock": 150},
                    {"product_id": 2, "name": "Mechanical Keyboard", "category": "Electronics", "price": 3499.0, "stock": 80},
                    {"product_id": 3, "name": "USB-C Hub", "category": "Electronics", "price": 1499.0, "stock": 200},
                    {"product_id": 4, "name": "Notebook Pack", "category": "Stationery", "price": 299.0, "stock": 500},
                    {"product_id": 5, "name": "Desk Lamp", "category": "Home", "price": 1299.0, "stock": 60},
                ],
            )

    # ------------------------------------------------------------------
    # Public API (used by agents)
    # ------------------------------------------------------------------

    def get_dialect(self) -> str:
        """Return the database dialect name."""
        return self.engine.dialect.name

    def list_tables(self) -> List[str]:
        """Return all user tables."""
        inspector = inspect(self.engine)
        return inspector.get_table_names()

    def get_table_schema(self, table_name: str) -> Dict[str, Any]:
        """Return detailed schema for a table."""
        inspector = inspect(self.engine)

        columns = []
        for col in inspector.get_columns(table_name):
            columns.append({
                "name": col["name"],
                "type": str(col["type"]),
                "nullable": col.get("nullable", True),
                "default": str(col["default"]) if col.get("default") is not None else None,
                "primary_key": False,  # filled below
            })

        # Primary keys
        pk_constraint = inspector.get_pk_constraint(table_name)
        pk_columns = set(pk_constraint.get("constrained_columns") or [])
        for col in columns:
            col["primary_key"] = col["name"] in pk_columns

        # Foreign keys
        fks = []
        for fk in inspector.get_foreign_keys(table_name):
            for i, col in enumerate(fk.get("constrained_columns") or []):
                referred = fk.get("referred_columns") or []
                fks.append({
                    "from": col,
                    "table": fk.get("referred_table"),
                    "to": referred[i] if i < len(referred) else None,
                })

        return {
            "table": table_name,
            "columns": columns,
            "foreign_keys": fks,
            "column_count": len(columns),
            "dialect": self.get_dialect(),
        }

    def get_full_schema(self) -> Dict[str, Any]:
        tables = self.list_tables()
        return {table: self.get_table_schema(table) for table in tables}

    def get_sample_rows(self, table_name: str, limit: int = 5) -> List[Dict]:
        """Return sample rows from a table."""
        # Use dialect-aware limiting
        dialect = self.get_dialect()
        if dialect in ("mssql",):
            sql = f"SELECT TOP {limit} * FROM {table_name}"
        else:
            sql = f"SELECT * FROM {table_name} LIMIT {limit}"

        try:
            df = pd.read_sql(text(sql), self.engine)
            return df.to_dict(orient="records")
        except Exception:
            # Fallback without LIMIT/TOP
            df = pd.read_sql(text(f"SELECT * FROM {table_name}"), self.engine)
            return df.head(limit).to_dict(orient="records")

    def execute_query(self, sql: str) -> Dict[str, Any]:
        """Execute a read-only SQL query safely."""
        sql_clean = sql.strip().lower()

        # Basic safety: only allow SELECT
        if not sql_clean.startswith("select"):
            return {"success": False, "error": "Only SELECT queries are allowed for safety."}

        # Block dangerous keywords
        forbidden = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "grant"]
        if any(f" {kw} " in f" {sql_clean} " for kw in forbidden):
            return {"success": False, "error": "Modification queries are not allowed."}

        try:
            df = pd.read_sql(text(sql), self.engine)
            return {
                "success": True,
                "row_count": len(df),
                "columns": list(df.columns),
                "data": df.to_dict(orient="records"),
                "dialect": self.get_dialect(),
            }
        except SQLAlchemyError as e:
            return {"success": False, "error": str(e)}

    def test_connection(self) -> Dict[str, Any]:
        """Test if the database connection is working."""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return {
                "success": True,
                "dialect": self.get_dialect(),
                "demo_mode": self.demo_mode,
                "tables": self.list_tables(),
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def close(self) -> None:
        if self.engine:
            self.engine.dispose()


# Global instance
db_tool = DatabaseTool()
