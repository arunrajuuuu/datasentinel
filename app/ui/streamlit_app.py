"""
DataSentinel – Streamlit UI
"""

import streamlit as st
import sys
from pathlib import Path

# Ensure project root is on path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.agents.orchestrator import Orchestrator
from app.core.config import settings

st.set_page_config(
    page_title="DataSentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(90deg, #3b82f6, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .stChatMessage {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


def init_session():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "orchestrator" not in st.session_state:
        st.session_state.orchestrator = Orchestrator()


def main():
    init_session()

    # Sidebar
    with st.sidebar:
        st.markdown("## 🛡️ DataSentinel")
        st.caption("Agentic Data Quality & Intelligence")
        st.divider()

        st.markdown("### Example Questions")
        examples = [
            "What tables are available?",
            "Show me the schema of the orders table",
            "Are there any data quality issues?",
            "Profile the customers table",
            "How many orders were completed?",
            "Which customers have the highest total spend?",
            "Show pending orders",
            "What is the average order value?",
        ]
        for ex in examples:
            if st.button(ex, key=ex, use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": ex})
                with st.spinner("Agents are working..."):
                    result = st.session_state.orchestrator.run(ex)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["final_answer"],
                        "trace": result.get("reasoning_trace", []),
                    })
                st.rerun()

        st.divider()
        st.markdown("### Architecture")
        st.markdown("""
        - **Orchestrator** → routes intent  
        - **Schema Agent** → structure  
        - **Quality Agent** → profiling  
        - **Query Agent** → NL → SQL  
        - **MCP-style Tools** → DB access  
        """)

        if st.button("Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # Main area
    st.markdown('<p class="main-header">DataSentinel</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Multi-agent system for schema discovery, data quality & natural language querying</p>',
        unsafe_allow_html=True,
    )

    # Chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("trace"):
                with st.expander("Agent Reasoning Trace"):
                    for step in msg["trace"]:
                        st.markdown(f"- {step}")

    # Chat input
    if prompt := st.chat_input("Ask about schema, data quality, or query the database..."):
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Agents are collaborating..."):
                result = st.session_state.orchestrator.run(prompt)
                answer = result["final_answer"] or "I could not generate an answer."
                st.markdown(answer)

                if result.get("reasoning_trace"):
                    with st.expander("Agent Reasoning Trace"):
                        for step in result["reasoning_trace"]:
                            st.markdown(f"- {step}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "trace": result.get("reasoning_trace", []),
                })


if __name__ == "__main__":
    main()
