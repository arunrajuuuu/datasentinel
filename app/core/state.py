from typing import TypedDict, List, Dict, Any, Optional
from enum import Enum


class AgentType(str, Enum):
    ORCHESTRATOR = "orchestrator"
    SCHEMA = "schema"
    QUALITY = "quality"
    QUERY = "query"


class AgentState(TypedDict):
    """Shared state passed between agents."""
    user_query: str
    current_agent: str
    messages: List[Dict[str, str]]
    schema_info: Optional[Dict[str, Any]]
    quality_report: Optional[Dict[str, Any]]
    query_result: Optional[Dict[str, Any]]
    final_answer: Optional[str]
    reasoning_trace: List[str]
    error: Optional[str]
