"""
Safe query execution tool.
"""

from typing import Dict, Any
from app.tools.database import db_tool


class QueryExecutor:
    """MCP-style tool for safe SQL execution."""

    def run(self, sql: str) -> Dict[str, Any]:
        return db_tool.execute_query(sql)


executor = QueryExecutor()
