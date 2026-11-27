"""
Orchestrator Agent
Routes user requests to the appropriate specialist agent.
"""

from typing import Dict, Any
from app.core.state import AgentState
from app.agents.schema_agent import SchemaAgent
from app.agents.quality_agent import QualityAgent
from app.agents.query_agent import QueryAgent


class Orchestrator:
    """Central router that decides which agent should handle the request."""

    def __init__(self):
        self.schema_agent = SchemaAgent()
        self.quality_agent = QualityAgent()
        self.query_agent = QueryAgent()

    def run(self, user_query: str) -> AgentState:
        state: AgentState = {
            "user_query": user_query,
            "current_agent": "orchestrator",
            "messages": [{"role": "user", "content": user_query}],
            "schema_info": None,
            "quality_report": None,
            "query_result": None,
            "final_answer": None,
            "reasoning_trace": ["[Orchestrator] Received user query. Analyzing intent..."],
            "error": None,
        }

        intent = self._classify_intent(user_query)
        state["reasoning_trace"].append(f"[Orchestrator] Detected intent → {intent}")

        if intent == "schema":
            state = self.schema_agent.run(state)
        elif intent == "quality":
            state = self.quality_agent.run(state)
        elif intent == "query":
            state = self.query_agent.run(state)
        else:
            # Fallback: try schema first, then query
            state["reasoning_trace"].append(
                "[Orchestrator] Intent unclear – defaulting to QueryAgent with schema context."
            )
            state = self.query_agent.run(state)

        state["reasoning_trace"].append("[Orchestrator] Completed processing.")
        return state

    def _classify_intent(self, query: str) -> str:
        q = query.lower()

        schema_keywords = [
            "schema", "tables", "columns", "structure", "describe",
            "what tables", "list tables", "show tables", "fields",
        ]
        quality_keywords = [
            "quality", "profile", "missing", "null", "anomaly",
            "issues", "data quality", "profiling", "outliers",
        ]
        query_keywords = [
            "how many", "count", "average", "total", "sum",
            "top", "highest", "lowest", "show me", "list",
            "orders", "customers", "products", "spend",
            "pending", "completed", "active",
        ]

        if any(kw in q for kw in quality_keywords):
            return "quality"
        if any(kw in q for kw in schema_keywords):
            return "schema"
        if any(kw in q for kw in query_keywords):
            return "query"

        return "query"  # default
