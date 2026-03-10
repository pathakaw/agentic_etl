import os
import psycopg2
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("PostgreSQL-Server")

def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=os.getenv("POSTGRES_PORT", "5432")
        )
        return conn
    except Exception as e:
        raise ValueError(f"Failed to connect to database: {str(e)}")

@mcp.tool()
def execute_query(query: str) -> str:
    """Execute a SQL query and return the results.
    
    Args:
        query: The SQL query to execute.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                if query.strip().lower().startswith("select"):
                    rows = cur.fetchall()
                    header = [desc[0] for desc in cur.description]
                    result = [dict(zip(header, row)) for row in rows]
                    return str(result)
                else:
                    conn.commit()
                    return f"Successfully executed command. Modified rows: {cur.rowcount}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def list_tables() -> str:
    """List all user tables in the database."""
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
                tables = [row[0] for row in cur.fetchall()]
                return ", ".join(tables) if tables else "No tables found"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def describe_table(table_name: str) -> str:
    """Retrieve columns and their types for a specific table.
    
    Args:
        table_name: The name of the table to describe.
    """
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name = '{table_name}'")
                columns = [f"{row[0]} ({row[1]})" for row in cur.fetchall()]
                return ", ".join(columns) if columns else f"Table '{table_name}' not found"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
