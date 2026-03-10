import os
from google.cloud import bigquery
from mcp.server.fastmcp import FastMCP

# Initialize MCP Server
mcp = FastMCP("BigQuery-Server")

# Hardcoded project ID as requested
PROJECT_ID = "aimlgcp"

def get_bq_client() -> bigquery.Client:
    """Initializes and returns a BigQuery Client."""
    try:
        # Relies on Application Default Credentials (ADC)
        client = bigquery.Client(project=PROJECT_ID)
        return client
    except Exception as e:
        raise ConnectionError(f"Failed to initialize BigQuery client: {e}")

@mcp.tool()
def execute_query(query: str) -> str:
    """Execute a SQL query against BigQuery and return the results.
    
    Args:
        query: The standard SQL query to execute.
    """
    try:
        client = get_bq_client()
        query_job = client.query(query)
        results = query_job.result()
        
        # Convert rows to a list of dicts for easy reading
        rows = [dict(row) for row in results]
        return str(rows) if rows else "Query executed successfully, no rows returned."
    except Exception as e:
        return f"Error executing query: {str(e)}"

@mcp.tool()
def list_datasets() -> str:
    """List all datasets in the project."""
    try:
        client = get_bq_client()
        datasets = list(client.list_datasets())
        names = [dataset.dataset_id for dataset in datasets]
        return ", ".join(names) if names else "No datasets found in project."
    except Exception as e:
        return f"Error listing datasets: {str(e)}"

@mcp.tool()
def get_table_schema(dataset_id: str, table_id: str) -> str:
    """Retrieve the schema (columns and types) for a specific table.
    
    Args:
        dataset_id: The ID of the dataset containing the table.
        table_id: The ID of the table to inspect.
    """
    try:
        client = get_bq_client()
        table_ref = f"{PROJECT_ID}.{dataset_id}.{table_id}"
        table = client.get_table(table_ref)
        
        schema_details = []
        for field in table.schema:
            schema_details.append(f"{field.name} ({field.field_type})")
            
        return ", ".join(schema_details) if schema_details else f"No schema found for {table_ref}"
    except Exception as e:
        return f"Error fetching schema: {str(e)}"

if __name__ == "__main__":
    mcp.run()
