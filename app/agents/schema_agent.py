"""
Schema Discovery Agent
Responsible for understanding database structure.
"""

from typing import Dict, Any
from app.tools.database import db_tool
from app.core.state import AgentState


class SchemaAgent:
    name = "SchemaAgent"

    def run(self, state: AgentState) -> AgentState:
        query = state["user_query"].lower()
        reasoning = state.get("reasoning_trace", [])

        reasoning.append("[SchemaAgent] Analyzing request for schema-related intent...")

        tables = db_tool.list_tables()

        # Full schema request
        if any(kw in query for kw in ["all tables", "list tables", "what tables", "show tables", "schema overview"]):
            schema = db_tool.get_full_schema()
            state["schema_info"] = schema
            state["final_answer"] = self._format_full_schema(schema)
            reasoning.append(f"[SchemaAgent] Retrieved full schema for {len(tables)} tables.")

        # Specific table schema
        else:
            matched_table = None
            for t in tables:
                if t in query:
                    matched_table = t
                    break

            if matched_table:
                schema = db_tool.get_table_schema(matched_table)
                samples = db_tool.get_sample_rows(matched_table, limit=3)
                state["schema_info"] = schema
                state["final_answer"] = self._format_table_schema(schema, samples)
                reasoning.append(f"[SchemaAgent] Retrieved schema + samples for '{matched_table}'.")
            else:
                # Default: list tables
                state["schema_info"] = {"tables": tables}
                state["final_answer"] = (
                    f"**Available Tables** ({len(tables)}):\n\n"
                    + "\n".join(f"- `{t}`" for t in tables)
                    + "\n\nAsk me about a specific table (e.g. *show schema of orders*) for more details."
                )
                reasoning.append("[SchemaAgent] Listed available tables.")

        state["reasoning_trace"] = reasoning
        state["current_agent"] = self.name
        return state

    def _format_full_schema(self, schema: Dict[str, Any]) -> str:
        lines = ["### Database Schema Overview\n"]
        for table, info in schema.items():
            lines.append(f"#### `{table}` ({info['column_count']} columns)")
            for col in info["columns"]:
                pk = " 🔑" if col["pk"] else ""
                nn = " NOT NULL" if col["notnull"] else ""
                lines.append(f"- `{col['name']}` ({col['type']}){pk}{nn}")
            if info["foreign_keys"]:
                for fk in info["foreign_keys"]:
                    lines.append(f"  - FK: `{fk['from']}` → `{fk['table']}.{fk['to']}`")
            lines.append("")
        return "\n".join(lines)

    def _format_table_schema(self, schema: Dict[str, Any], samples: list) -> str:
        lines = [f"### Schema: `{schema['table']}`\n"]
        lines.append("| Column | Type | Nullable | Primary Key |")
        lines.append("|--------|------|----------|-------------|")
        for col in schema["columns"]:
            nullable = "No" if col["notnull"] else "Yes"
            pk = "Yes" if col["pk"] else ""
            lines.append(f"| `{col['name']}` | {col['type']} | {nullable} | {pk} |")

        if schema["foreign_keys"]:
            lines.append("\n**Foreign Keys:**")
            for fk in schema["foreign_keys"]:
                lines.append(f"- `{fk['from']}` → `{fk['table']}.{fk['to']}`")

        if samples:
            lines.append("\n**Sample Rows:**")
            for i, row in enumerate(samples, 1):
                lines.append(f"{i}. {row}")

        return "\n".join(lines)
