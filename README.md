# Agentic ETL MCP Servers

This repository contains MCP servers for integrating agentic workflows with various tools.

## Getting Started

### Prerequisites
- **Python 3.10+**
- **Node.js & npm** (for UI)
- **Git** (for Git MCP server)
- **Google Cloud SDK** (for BigQuery and Cloud SQL)

### Running the Application

1. **Backend (Agent Orchestrator):**
   ```bash
   cd agent
   pip install -r requirements.txt
   python main.py
   ```
   The backend will start on `http://localhost:8000`.

2. **Frontend (Dashboard):**
   ```bash
   cd ui
   npm install
   npm run dev
   ```
   The dashboard will be available at `http://localhost:5173`.

## Integrated MCP Servers

### 1. Metadata-Server (Subagent)
The Metadata Subagent is a specialized MCP server for deep interaction with your MySQL databases.

- **Tools:** `list_databases`, `execute_query`, `list_tables`, `get_table_metadata`, `get_database_summary`.
- **Multi-DB Support:** Dynamically switches between databases defined in `.env` (e.g., `SQL_MD_DB`, `SQL_SRC_DB`, `SQL_DATA_DB`).
- **Deep Extraction:** Provides detailed schema information, including indexes and foreign key constraints.
- **Connection:** Uses local Auth Proxy (`127.0.0.1:3306`).

### 2. PostgreSQL-Server
The PostgreSQL MCP Server provides access to PostgreSQL databases.

- **Tools:** `execute_query`, `list_tables`, `describe_table`.
- **Configuration:** Requires `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` in `.env`.

### 3. BigQuery-Server
Interact with Google Cloud Bigquery (`aimlgcp` project).

- **Tools:** `execute_query`, `list_datasets`, `get_table_schema`.
- **Authentication:** Relies on Application Default Credentials (ADC). Run `gcloud auth application-default login`.

### 4. Git-Server
Allows your agent to interact with Git repositories.

- **Tools:** `git_clone`, `git_status`, `git_pull`, `git_commit`, `git_push`.
- **Prerequisite:** Git must be installed and in system `PATH`.

### 5. JIRA-Server
Integrate with JIRA for task management.

- **Tools:** `create_issue`, `get_issue`, `search_issues`, `update_issue_status`.
- **Configuration:** Requires `JIRA_SERVER`, `JIRA_USERNAME`, `JIRA_API_TOKEN` in `.env`.

## Architecture
The system consists of a **FastAPI backend** that uses **Google Gemini (gemini-pro-latest)** as the reasoning engine to orchestrate tasks across these MCP servers. The **React frontend** provides a simple interface to send prompts and view the agent's thoughts and actions.
