"""
Query Agent
Responsible for natural language → SQL and result explanation.
"""

from typing import Dict, Any, Optional
from app.tools.database import db_tool
from app.tools.executor import executor
from app.core.state import AgentState
import re


class QueryAgent:
    name = "QueryAgent"

    def run(self, state: AgentState) -> AgentState:
        query = state["user_query"]
        reasoning = state.get("reasoning_trace", [])
        reasoning.append("[QueryAgent] Interpreting natural language query...")

        sql = self._generate_sql(query)
        reasoning.append(f"[QueryAgent] Generated SQL: {sql}")

        result = executor.run(sql)

        if result.get("success"):
            state["query_result"] = result
            state["final_answer"] = self._format_result(query, sql, result)
            reasoning.append(f"[QueryAgent] Query succeeded. Returned {result['row_count']} rows.")
        else:
            state["error"] = result.get("error")
            state["final_answer"] = (
                f"I couldn't execute the query successfully.\n\n"
                f"**Attempted SQL:**\n```sql\n{sql}\n```\n\n"
                f"**Error:** {result.get('error')}\n\n"
                "Try rephrasing your question or ask about available tables first."
            )
            reasoning.append(f"[QueryAgent] Query failed: {result.get('error')}")

        state["reasoning_trace"] = reasoning
        state["current_agent"] = self.name
        return state

    def _generate_sql(self, query: str) -> str:
        """Simple rule-based NL → SQL for demo purposes.

        In a production system this would be replaced by an LLM call
        with schema context (or a fine-tuned text-to-SQL model).
        """
        q = query.lower().strip()

        # Count queries
        if "how many customers" in q or "number of customers" in q:
            return "SELECT COUNT(*) AS customer_count FROM customers"
        if "how many orders" in q or "number of orders" in q:
            return "SELECT COUNT(*) AS order_count FROM orders"
        if "how many products" in q:
            return "SELECT COUNT(*) AS product_count FROM products"

        # Active customers
        if "active customers" in q:
            return "SELECT * FROM customers WHERE is_active = 1"

        # Highest spend / top customers
        if any(kw in q for kw in ["highest spend", "top customers", "highest total", "most spent"]):
            return """
                SELECT c.customer_id, c.name, c.city,
                       SUM(o.amount) AS total_spend,
                       COUNT(o.order_id) AS order_count
                FROM customers c
                JOIN orders o ON c.customer_id = o.customer_id
                WHERE o.amount IS NOT NULL
                GROUP BY c.customer_id, c.name, c.city
                ORDER BY total_spend DESC
                LIMIT 5
            """.strip()

        # Orders by status
        if "pending orders" in q:
            return "SELECT * FROM orders WHERE status = 'pending'"
        if "completed orders" in q:
            return "SELECT * FROM orders WHERE status = 'completed'"
        if "cancelled orders" in q:
            return "SELECT * FROM orders WHERE status = 'cancelled'"

        # Average order value
        if "average" in q and "order" in q:
            return "SELECT ROUND(AVG(amount), 2) AS avg_order_value FROM orders WHERE amount IS NOT NULL"

        # Products low stock
        if "low stock" in q or "stock" in q:
            return "SELECT * FROM products WHERE stock < 100 ORDER BY stock ASC"

        # Default fallback – show recent orders
        if "orders" in q:
            return "SELECT * FROM orders ORDER BY order_date DESC LIMIT 10"

        if "customers" in q:
            return "SELECT * FROM customers LIMIT 10"

        if "products" in q:
            return "SELECT * FROM products"

        # Generic fallback
        return "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"

    def _format_result(self, user_query: str, sql: str, result: Dict[str, Any]) -> str:
        lines = [
            f"### Query Result\n",
            f"**Your question:** {user_query}\n",
            f"**Generated SQL:**\n```sql\n{sql}\n```\n",
            f"**Rows returned:** {result['row_count']}\n",
        ]

        if result["row_count"] == 0:
            lines.append("_No rows matched your query._")
        else:
            # Simple markdown table
            cols = result["columns"]
            lines.append("| " + " | ".join(cols) + " |")
            lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
            for row in result["data"][:15]:  # limit display
                values = [str(row.get(c, "")) for c in cols]
                lines.append("| " + " | ".join(values) + " |")
            if result["row_count"] > 15:
                lines.append(f"\n_... and {result['row_count'] - 15} more rows_")

        return "\n".join(lines)
