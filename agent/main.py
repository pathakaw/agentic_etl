import os
import json
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

import sys
from pathlib import Path

# Add mcp-servers to path for imports
mcp_path = Path(__file__).parent.parent / "mcp-servers"
sys.path.append(str(mcp_path))

# Import MCP Server modules
try:
    import git_server
    import jira_server
    import postgres_server
    import bigquery_server
    import metadata_server
except ImportError as e:
    print(f"Warning: Some MCP servers could not be imported: {e}")

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-pro-latest')

app = FastAPI()

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PromptRequest(BaseModel):
    prompt: str

# Mock tool registration for Gemini Agent (system instruction)
SYSTEM_INSTRUCTION = """
You are an Agentic ETL Orchestrator. You have access to five MCP servers:
1. Git-Server: Tools for git operations (git_status, git_clone, git_pull, git_commit, git_push).
2. JIRA-Server: Tools for JIRA interaction (create_issue, get_issue, search_issues, update_issue_status).
3. PostgreSQL-Server: Tools for database operations (execute_query, list_tables, describe_table).
4. BigQuery-Server: Tools for BigQuery operations (execute_query, list_datasets, get_table_schema).
5. Metadata-Server: This is your Metadata Subagent. Use it for deep SQL metadata extraction and query execution. 
   - Tools: 
     - list_databases: List all configured databases.
     - execute_query(query, db_name=None): Execute query.
     - list_tables(db_name=None): List tables.
     - get_table_metadata(table_name, db_name=None): Get deep metadata.
     - get_database_summary(db_name=None): Get db stats.
   - Note: Always list databases first if the user's request is ambiguous about which database to use.

When a user gives you an ETL task, reason about which tools to use.
Format your output as follows:
THOUGHT: Your reasoning process.
ACTION: The server name, tool name and parameters in JSON format.
Example:
THOUGHT: I need to check the database tables first.
ACTION: {"server": "PostgreSQL-Server", "tool": "list_tables", "parameters": {}}

After you receive the tool output, continue your reasoning. If information is incomplete, user other available tools to gather 
additional information. If you have enough information, provide the FINAL ANSWER.
"""

def execute_action(action: dict):
    server = action.get("server")
    tool = action.get("tool")
    params = action.get("parameters", {})

    try:
        if server == "Git-Server":
            method = getattr(git_server, tool)
            return method(**params)
        elif server == "JIRA-Server":
            method = getattr(jira_server, tool)
            return method(**params)
        elif server == "PostgreSQL-Server":
            method = getattr(postgres_server, tool)
            return method(**params)
        elif server == "BigQuery-Server":
            method = getattr(bigquery_server, tool)
            return method(**params)
        elif server == "Metadata-Server":
            method = getattr(metadata_server, tool)
            return method(**params)
        else:
            return f"Error: Unknown server '{server}'"
    except Exception as e:
        return f"Error executing tool '{tool}' on '{server}': {str(e)}"

@app.post("/chat")
async def chat(request: PromptRequest):
    try:
        # Start a chat session with system instruction
        chat_session = model.start_chat(history=[
            {"role": "user", "parts": [SYSTEM_INSTRUCTION]},
            {"role": "model", "parts": ["Understood. I'm ready to orchestrate your ETL tasks."]}
        ])
        
        current_prompt = request.prompt
        max_iterations = 5
        history = []

        for i in range(max_iterations):
            response = chat_session.send_message(current_prompt)
            text = response.text
            
            thought = "Thinking..."
            action = None
            
            if "THOUGHT:" in text:
                thought = text.split("THOUGHT:")[1].split("ACTION:")[0].strip()
            if "ACTION:" in text:
                action_str = text.split("ACTION:")[1].split("FINAL ANSWER:")[0].strip()
                try:
                    action = json.loads(action_str)
                except:
                    action = {"error": "Failed to parse action JSON", "raw": action_str}

            # If there's an action, execute it and loop
            if action and "error" not in action:
                print(f"Executing action: {action}")
                result = execute_action(action)
                print(f"Tool result: {result}")
                
                # Store the step for UI/History
                history.append({
                    "thought": thought,
                    "action": action,
                    "result": result
                })
                
                # Feedback the result to the model
                current_prompt = f"TOOL_RESULT: {result}"
                continue
            else:
                # No more actions, this is the final response
                return {
                    "response": text,
                    "thought": thought,
                    "action": action,
                    "history": history
                }
        
        return {
            "response": "Reached maximum reasoning iterations.",
            "thought": "Max iterations reached",
            "history": history
        }

    except Exception as e:
        print(f"Error in /chat: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
