# MCP Servers (Extension Point)

This folder is reserved for real **Model Context Protocol (MCP)** server implementations.

In the current demo, tools are implemented as plain Python classes (`app/tools/`).  
To move to a production MCP architecture you would:

1. Implement each tool as an MCP server (using the official MCP Python SDK).
2. Expose tools such as:
   - `list_tables`
   - `get_table_schema`
   - `profile_table`
   - `execute_sql`
3. Let agents discover and call these tools dynamically via MCP.

This separation is intentional so the project clearly demonstrates the path from a working multi-agent system to a full MCP-powered architecture.
