import os
import pymysql
from google.cloud.sql.connector import Connector
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("Metadata-Server")

# Initialize Connector
connector = Connector()

def get_db_connection(db_name: str = None):
    """Establishes a connection to the Cloud SQL instance."""
    db_user = os.getenv("SQL_USERNAME")
    db_pass = os.getenv("SQL_PASSWORD")
    # Default to Metadata database if none provided
    if not db_name:
        db_name = os.getenv("SQL_MD_DB", "metadata")
        
    db_host = os.getenv("SQL_PUB_IP", "127.0.0.1")
    db_port = int(os.getenv("SQL_PORT", 3306))

    if not all([db_user, db_pass, db_name]):
        raise ValueError(f"Missing SQL credentials for database: {db_name}")

    def getconn() -> pymysql.connections.Connection:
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
            raise ConnectionError(f"Failed to connect to {db_name} at {db_host}:{db_port}. Error: {e}")

    return getconn

@mcp.tool()
def list_databases() -> str:
    """List all available SQL databases configured in the system."""
    try:
        # Scan env for SQL_*_DB variables
        dbs = {}
        for key, value in os.environ.items():
            if key.startswith("SQL_") and key.endswith("_DB"):
                dbs[key] = value
        return str(dbs)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def execute_query(query: str, db_name: str = None) -> str:
    """Execute a SQL query and return the results."""
    try:
        pool = get_db_connection(db_name)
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
def list_tables(db_name: str = None) -> str:
    """List all tables in the specified database."""
    try:
        pool = get_db_connection(db_name)
        with pool() as conn:
            with conn.cursor() as cur:
                cur.execute("SHOW TABLES")
                tables = [row[0] for row in cur.fetchall()]
                return ", ".join(tables) if tables else "No tables found"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def get_table_metadata(table_name: str, db_name: str = None) -> str:
    """Retrieve detailed metadata (columns, types, indexes, constraints) for a specific table."""
    try:
        pool = get_db_connection(db_name)
        metadata = {"table": table_name, "columns": [], "indexes": [], "constraints": []}
        
        # We need the actual db name for the constraint query
        actual_db = db_name if db_name else os.getenv("SQL_MD_DB", "metadata")

        with pool() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                # Columns
                cur.execute(f"DESCRIBE {table_name}")
                metadata["columns"] = cur.fetchall()
                
                # Indexes
                cur.execute(f"SHOW INDEX FROM {table_name}")
                metadata["indexes"] = cur.fetchall()
                
                # Constraints (Foreign Keys)
                cur.execute(f"""
                    SELECT CONSTRAINT_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME 
                    FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
                    WHERE TABLE_NAME = '{table_name}' AND TABLE_SCHEMA = '{actual_db}' 
                    AND REFERENCED_TABLE_NAME IS NOT NULL
                """)
                metadata["constraints"] = cur.fetchall()
                
        return str(metadata)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def get_database_summary(db_name: str = None) -> str:
    """Get a high-level summary of the database: table counts and total size."""
    try:
        pool = get_db_connection(db_name)
        actual_db = db_name if db_name else os.getenv("SQL_MD_DB", "metadata")
        summary = {}
        
        with pool() as conn:
            with conn.cursor(pymysql.cursors.DictCursor) as cur:
                # Table counts and sizes
                cur.execute(f"""
                    SELECT TABLE_NAME, TABLE_ROWS, DATA_LENGTH, INDEX_LENGTH 
                    FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_SCHEMA = '{actual_db}'
                """)
                summary["tables"] = cur.fetchall()
                summary["total_tables"] = len(summary["tables"])
                
        return str(summary)
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    try:
        mcp.run()
    finally:
        connector.close()
