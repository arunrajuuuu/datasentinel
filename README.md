# DataSentinel

**Agentic Data Quality & Intelligence Platform**

DataSentinel is a multi-agent system that autonomously discovers database schemas, profiles data, detects quality issues, and answers natural language questions over structured data using MCP-style tool calling.

> Built to demonstrate production-style agentic architecture for data engineering and AI systems.

---

## Key Features

- **Multi-Agent Architecture**
  - Schema Discovery Agent
  - Data Quality & Profiling Agent
  - Natural Language Query Agent
  - Orchestrator Agent

- **MCP-Style Tool Layer**
  - Database connectivity tools
  - Schema introspection
  - Data profiling & quality checks
  - Safe SQL execution

- **Natural Language Interface**
  - Ask questions in plain English
  - Automatic SQL generation + explanation
  - Transparent agent reasoning traces

- **Extensible Design**
  - Easy to plug in real databases (PostgreSQL, SQL Server, MySQL, etc.)
  - Ready for real MCP server integration
  - Clean separation of agents, tools, and UI

---

## Architecture

```
User Query
    ↓
Orchestrator Agent
    ├── Schema Agent      → discovers tables, columns, relationships
    ├── Quality Agent     → profiles data, detects anomalies
    └── Query Agent       → NL → SQL → results + explanation
    ↓
MCP-Style Tools (Database, Profiler, Executor)
```

---

## Tech Stack

- Python 3.11+
- LangGraph / Custom Agent Loop
- FastAPI (optional backend)
- Streamlit (interactive UI)
- SQLAlchemy
- Pydantic
- SQLite (demo) + ready for real databases

---

## Quick Start

```bash
# Clone
git clone https://github.com/arunrajuuuu/datasentinel.git
cd datasentinel

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the Streamlit app
streamlit run app/ui/streamlit_app.py
```

---

## Project Structure

```
datasentinel/
├── app/
│   ├── agents/           # Multi-agent system
│   │   ├── orchestrator.py
│   │   ├── schema_agent.py
│   │   ├── quality_agent.py
│   │   └── query_agent.py
│   ├── tools/            # MCP-style tools
│   │   ├── database.py
│   │   ├── profiler.py
│   │   └── executor.py
│   ├── core/
│   │   ├── state.py
│   │   └── config.py
│   └── ui/
│       └── streamlit_app.py
├── mcp_servers/          # Example MCP server stubs
├── data/                 # Sample data
├── requirements.txt
└── README.md
```

---

## Example Queries

- "What tables are available in the database?"
- "Show me the schema of the customers table"
- "Are there any data quality issues in the orders table?"
- "How many orders were placed last month?"
- "Which customers have the highest total spend?"

---

## Roadmap / Extension Ideas

- [ ] Real MCP server implementation
- [ ] Support for PostgreSQL, SQL Server, Snowflake
- [ ] Persistent data catalog
- [ ] Automated quality rule suggestions
- [ ] Multi-database federation
- [ ] Authentication & role-based access

---

## Author

**Arvaraju Arunraju**  
AI Engineer / Python Developer  
[Portfolio](https://arunrajuuuu.github.io/arunraju-portfolio/) · [GitHub](https://github.com/arunrajuuuu) · [LinkedIn](https://www.linkedin.com/in/arvarajuarunraju)

---

## License

MIT
