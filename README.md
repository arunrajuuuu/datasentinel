# DataSentinel

**Agentic Data Quality & Intelligence Platform**

DataSentinel is a multi-agent system that autonomously discovers database schemas, profiles data, detects quality issues, and answers natural language questions over structured data using MCP-style tool calling.

> Built to demonstrate production-style agentic architecture for data engineering and AI systems.

---

## Supported Databases

| Database              | Status     | Driver / Notes                          |
|-----------------------|------------|-----------------------------------------|
| **SQLite**            | Full       | Built-in (demo + file)                  |
| **PostgreSQL**        | Full       | `psycopg2`                              |
| **MySQL / MariaDB**   | Full       | `pymysql`                               |
| **Microsoft SQL Server** | Full    | `pyodbc` + ODBC Driver                  |
| **Oracle**            | Full       | `oracledb`                              |
| **Snowflake**         | Full       | `snowflake-sqlalchemy`                  |

By default the app runs in **Demo Mode** using an in-memory SQLite database with sample data.  
Just set `DATABASE_URL` in `.env` to connect to any of the databases above.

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

---

## Quick Start

```bash
git clone https://github.com/arunrajuuuu/datasentinel.git
cd datasentinel

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Run with demo data (no setup needed)
streamlit run app/ui/streamlit_app.py
```

---

## Connecting to Real Databases

1. Copy the example env file:

```bash
cp .env.example .env
```

2. Set your connection string:

```env
DEMO_MODE=false

# PostgreSQL
DATABASE_URL=postgresql+psycopg2://user:password@localhost:5432/mydb

# MySQL
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/mydb

# SQL Server
DATABASE_URL=mssql+pyodbc://user:password@localhost:1433/mydb?driver=ODBC+Driver+18+for+SQL+Server

# Oracle
DATABASE_URL=oracle+oracledb://user:password@localhost:1521/?service_name=ORCL

# Snowflake
DATABASE_URL=snowflake://user:password@account/database/schema?warehouse=COMPUTE_WH

# SQLite file
DATABASE_URL=sqlite:///./data/mydata.db
```

3. Restart the app.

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
Multi-Database Tool Layer (SQLAlchemy)
```

---

## Project Structure

```
datasentinel/
├── app/
│   ├── agents/           # Multi-agent system
│   ├── tools/            # Database, Profiler, Executor
│   ├── core/             # Config & shared state
│   └── ui/               # Streamlit interface
├── mcp_servers/          # Future real MCP servers
├── requirements.txt
└── README.md
```

---

## Example Queries

- "What tables are available?"
- "Show me the schema of the orders table"
- "Are there any data quality issues in the customers table?"
- "How many orders were completed?"
- "Which customers have the highest total spend?"
- "Show pending orders"

---

## Author

**Arvaraju Arunraju**  
AI Engineer / Python Developer  
[Portfolio](https://arunrajuuuu.github.io/arunraju-portfolio/) · [GitHub](https://github.com/arunrajuuuu)

---

## License

MIT
