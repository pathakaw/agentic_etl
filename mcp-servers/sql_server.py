import os
import pymysql
from google.cloud.sql.connector import Connector, IPTypes
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("SQL-Server")

# Initialize Connector
connector = Connector()

def get_db_connection():
    """Establishes a connection to the Cloud SQL instance via local Auth Proxy."""
    db_user = os.getenv("SQL_USERNAME")
    db_pass = os.getenv("SQL_PASSWORD")
    db_name = os.getenv("SQL_DB")
    db_host = os.getenv("SQL_PUB_IP", "127.0.0.1")
    db_port = int(os.getenv("SQL_PORT", 3306))

    if not all([db_user, db_pass, db_name]):
        raise ValueError("Missing SQL credentials in .env file")

    def getconn() -> pymysql.connections.Connection:
        # Connect via local proxy
        try:
            conn = pymysql.connect(
                host=db_host,
                user=db_user,
                password=db_pass,
                db=db_name,
                port=db_port,
                connect_timeout=10
            )
            return conn
        except Exception as e:
            raise ConnectionError(f"Failed to connect to local Auth Proxy at {db_host}:{db_port}. Error: {e}")

    return getconn

@mcp.tool()
def execute_query(query: str) -> str:
    """Execute a SQL query and return the results.
    
    Args:
        query: The SQL query to execute.
    """
    try:
        pool = get_db_connection()
        with pool() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(query)
                if query.strip().lower().startswith("select"):
                    result = cur.fetchall()
                    return str(result)
                else:
                    conn.commit()
                    return f"Successfully executed command. Modified rows: {cur.rowcount}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def list_tables() -> str:
    """List all tables in the database."""
    try:
        pool = get_db_connection()
        with pool() as conn:
            with conn.cursor() as cur:
                cur.execute("SHOW TABLES")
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
        pool = get_db_connection()
        with pool() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                cur.execute(f"DESCRIBE {table_name}")
                columns = [f"{row['Field']} ({row['Type']})" for row in cur.fetchall()]
                return ", ".join(columns) if columns else f"Table '{table_name}' not found"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    try:
        mcp.run()
    finally:
        connector.close()
