"""
Data Quality Agent
Responsible for profiling and detecting data quality issues.
"""

from typing import Dict, Any
from app.tools.profiler import profiler
from app.tools.database import db_tool
from app.core.state import AgentState


class QualityAgent:
    name = "QualityAgent"

    def run(self, state: AgentState) -> AgentState:
        query = state["user_query"].lower()
        reasoning = state.get("reasoning_trace", [])
        reasoning.append("[QualityAgent] Starting data quality analysis...")

        tables = db_tool.list_tables()
        target_table = None

        for t in tables:
            if t in query:
                target_table = t
                break

        if target_table:
            report = profiler.profile_table(target_table)
            state["quality_report"] = report
            state["final_answer"] = self._format_report(report)
            reasoning.append(f"[QualityAgent] Completed profiling for '{target_table}'. Quality score: {report['quality_score']}")
        else:
            # Profile all tables
            all_reports = profiler.profile_all_tables()
            state["quality_report"] = all_reports
            state["final_answer"] = self._format_all_reports(all_reports)
            reasoning.append("[QualityAgent] Completed profiling for all tables.")

        state["reasoning_trace"] = reasoning
        state["current_agent"] = self.name
        return state

    def _format_report(self, report: Dict[str, Any]) -> str:
        lines = [
            f"### Data Quality Report: `{report['table']}`\n",
            f"**Quality Score:** {report['quality_score']} / 100",
            f"**Rows:** {report['row_count']} | **Columns:** {report['column_count']}\n",
        ]

        if report["issues"]:
            lines.append("#### Detected Issues")
            for issue in report["issues"]:
                emoji = "🔴" if issue["severity"] == "high" else "🟡"
                lines.append(f"{emoji} **{issue['severity'].upper()}** – {issue['message']}")
        else:
            lines.append("✅ No major data quality issues detected.")

        lines.append("\n#### Column Summary")
        lines.append("| Column | Type | Nulls | Unique |")
        lines.append("|--------|------|-------|--------|")
        for col, info in report["columns"].items():
            lines.append(
                f"| `{col}` | {info['dtype']} | {info['null_count']} ({info['null_pct']}%) | {info['unique_count']} |"
            )

        return "\n".join(lines)

    def _format_all_reports(self, reports: Dict[str, Any]) -> str:
        lines = ["### Data Quality Overview (All Tables)\n"]
        for table, report in reports.items():
            score = report["quality_score"]
            emoji = "🟢" if score >= 80 else "🟡" if score >= 60 else "🔴"
            issue_count = len(report["issues"])
            lines.append(
                f"{emoji} **`{table}`** – Score: {score}/100 | Issues: {issue_count} | Rows: {report['row_count']}"
            )
        lines.append("\nAsk about a specific table for a detailed quality report.")
        return "\n".join(lines)
