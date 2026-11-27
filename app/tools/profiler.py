"""
Data profiling and quality analysis tools.
Works with any database supported by DatabaseTool.
"""

from __future__ import annotations
from typing import Dict, Any
import pandas as pd
from sqlalchemy import text

from app.tools.database import db_tool


class DataProfiler:
    """MCP-style tool for data quality profiling."""

    def profile_table(self, table_name: str) -> Dict[str, Any]:
        """Generate a comprehensive quality profile for a table."""
        try:
            df = pd.read_sql(text(f"SELECT * FROM {table_name}"), db_tool.engine)
        except Exception as e:
            return {"table": table_name, "error": str(e)}

        profile = {
            "table": table_name,
            "row_count": len(df),
            "column_count": len(df.columns),
            "columns": {},
            "issues": [],
            "dialect": db_tool.get_dialect(),
        }

        for col in df.columns:
            series = df[col]
            col_profile = {
                "dtype": str(series.dtype),
                "null_count": int(series.isnull().sum()),
                "null_pct": round(float(series.isnull().mean() * 100), 2),
                "unique_count": int(series.nunique()),
                "unique_pct": round(float(series.nunique() / len(series) * 100), 2) if len(series) > 0 else 0,
            }

            if pd.api.types.is_numeric_dtype(series):
                non_null = series.dropna()
                col_profile.update({
                    "min": float(non_null.min()) if len(non_null) else None,
                    "max": float(non_null.max()) if len(non_null) else None,
                    "mean": round(float(non_null.mean()), 2) if len(non_null) else None,
                    "zeros": int((series == 0).sum()),
                })

            profile["columns"][col] = col_profile

            # Issue detection
            if col_profile["null_pct"] > 20:
                profile["issues"].append({
                    "severity": "high",
                    "column": col,
                    "type": "high_nulls",
                    "message": f"Column '{col}' has {col_profile['null_pct']}% missing values.",
                })
            elif col_profile["null_pct"] > 0:
                profile["issues"].append({
                    "severity": "medium",
                    "column": col,
                    "type": "missing_values",
                    "message": f"Column '{col}' has {col_profile['null_count']} missing values ({col_profile['null_pct']}%).",
                })

            if pd.api.types.is_numeric_dtype(series):
                zeros = int((series == 0).sum())
                if zeros > 0 and str(col).lower() in ("amount", "price", "total", "quantity", "stock"):
                    profile["issues"].append({
                        "severity": "medium",
                        "column": col,
                        "type": "zero_values",
                        "message": f"Column '{col}' contains {zeros} zero values which may indicate data issues.",
                    })

        # Simple quality score
        issue_penalty = len(profile["issues"]) * 8
        null_penalty = sum(c["null_pct"] for c in profile["columns"].values()) / max(len(profile["columns"]), 1)
        score = max(0, 100 - issue_penalty - null_penalty)
        profile["quality_score"] = round(score, 1)

        return profile

    def profile_all_tables(self) -> Dict[str, Any]:
        tables = db_tool.list_tables()
        return {table: self.profile_table(table) for table in tables}


profiler = DataProfiler()
